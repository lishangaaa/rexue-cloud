#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""神宠（alphager）—— 属性 / 上阵 / 升级 / 极巨化经验 / 神装洗灵（186xx / 18725）。

反汇编结构（2026-12-23 实测）：
  18605 cs_alphaGer_attr(u64, u8) → 18606：11B
  18609 cs_alphaGer_up_fight(u64, u8, u8) → 18610：11B（实测 01 ...）
  18613 cs_alphaGer_level_up(u64) → 18614：10B
  18631 cs_alphaGer_up_enormous_exp(u64, u16, u16) → 18632：9B = u64 + u8（极巨化经验）
  18725 cs_alphaEquip_spirit(u64, u16) → 18726：1B 返回码（神装洗灵/灵化；实测 02）

用法:
    python3 "scripts/神宠/神宠.py" attr <uid> [u8]
    python3 "scripts/神宠/神宠.py" up-fight <uid> <u8> <u8>
    python3 "scripts/神宠/神宠.py" level-up <uid>
    python3 "scripts/神宠/神宠.py" enormous-exp <uid> <u16> <u16>
    python3 "scripts/神宠/神宠.py" spirit <uid> <u16>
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
        uid = int(av[0], 0)
        if cmd == 'attr':
            idx = int(av[1], 0) if len(av) > 1 else 0
            r = s.request(18605, Writer().u64(uid).u8(idx).build(), 8)
            print('神宠属性: %d 字节' % len(r))
        elif cmd == 'up-fight':
            r = s.request(18609, Writer().u64(uid).u8(int(av[1])).u8(int(av[2])).build(), 8)
            print('神宠上阵/下阵: %d 字节' % len(r))
        elif cmd == 'level-up':
            r = s.request(18613, Writer().u64(uid).build(), 8)
            print('神宠升级: %d 字节' % len(r))
        elif cmd == 'enormous-exp':
            r = s.request(18631, Writer().u64(uid).u16(int(av[1])).u16(int(av[2])).build(), 8)
            if len(r) >= 9:
                print('神宠极巨化经验: uid %d | 结果 %d' % (int.from_bytes(r[:8], 'big'), r[8]))
            else:
                print('神宠极巨化经验: %s' % code_line(18631, r))
        elif cmd == 'spirit':
            r = s.request(18725, Writer().u64(uid).u16(int(av[1])).build(), 8)
            print('神装洗灵: %s' % code_line(18725, r))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
