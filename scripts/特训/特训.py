#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""暗金特训（special_training）—— 信息 / 刷新 / 战斗 / 学习 / 领取（235xx）。

反汇编结构（2026-12-23 实测）：
  23501 cs_special_training_info(u64 精灵uid) → 23502：u64 + u16 条数 + 条数×PM_SpecialTrainingRoom::Read（实测 708B）
  23503 cs_special_training_refresh(u64, u8) → 23504：10B（u64 + u16?）
  23505 cs_special_training_fight(u64, u8, u32, u32, u8) → 23506：15B
  23507 cs_special_training_study(u64, u8, u32, u32, u8) → 23508：15B
        （文案：1 特训成功 / 2 材料不足 / 4 后置特训等级不能大于前置 / 5 等级已满）
  23509 cs_special_training_retrieve(u64, u8, u32, u32) → 23510：18B

用法:
    python3 "scripts/特训/特训.py" info <精灵 uid>
    python3 "scripts/特训/特训.py" refresh <uid> <u8>
    python3 "scripts/特训/特训.py" fight <uid> <u8> <u32> <u32> <u8>
    python3 "scripts/特训/特训.py" study <uid> <u8> <u32> <u32> <u8>
    python3 "scripts/特训/特训.py" retrieve <uid> <u8> <u32> <u32>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_special_training_info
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
        if cmd == 'info':
            d = parse_special_training_info(s.request(23501, Writer().u64(uid).build(), 8))
            print('特训信息: 精灵 uid=%d | %d 个训练营' % (d['uid'], len(d['rooms'])))
            for room in d['rooms']:
                m = room['masters']
                got = sum(1 for x in m if x['flag'])
                print('  训练营 %d: %d 条（已练 %d）' % (room['camp'], len(m), got))
                for x in m[:2]:
                    print('    条目 %d · 精灵 %d · 等级 %d · 标记 %d · 材料 %d 种'
                          % (x['id'], x['ger_id'], x['level'], x['flag'], len(x['materials'])))
        elif cmd == 'refresh':
            r = s.request(23503, Writer().u64(uid).u8(int(av[1])).build(), 8)
            print('特训刷新: %d 字节' % len(r))
        elif cmd in ('fight', 'study'):
            proto = 23505 if cmd == 'fight' else 23507
            w = Writer().u64(uid).u8(int(av[1])).u32(int(av[2])).u32(int(av[3])).u8(int(av[4]))
            r = s.request(proto, w.build(), 8)
            print('特训%s: %s' % ('战斗' if cmd == 'fight' else '学习', code_line(proto, r)))
        elif cmd == 'retrieve':
            w = Writer().u64(uid).u8(int(av[1])).u32(int(av[2])).u32(int(av[3]))
            r = s.request(23509, w.build(), 8)
            print('特训领取: %d 字节' % len(r))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
