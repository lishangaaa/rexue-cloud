#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""协调训练（balance trainer）—— 信息 / 升级（21720 / 21722）。

来自 UU 助手前端注释：「读取训练营（0x54d8/0x54d9）获取可训练精灵及各部位等级、突破需求」
  0x54d8 = 21720 cs_balancetrainer_info → 21721：u16 条数 + 条数 × PM_BT_BalanceGer::Read
           （实测 15677B：57 个可训练精灵 × 5 个部位，部位 2..6）
  0x54da = 21722 cs_balancetrainer_levelup(u32 精灵id, u32 部位下标, u16 n + n×u64 材料uid)
           → 21723：3×u32（返回码/新等级/新经验）

用法:
    python3 "scripts/协调训练/协调训练.py" info [精灵id]
    python3 "scripts/协调训练/协调训练.py" levelup <精灵id> <部位下标> [材料uid ...]
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.parsers import parse_balance_trainer_info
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
        if cmd == 'info':
            d = parse_balance_trainer_info(s.request(21720))
            gers = d['gers']
            print('协调训练信息: %d 个可训练精灵' % len(gers))
            want = int(av[0], 0) if av else None
            shown = 0
            for g in gers:
                if want is not None and g['ger_id'] != want:
                    continue
                parts = ' '.join('%d级(%d/%d)' % (p['part'], p['level'], p['max_level']) for p in g['parts'])
                print('  精灵 %d: %s' % (g['ger_id'], parts))
                shown += 1
                if want is None and shown >= 5:
                    print('  ...（用 info <精灵id> 看指定精灵）')
                    break
            if want is not None and not shown:
                print('  没有精灵 %d' % want)
        elif cmd == 'levelup':
            if len(av) < 2:
                print('要带 精灵id 和 部位下标')
                return 1
            w = Writer().u32(int(av[0], 0)).u32(int(av[1], 0))
            mats = [int(x, 0) for x in av[2:]]
            w.u16(len(mats))
            for m in mats:
                w.u64(m)
            r = s.request(21722, w.build(), 8)
            rd = Reader(r)
            vals = []
            while rd.i + 4 <= len(r):
                vals.append(rd.u32())
            print('协调训练升级: 返回 %s' % ' / '.join(str(v) for v in vals) if vals else '协调训练升级: 无返回')
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
