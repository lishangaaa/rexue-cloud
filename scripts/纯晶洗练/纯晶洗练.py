#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""纯晶洗练（Z 装备 / zequip 洗练）—— 洗练属性 / 洗练 / 确认 / 进阶（10688~10693）。

结构（sc_ 反汇编，2026-12-23）：
  10690 cs_zequip_refine_attr(u64 装备uid) → 10691：u8 码 + u64 + u16 + u8
        文案：1 该物品没有Z属性 / 2 该物品已经在洗练状态 / 3 洗练属性错误 / 4 材料不足
  10692 cs_zequip_refine(u64, u8, u8) → 10693：无读取（空响应）
  10693 cs_zequip_confirm_attr(u64, u8) → 10694：1B 码（1 没有洗练属性 / 2 没在洗练状态）
  10688 cs_zequip_advance(u64, u16, u64, u64) → 10689：1B 码（0 合成成功 / 1 没有该物品 / 2 不可进阶 / 3 材料不足 / 6 金币不足）

用法:
    python3 "scripts/纯晶洗练/纯晶洗练.py" refine-attr <装备uid>
    python3 "scripts/纯晶洗练/纯晶洗练.py" refine <装备uid> <u8> <u8>
    python3 "scripts/纯晶洗练/纯晶洗练.py" confirm <装备uid> <u8>
    python3 "scripts/纯晶洗练/纯晶洗练.py" advance <u64> <u16> <u64> <u64>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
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
        if cmd == 'refine-attr':
            r = s.request(10690, Writer().u64(int(av[0], 0)).build(), 8)
            print('查看洗练属性: %s（%d 字节）' % (code_line(10690, r), len(r)))
        elif cmd == 'refine':
            r = s.request(10692, Writer().u64(int(av[0], 0)).u8(int(av[1])).u8(int(av[2])).build(), 8)
            print('洗练: %s' % code_line(10692, r))
        elif cmd == 'confirm':
            r = s.request(10693, Writer().u64(int(av[0], 0)).u8(int(av[1])).build(), 8)
            print('确认洗练属性: %s' % code_line(10693, r))
        elif cmd == 'advance':
            w = Writer().u64(int(av[0], 0)).u16(int(av[1], 0)).u64(int(av[2], 0)).u64(int(av[3], 0))
            r = s.request(10688, w.build(), 8)
            print('进阶: %s' % code_line(10688, r))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
