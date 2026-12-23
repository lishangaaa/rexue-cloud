#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""天赋（talent）—— 信息 / 学习 / 撤销 / 冷却（146xx，TK_RoleTalentManager）。

反向结构（sc_ 反汇编 + 实测，2026-12-23）：
  14601 cs_talent_get_info → 14602：u16 条数 + 条数×(u32 天赋id, u32 数值) + u16 + u32
        （实测 880B：109 条，id 从 12001 起；数值全 0）
  14604 cs_talnet_study(int 天赋id) → 14605：u8 码 + 3×u32 + u16（15B）
        文案：2/6 神奇果实不足 / 3 已达到顶级
  14606 cs_talent_undo(int) → 14607：1B 码（实测 02）
  14608 cs_talent_cooldown(int) → 14609：1B 码（实测 02）

用法:
    python3 "scripts/天赋/天赋.py" info
    python3 "scripts/天赋/天赋.py" study <天赋id>
    python3 "scripts/天赋/天赋.py" undo <天赋id>
    python3 "scripts/天赋/天赋.py" cooldown <天赋id>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_talent_info
from core.serbuffer import Writer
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
            d = parse_talent_info(s.request(14601))
            print('天赋信息: %d 项（已学 %d 个）'
                  % (len(d['items']), sum(1 for it in d['items'] if it['value'])))
            for it in d['items'][:12]:
                print('  天赋 %d: 数值 %d' % (it['id'], it['value']))
            if len(d['items']) > 12:
                print('  ... 共 %d 项' % len(d['items']))
        elif cmd in ('study', 'undo', 'cooldown'):
            proto = {'study': 14604, 'undo': 14606, 'cooldown': 14608}[cmd]
            if not av:
                print('要带天赋 id')
                return 1
            r = s.request(proto, Writer().u32(int(av[0], 0)).build(), 8)
            print('%s 天赋 %s: %s' % ({'study': '学习', 'undo': '撤销', 'cooldown': '冷却'}[cmd],
                                    av[0], code_line(proto, r)))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
