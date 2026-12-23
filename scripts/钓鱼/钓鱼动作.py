#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""钓鱼动作 —— 开竿 / 收竿 / 换池 / 升级工具 / 买次数 / 鱼竿皮肤。

参数语义（从 PM_LayerFishingMain / PM_LayerFishingRod 的点击回调反汇编确认）：
  21803 cs_fishing_rod_open(u8)      1 = 手动钓鱼，2 = 自动钓鱼
  21805 cs_fishing_rod_close(u32)    参数 = 服务器时间（SocketClient::getServerTime）
  21815 cs_fishing_change_pool(u8)   鱼池/池子 id
  21811 cs_fishing_upgrade_tool(u8)  工具 id
  21813 cs_fishing_buy_count(int)    买次数（u8 编码）
  21817 cs_fishing_unlock_skin(u8)   解锁鱼竿皮肤 id
  21819 cs_fishing_change_skin(u8)   切换鱼竿皮肤 id

用法:
    python3 "scripts/钓鱼/钓鱼动作.py" open [1|2]     # 默认 1 手动
    python3 "scripts/钓鱼/钓鱼动作.py" close
    python3 "scripts/钓鱼/钓鱼动作.py" pool <id>
    python3 "scripts/钓鱼/钓鱼动作.py" upgrade <id>
    python3 "scripts/钓鱼/钓鱼动作.py" buy <次数>
    python3 "scripts/钓鱼/钓鱼动作.py" unlock <皮肤id>
    python3 "scripts/钓鱼/钓鱼动作.py" skin <皮肤id>
"""
import datetime, os, struct, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.fmt import code_line
from core.serbuffer import Reader
from core.session import Session, load_cred, default_cred_path


def desc_arg(cmd, arg):
    """把命令行参数翻译成人话。"""
    if cmd == 'open':
        return '手动钓鱼' if str(arg or 1) == '1' else '自动钓鱼'
    if cmd == 'close':
        return '当前时间'
    if cmd == 'pool':
        return '鱼池 %s' % (arg or 1)
    if cmd == 'upgrade':
        return '工具 %s' % (arg or 0)
    if cmd == 'buy':
        return '买 %s 次' % (arg or 1)
    if cmd == 'unlock':
        return '鱼竿皮肤 %s' % (arg or 0)
    if cmd == 'skin':
        return '鱼竿皮肤 %s' % (arg or 0)
    return arg or ''


def show_rod_open(r):
    """21803 开竿响应：码 0 时 = u8 状态(1=钓鱼中) + u32 开竿时间 + u32 上钩时间 + u32 超时时间。"""
    if len(r) < 14 or r[0] != 0:
        return
    rd = Reader(r[1:])
    st = rd.u8()
    t1, t2, t3 = rd.u32(), rd.u32(), rd.u32()
    print('  开竿成功：状态 %s | 开竿 %s | 上钩 %s | 超时 %s'
          % ('钓鱼中' if st == 1 else '状态%d' % st,
             datetime.datetime.fromtimestamp(t1).strftime('%H:%M:%S'),
             datetime.datetime.fromtimestamp(t2).strftime('%H:%M:%S'),
             datetime.datetime.fromtimestamp(t3).strftime('%H:%M:%S')))


def u8(v):
    return bytes([int(v) & 0xff])


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    arg = sys.argv[2] if len(sys.argv) > 2 else ''
    if cmd == 'open':
        proto, args, name = 21803, u8(int(arg) if arg else 1), '开竿'
    elif cmd == 'close':
        proto, args, name = 21805, struct.pack('>I', int(time.time())), '收竿'
    elif cmd == 'pool':
        proto, args, name = 21815, u8(arg or 1), '换鱼池'
    elif cmd == 'upgrade':
        proto, args, name = 21811, u8(arg or 0), '升级工具'
    elif cmd == 'buy':
        proto, args, name = 21813, u8(arg or 1), '买次数'
    elif cmd == 'unlock':
        proto, args, name = 21817, u8(arg or 0), '解锁皮肤'
    elif cmd == 'skin':
        proto, args, name = 21819, u8(arg or 0), '切皮肤'
    elif cmd == 'info':
        proto, args, name = 21801, b'', '钓鱼信息'
    else:
        print(__doc__)
        return 1

    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        try:
            r = s.request(proto, args, 8)
        except TimeoutError:
            # 实测：没开竿时收竿（21805）服务端不回包
            print("%s: 无响应（超时；可能当前状态不对，比如没开竿就收竿）" % name)
            return None
        print("%s（%s）: %s" % (name, desc_arg(cmd, arg), code_line(proto, r)))
        if proto == 21803:
            show_rod_open(r)
        return r
    finally:
        s.close()


if __name__ == '__main__':
    main()
