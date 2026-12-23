#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""粉宠装备（pink equipment）—— 装备升星（10678）。

cs_item_up_rank_pink(u64, u64, u16, u32) → 10679：u8 返回码 + u64 + u8 + u32
（PM_NodePinkEquipmentTrainEnhance；界面 obj_ger_equipment_pink_starup.ccbi「升星」）
实测空参 → 03。

用法:
    python3 "scripts/粉宠装备/粉宠装备.py" up-rank <u64> <u64> <u16> <u32>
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
    if len(sys.argv) < 6:
        print(__doc__)
        return 1
    av = sys.argv[2:]
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        args = (Writer().u64(int(av[0], 0)).u64(int(av[1], 0))
                .u16(int(av[2], 0)).u32(int(av[3], 0)).build())
        r = s.request(10678, args, 8)
        print('粉宠装备升星: %s' % code_line(10678, r))
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
