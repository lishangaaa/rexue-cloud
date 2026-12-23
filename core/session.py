"""会话管理：HTTP 取票 → socket 登录 → 心跳 / 请求 / 断线重登。

登录流程（实测 2026-12-23，v9.9.90 私服）：
  1) HTTP  /loginquick?uid&access_code&...   → accid, login_ticket, valid_time, server_list, age, login_history
  2) HTTP  /select?accid&serverID            → {"result":0}
  3) TCP   9001: cs_version → cs_account_heart → cs_account_login(10001)
     参数：accid(u32), valid_time(u32), uid(str), login_ticket(str), mac(str),
           login_history(u16), devid(str), 0(u16), qdevid(str), age(u32)
  4) 登录响应首字段 u16：1=成功，2=key错误，3=key超时（其它按失败处理）
"""
import socket
import time

from .game_socket import GameSocket
from .http_api import HttpApi
from .serbuffer import Writer, Reader

VERSION_STR = '9.9.8'
PROTO_VERSION = 12301
PROTO_LOGIN = 10001
PROTO_HEARTBEAT = 10013

class ConnectionClosed(Exception):
    """连接被服务端断开（例如同账号在别处登录把旧连接踢掉）。调用方可以 relogin() 重连。"""


class Session:
    def __init__(self, cred, log=print):
        self.cred = cred
        self.log = log
        self.sock = None
        self.notes = []
        self.accid = 0
        self.ticket = ''
        self.valid_time = 0
        self.http = HttpApi(cred.get('http_host', '110.42.5.38'), int(cred.get('http_port', 12380)))

    # ---------- 登录 ----------
    def fetch_ticket(self):
        c = self.cred
        info = self.http.login_quick(c['uid'], c['access_code'], c['devid'], c['qdevid'])
        if info.get('result') != 0:
            raise RuntimeError('HTTP 登录失败: %s' % info)
        self.accid = int(info['accid'])
        self.ticket = info['login_ticket']
        self.valid_time = int(info['valid_time'])
        self.info = info
        from .http_api import parse_server_list
        self.servers = parse_server_list(info.get('server_list', ''))
        return info

    def server_name(self, sid=None):
        """按区服 id 查名字（来自 loginquick 的 server_list）。"""
        sid = int(self.cred.get('server_id', 1) if sid is None else sid)
        for x in getattr(self, 'servers', []):
            if x['id'] == sid:
                return x['name']
        return ''

    def _args_login(self):
        c = self.cred
        w = Writer()
        w.u32(self.accid)
        w.u32(self.valid_time)
        w.str(c['uid'])
        w.str(self.ticket)
        w.str(c.get('mac', '02:00:00:00:00:00'))
        try:
            lh = int(self.info.get('login_history') or 10)
        except (TypeError, ValueError):
            lh = 0
        w.u16(lh)
        w.str(c['devid'])
        w.u16(0)
        w.str(c['qdevid'])
        w.u32(int(self.info.get('age', 18)))
        return w.build()

    def connect(self):
        self.sock = GameSocket(self.cred.get('game_host', '110.42.5.38'),
                               int(self.cred.get('game_port', 9001)))

    def refresh_access_code(self):
        """用账号+密码走壳登录接口换新 access_code（令牌过期时用）。"""
        c = self.cred
        if not c.get('account') or not c.get('password'):
            return False
        res = self.http.shell_auth(c['account'], c['password'], c['devid'])
        if res.get('result') == 0 and res.get('access_code'):
            c['access_code'] = res['access_code']
            if res.get('uid'):
                c['uid'] = res['uid']
            self.log('已刷新 access_code')
            return True
        self.log('刷新 access_code 失败: %s' % res)
        return False

    def login(self, server_id=None):
        if self.cred.get('account') and self.cred.get('password'):
            try:
                self.refresh_access_code()
            except Exception as e:
                self.log('刷新 access_code 异常(继续用旧 token): %s' % e)
        self.fetch_ticket()
        self.http.select(self.accid, server_id or self.cred.get('server_id', 1))
        self.connect()
        self._send(PROTO_VERSION, Writer().str(VERSION_STR).build())
        self._wait(PROTO_VERSION + 1)
        self._send(PROTO_HEARTBEAT, b'')
        self._send(PROTO_LOGIN, self._args_login())
        body = self._wait(PROTO_LOGIN + 1)
        code = Reader(body).u16()
        if code != 1:
            raise RuntimeError('登录失败 code=%d body=%s' % (code, body.hex()))
        sid = int(self.cred.get('server_id', 1))
        nm = self.server_name(sid)
        self.log('登录成功 accid=%d 区服=%d%s' % (self.accid, sid, ('(%s)' % nm) if nm else ''))
        return body

    # ---------- 收发 ----------
    def _send(self, proto, args=b''):
        self.sock.send_raw(proto, args)

    def _wait(self, want_proto, timeout=15.0):
        deadline = time.time() + timeout
        while True:
            rem = deadline - time.time()
            if rem <= 0:
                raise TimeoutError('等待响应 %d 超时' % want_proto)
            self.sock.sock.settimeout(rem)
            try:
                p, b = self.sock.recv_frame()
            except (socket.timeout, TimeoutError):
                continue  # 回到顶上看 deadline → 超时抛 TimeoutError
            except (EOFError, OSError) as e:
                raise ConnectionClosed(str(e) or '连接已断开')
            if p == want_proto:
                return b
            self.notes.append((p, b))

    def poll(self, wait=1.0):
        """读一帧（服务器主动推送 / 未匹配的响应）。没有帧就返回 None。

        连接被服务端断开时抛 ConnectionClosed（调用方可以 relogin）。
        注意：超时不会丢半帧 —— recv_frame 只在凑齐一整帧后才从缓冲里摘数据。
        """
        deadline = time.time() + wait
        while True:
            rem = deadline - time.time()
            if rem <= 0:
                return None
            self.sock.sock.settimeout(max(0.05, rem))
            try:
                return self.sock.recv_frame()
            except (socket.timeout, TimeoutError):
                return None
            except (EOFError, OSError) as e:
                raise ConnectionClosed(str(e) or '连接已断开')

    def drain(self):
        """把当前缓冲里已到达的帧全部读出来（不等待）。"""
        out = []
        while True:
            p = self.poll(0.05)
            if p is None:
                break
            out.append(p)
        return out

    def request(self, proto, args=b'', timeout=15.0):
        self._send(proto, args)
        return self._wait(proto + 1, timeout)

    def request_retry(self, proto, args=b'', timeout=10.0, retries=1):
        """请求失败（超时/流脱同步/断线）就重连重登一次再试。"""
        last = None
        for i in range(retries + 1):
            try:
                return self.request(proto, args, timeout)
            except Exception as e:
                last = e
                if i < retries:
                    try:
                        self.relogin()
                    except Exception:
                        pass
        raise last

    def heartbeat(self):
        self._send(PROTO_HEARTBEAT, b'')

    def close(self):
        if self.sock:
            self.sock.close()
            self.sock = None

    def relogin(self):
        self.close()
        self.notes = []
        return self.login()


def load_cred(path):
    """读配置；支持命令行 `--server N`（或 --server=N）与环境变量 REXUE_SERVER 覆盖区服。"""
    import json, os, sys
    with open(path, 'r', encoding='utf-8') as f:
        cred = json.load(f)
    sid = None
    for i, a in enumerate(sys.argv):
        if a == '--server' and i + 1 < len(sys.argv):
            sid = sys.argv[i + 1]
        elif a.startswith('--server='):
            sid = a.split('=', 1)[1]
    if sid is None:
        sid = os.environ.get('REXUE_SERVER')
    if sid:
        try:
            cred['server_id'] = int(sid)
        except ValueError:
            pass
    return cred


def default_cred_path():
    import os
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        'config', 'account.json')
