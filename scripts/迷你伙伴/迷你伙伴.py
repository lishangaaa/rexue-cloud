#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""迷你伙伴 —— 信息 / 升级 / 突破 / 解锁（233xx）。

响应结构（sc_ 反汇编，2026-12-23 实测）：
  23316 item2_mini_info        : u64(请求uid) + u8(请求下标) + u64 + u16 + u16 + u16，共 23 字节
                                 （读进 PM_MiniEquipManeger +0x148/+0x150/+0x158/+0x160/+0x162/+0x164）
  23318 item2_mini_up_level    : u8 返回码 + u64 + u8 + u64 + u16
  23320 item2_mini_break       : u8 返回码 + u8 + u64 + u16
  23322 item2_mini_unlock      : u8 返回码
  界面：gui_mini_list.ccbi（「当前背包中没有迷你伙伴」）、obj_ger_mini_refine.ccbi（「迷你伙伴」「进阶」「突破」）

用法:
    python3 "scripts/迷你伙伴/迷你伙伴.py" info <uid u64> [下标 u8]
    python3 "scripts/迷你伙伴/迷你伙伴.py" up-level <uid u64> <下标 i8> <道具uid u64> <个数 i8>
    python3 "scripts/迷你伙伴/迷你伙伴.py" break <uid u64>
    python3 "scripts/迷你伙伴/迷你伙伴.py" unlock <下标 i8>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_mini_info
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path

def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    av = sys.argv[2:]
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        if cmd == 'info':
            uid = int(av[0])
            idx = int(av[1]) if len(av) > 1 else 0
            r = s.request(23315, Writer().u64(uid).u8(idx).build(), 8)
            d = parse_mini_info(r)
            print('迷你伙伴信息: uid %d | 下标 %d | 数值 %d | 三个等级/数量 %d / %d / %d'
                  % (d['uid'], d['idx'], d['u64'], d['u16a'], d['u16b'], d['u16c']))
        elif cmd == 'up-level':
            if len(av) < 4:
                print('参数：<uid u64> <下标 i8> <道具uid u64> <个数 i8>')
                return 1
            args = Writer().u64(int(av[0])).u8(int(av[1])).u64(int(av[2])).u8(int(av[3])).build()
            r = s.request(23317, args, 8)
            print('迷你伙伴升级: %s' % code_line(23317, r))
        elif cmd == 'break':
            r = s.request(23319, Writer().u64(int(av[0])).build(), 8)
            print('迷你伙伴突破: %s' % code_line(23319, r))
        elif cmd == 'unlock':
            r = s.request(23321, Writer().u8(int(av[0])).build(), 8)
            print('迷你伙伴解锁: %s' % code_line(23321, r))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
