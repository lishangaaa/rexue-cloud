#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""秘闻（祝福/图腾）—— 信息 / 精灵升星 / 图腾升级 / 生命进化（240xx）。

响应结构（sc_ 反汇编，2026-12-23 实测）：
  24001 gerBless_info        : u16 n1 + n1×u16（技能等级表，getSkillLevel/ifElfMax 读它）
                               + u16 n2 + n2×u16（秘闻图腾等级表）+ u16（实测 30B：4 项 + 8 项 + 1 值）
  24003 gerBless_up_ger      : u8 返回码 + u8 下标 + u16 新等级（码 1=已达最高星级, 2=碎片不足）
  24005 gerBless_up_totem    : u8 返回码 + u8 下标 + u16 新等级（码 0=升级成功!, 1=共鸣等级不足!, 2=材料不足!）
  24007 gerBless_life_evolution_info : u64 + 4×u16
  24009 gerBless_life_evolution      : u64 + u8 返回码 + 4×u16
  入口：gui_main_secret.ccbi（「普通秘闻权限的」「图腾可获取次数」）、obj_secret_attr_unit1（「当前未携带秘闻图腾」）

用法:
    python3 "scripts/秘闻/秘闻.py" info
    python3 "scripts/秘闻/秘闻.py" up-ger <下标 u8>
    python3 "scripts/秘闻/秘闻.py" up-totem <下标 u8>
    python3 "scripts/秘闻/秘闻.py" evo-info <u64>
    python3 "scripts/秘闻/秘闻.py" evo <u64>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_bless_info, parse_bless_up
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path

def show_info(d):
    print('秘闻信息:')
    print('  技能等级（%d 项）: %s' % (len(d['skill_levels']), ' '.join(str(x) for x in d['skill_levels']) or '无'))
    print('  秘闻图腾（%d 项）: %s' % (len(d['totem_levels']), ' '.join(str(x) for x in d['totem_levels']) or '无'))
    print('  其他数值: %d' % d['cur'])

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
            show_info(parse_bless_info(s.request(24000)))
        elif cmd in ('up-ger', 'up-totem'):
            if not av:
                print('要带下标（u8）')
                return 1
            proto = 24002 if cmd == 'up-ger' else 24004
            r = s.request(proto, Writer().u8(int(av[0])).build(), 8)
            up = parse_bless_up(r)
            extra = ''
            if 'index' in up and 'value' in up:
                extra = ' | 下标 %d → 新等级 %d' % (up['index'], up['value'])
            print('%s: %s%s' % ('精灵升星' if cmd == 'up-ger' else '图腾升级', code_line(proto, r), extra))
        elif cmd == 'evo-info':
            if not av:
                print('要带编号（u64）')
                return 1
            r = s.request(24006, Writer().u64(int(av[0])).build(), 8)
            if len(r) >= 8:
                vals = [int.from_bytes(r[8 + 2 * i:10 + 2 * i], 'big') for i in range(4)]
                print('生命进化信息: 编号 %d | 四个数值 %s' % (int.from_bytes(r[:8], 'big'), vals))
            else:
                print('生命进化信息: %s' % code_line(24006, r))
        elif cmd == 'evo':
            if not av:
                print('要带编号（u64）')
                return 1
            r = s.request(24008, Writer().u64(int(av[0])).build(), 8)
            if len(r) >= 9:
                vals = [int.from_bytes(r[9 + 2 * i:11 + 2 * i], 'big') for i in range(4)]
                print('生命进化: %s | 编号 %d | 四个数值 %s'
                      % (code_line(24008, r), int.from_bytes(r[:8], 'big'), vals))
            else:
                print('生命进化: %s' % code_line(24008, r))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
