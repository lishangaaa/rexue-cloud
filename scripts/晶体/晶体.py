#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""晶体（crystal）—— 信息 / 升级 / 升品（213xx，一键晶体）。

结构（sc_ 反汇编 + getter 偏移，2026-12-23 实测）：
  21306 cs_crystal_info(u64 精灵uid) → 21307：
        u8 返回码（1 成功 / 2 对应的精灵不存在）+ u64 精灵uid + u8 ? + u16 条数 +
        每条 20 字节：u8 晶体类型 / u8 品质(rank) / u16 等级 / u64 等级经验 / u64 品质经验
        （PM_CrystalUnitData +24/+25/+26/+32/+40；实测 6 条 = 132 字节）
  21301 cs_crystal_uplevel(u8 类型, u64 ?, u64 精灵uid) → 21302：1 字节返回码
        （2 精灵不存在 / 3 没有激活对应类型的晶体 / 4 已达最大等级 / 5 材料不足）
        实测 (1, 0, 0x1234567) → 03「没有激活对应类型的晶体」→ **真正的精灵 uid 是第 3 个 u64 参数**
  21303 cs_crystal_uprank(u8 类型, u64 ?, u64 精灵uid) → 21304：同上（6 材料不足）

用法:
    python3 "scripts/晶体/晶体.py" info <精灵 uid>
    python3 "scripts/晶体/晶体.py" uplevel <晶体类型 1-6> <精灵 uid> [附加 u64]
    python3 "scripts/晶体/晶体.py" uprank <晶体类型 1-6> <精灵 uid> [附加 u64]
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_crystal_info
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
            d = parse_crystal_info(s.request(21306, Writer().u64(int(av[0], 0)).build(), 8))
            print('晶体信息: 精灵 uid=%d | 返回码 %d | 共 %d 种' % (d['uid'], d['code'], len(d['items'])))
            for it in d['items']:
                print('  类型%d: 品质 %d | 等级 %d | 等级经验 %d | 品质经验 %d'
                      % (it['crystal_type'], it['rank'], it['level'], it['level_exp'], it['rank_exp']))
        elif cmd in ('uplevel', 'uprank'):
            if len(av) < 2:
                print('用法: %s <类型> <精灵uid> [附加u64]' % cmd)
                return 1
            proto = 21301 if cmd == 'uplevel' else 21303
            extra = int(av[2], 0) if len(av) > 2 else 0
            args = Writer().u8(int(av[0], 0)).u64(extra).u64(int(av[1], 0)).build()
            r = s.request(proto, args, 8)
            print('晶体%s: %s' % ('升级' if cmd == 'uplevel' else '升品', code_line(proto, r)))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
