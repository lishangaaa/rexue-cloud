#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""古代神话 —— 刷新、开槽、激活 VIP、选择、图腾升级（251xx）。

协议（参数类型来自 proto_map；响应结构来自 sc_ 反汇编）：
  25100 cs_ancientMyth_info()               服务端不回包
  25103 cs_ancientMyth_slot_unlock(u64)     开槽：u8 码 + u64 + u8
  25105 cs_ancientMyth_active_vip(i8)       激活 VIP：u8 码 + u8 + u32
  25108 cs_ancientMyth_refresh()            刷新：u16 条数 + 每条 (u16, u8) + u8 尾部
  25110 cs_ancientMyth_choose(u16)          选择：u8 码 + u64 + u8
  25112 cs_ancientMyth_normal_totem_up_level(u64 uid, u64... 材料)  普通图腾升级
  25114 cs_ancientMyth_alpha_totem_up_level(u64 uid, u64... 材料)  神话图腾升级
      编码（from cs_ 反汇编）：u64 uid + u16 数量 + 数量×u64

实测（2026-12-23）：25108 → 63 字节 = 20 条 (23503,1)(23522,1)... + 尾部 1；
25103 → 01 + u64 0 + 30；25105 → 010000000000；25110 → 01 + u64 0 + 0；
25112/25114 → 01 + u64 0。

用法:
    python3 "scripts/古代神话/古代神话.py" refresh
    python3 "scripts/古代神话/古代神话.py" slot-unlock <u64>
    python3 "scripts/古代神话/古代神话.py" active-vip <0|1>
    python3 "scripts/古代神话/古代神话.py" choose <u16>
    python3 "scripts/古代神话/古代神话.py" normal-up <uid> [材料uid ...]
    python3 "scripts/古代神话/古代神话.py" alpha-up <uid> [材料uid ...]
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_ancient_refresh
from core.serbuffer import Reader, Writer
from core.session import Session, load_cred, default_cred_path


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    av = sys.argv[2:]
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        if cmd == 'refresh':
            r = s.request(25108, b'', 8)
            d = parse_ancient_refresh(r)
            print('古代神话刷新: %d 条' % len(d['rows']))
            for i, row in enumerate(d['rows']):
                print('  [%2d] id=%-6d 值=%d' % (i, row['id'], row['v']))
            print('  尾部=%d' % d['tail'])
            if d.get('rest'):
                print('  未解字段:', d['rest'])
        elif cmd == 'slot-unlock':
            if not av:
                print('用法: slot-unlock <u64>')
                return 1
            r = s.request(25103, Writer().u64(int(av[0], 0)).build(), 8)
            rd = Reader(r[1:])
            print('开槽 %s: %s — 回显 u64=%s u8=%s'
                  % (av[0], code_line(25103, r), rd.u64(), rd.u8()))
        elif cmd == 'active-vip':
            v = int(av[0]) if av else 1
            r = s.request(25105, Writer().u8(v).build(), 8)
            rd = Reader(r[1:])
            print('激活 VIP(%d): %s — 回显 %d / %d' % (v, code_line(25105, r), rd.u8(), rd.u32()))
        elif cmd == 'choose':
            if not av:
                print('用法: choose <u16>')
                return 1
            r = s.request(25110, Writer().u16(int(av[0])).build(), 8)
            rd = Reader(r[1:])
            print('选择 %s: %s — 回显 u64=%s u8=%s'
                  % (av[0], code_line(25110, r), rd.u64(), rd.u8()))
        elif cmd in ('normal-up', 'alpha-up'):
            if not av:
                print('用法: %s <uid> [材料uid ...]' % cmd)
                return 1
            proto = 25112 if cmd == 'normal-up' else 25114
            w = Writer().u64(int(av[0], 0))
            mats = [int(x, 0) for x in av[1:]]
            w.u16(len(mats))
            for m in mats:
                w.u64(m)
            r = s.request(proto, w.build(), 8)
            rd = Reader(r[1:])
            print('图腾升级 %s uid=%s 材料%d个: %s（u64=%s）'
                  % (cmd, av[0], len(mats), code_line(proto, r), rd.u64()))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
