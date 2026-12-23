#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""刷觉醒（awake）—— 觉醒 / 重置 / 置换技能 / 放弃技能（206xx，TK_GerManager）。

响应结构（sc_ 反汇编，2026-12-23 实测；uid 用自己的精灵 0x1234567 测试）：
  20601 cs_awake_ger(u64 精灵uid, u8 阶段) → 20602：u8 码 + u32 + u64 uid + u8 阶段（14B）
        实测 (uid, 1) → 06 觉醒材料不足；(uid, 0) → 04 不能觉醒对应阶段
  20603 cs_awake_recast_ger(u64, u8 阶段, u8) → 20604：1B 码（实测 03 未觉醒不能重置）
  20605 cs_awake_exchange_skill(u64, u8 阶段, u32 技能) → 20606：实测 14B（04 没有可置换的技能）
  20608 cs_awake_cancel_skill(u64, u8 阶段) → 20609：实测 10B（01）
  文案：2 觉醒的精灵不存在 / 3 阶段已觉醒只能重置 / 4 不能觉醒对应阶段 /
        5 觉醒阶段前置条件不满足 / 6 觉醒材料不足

用法:
    python3 "scripts/觉醒/觉醒.py" awake <uid> <阶段 1-?> ...
    python3 "scripts/觉醒/觉醒.py" recast <uid> <阶段> [u8]
    python3 "scripts/觉醒/觉醒.py" exchange <uid> <阶段> <技能 u32>
    python3 "scripts/觉醒/觉醒.py" cancel <uid> <阶段>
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
        if cmd == 'awake':
            stage = int(av[1], 0) if len(av) > 1 else 0
            r = s.request(20601, Writer().u64(uid).u8(stage).build(), 8)
            print('觉醒 %s' % code_line(20601, r))
            if len(r) >= 14:
                print('  uid %d | 阶段 %d' % (int.from_bytes(r[5:13], 'big'), r[13]))
        elif cmd == 'recast':
            stage = int(av[1], 0)
            extra = int(av[2], 0) if len(av) > 2 else 0
            r = s.request(20603, Writer().u64(uid).u8(stage).u8(extra).build(), 8)
            print('重置觉醒 %s（%d 字节）' % (code_line(20603, r), len(r)))
        elif cmd == 'exchange':
            stage = int(av[1], 0)
            skill = int(av[2], 0)
            r = s.request(20605, Writer().u64(uid).u8(stage).u32(skill).build(), 8)
            print('置换觉醒技能 %s（%d 字节）' % (code_line(20605, r), len(r)))
        elif cmd == 'cancel':
            stage = int(av[1], 0)
            r = s.request(20608, Writer().u64(uid).u8(stage).build(), 8)
            print('放弃觉醒技能 %s（%d 字节）' % (code_line(20608, r), len(r)))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
