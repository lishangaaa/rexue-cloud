#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""资质升级（ger intelligence）—— 预览 / 升级（10496 / 10498，一键资质）。

协议（PM_GerIntelligenceManager；返回码文案见 code_text）：
  10498 cs_ger_intelligence_up_preview(u64 精灵uid) → 10499：u64 uid + u16 数值（实测 10B）
  10496 cs_ger_up_intelligence(u64 主宠, u64 副宠, u32 加成道具) → 10497：1 字节返回码
        文案：1 精灵找不到 / 2 消耗失败副宠无法被消耗 / 3 精灵达到最大资质等级 /
              4 副宠资质等级太低(低于主宠5级) / 5 副宠资质高于主宠时不能用加成道具 /
              6 加成道具错误 / 7 资质升级道具不足 / 10 主副宠 ID 相同

用法:
    python3 "scripts/资质/资质升级.py" preview <精灵 uid>
    python3 "scripts/资质/资质升级.py" up <主宠 uid> <副宠 uid> [加成道具 u32]
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_intelligence_preview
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
        if cmd == 'preview':
            d = parse_intelligence_preview(s.request(10498, Writer().u64(int(av[0], 0)).build(), 8))
            print('资质升级预览: 精灵 uid=%d | 数值 %d' % (d['uid'], d['value']))
        elif cmd == 'up':
            if len(av) < 2:
                print('用法: up <主宠uid> <副宠uid> [加成道具id]')
                return 1
            item = int(av[2], 0) if len(av) > 2 else 0
            args = Writer().u64(int(av[0], 0)).u64(int(av[1], 0)).u32(item).build()
            r = s.request(10496, args, 8)
            print('资质升级: %s' % code_line(10496, r))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
