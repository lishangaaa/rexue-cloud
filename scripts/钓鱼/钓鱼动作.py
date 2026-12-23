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
import os, struct, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.fmt import code_line
from core.session import Session, load_cred, default_cred_path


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
            print("%s %d 参数=%s: 无响应（超时；可能不在对应状态，如没开竿就收竿）"
                  % (name, proto, args.hex() or '-'))
            return None
        print("%s %d 参数=%s: %s" % (name, proto, args.hex() or '-', code_line(proto, r)))
        if proto == 21803 and len(r) > 4:
            print("  返回数据: %s" % r.hex())
        return r
    finally:
        s.close()


if __name__ == '__main__':
    main()
