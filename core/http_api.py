"""HTTP 登录 / 选服接口（实测 2026-12-23）。

流程：
    1) GET /loginquick?uid=...&access_code=...   → 返回 accid / login_ticket / valid_time / server_list 等
    2) GET /select?accid=...&serverID=...        → {"result":0}
    3) 再用 accid + valid_time + login_ticket 去 socket(9001) 登录

access_code：壳层账号登录后写进 shared_prefs/rexue_shell.xml 的 "token"。
"""
import json
import urllib.parse
import urllib.request


class HttpApi:
    def __init__(self, host='110.42.5.38', port=12380):
        self.base = 'http://%s:%d' % (host, port)

    def _get(self, path, timeout=15):
        req = urllib.request.Request(self.base + path, headers={
            'Accept': '*/*', 'Accept-Encoding': 'identity'})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
        return json.loads(raw.decode('utf-8', 'replace'))

    def login_quick(self, uid, access_code, devid, qdevid,
                    client_version='9.9.90', version='9.9.8', accounttype=0):
        q = urllib.parse.urlencode({
            'uid': uid,
            'access_code': access_code,
            'accounttype': str(accounttype),
            'client_version': client_version,
            'devid': devid,
            'version': version,
            'qdevid': qdevid,
        })
        return self._get('/loginquick?' + q)

    def select(self, accid, server_id):
        return self._get('/select?accid=%d&serverID=%d' % (int(accid), int(server_id)))

    # ---------- 壳账号登录（账号+密码 换 access_code） ----------
    def shell_auth(self, account, password, device_id, action='login',
                   client_version='9.9.90'):
        """POST /shell/auth/<action>  (action: login | register)

        表单: account, password, device_id, qdevid
        响应 JSON: result(0 成功), uid, access_code, accounttype, login_path, valid_time
        实测 2026-12-23: 返回新 access_code（可用来刷新过期令牌）。
        """
        body = urllib.parse.urlencode({
            'account': account,
            'password': password,
            'device_id': device_id,
            'qdevid': '',
        }).encode('utf-8')
        req = urllib.request.Request(self.base + '/shell/auth/' + action, data=body, headers={
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'X-Rexue-Client-Version': client_version,
        })
        with urllib.request.urlopen(req, timeout=15) as r:
            raw = r.read()
        return json.loads(raw.decode('utf-8', 'replace'))


def parse_server_list(text):
    """解析 loginquick 返回的 server_list（说明）字符串。

    格式（实测）：每行 "状态,名称,id,host,port"，如 "0,测试服1,1,110.42.5.38,9001"。
    返回 [{'status':int,'name':str,'id':int,'host':str,'port':int}]。
    """
    out = []
    for line in (text or '').splitlines():
        line = line.strip()
        if not line:
            continue
        p = line.split(',')
        if len(p) < 5:
            continue
        try:
            out.append({'status': int(p[0]), 'name': p[1], 'id': int(p[2]),
                        'host': p[3], 'port': int(p[4])})
        except ValueError:
            continue
    return out
