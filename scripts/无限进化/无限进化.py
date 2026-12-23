#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""无限进化（ger infinite）—— 信息 / 预览 / 进化（13811 / 13816 / 13813）。

结构（sc_ 反汇编 + 实测，2026-12-23）：
  13812 info    : u64 精灵uid + u16 条数 + 每条 (u8 属性id, u64, u64 数值)
                  （实测 180B = 10 条：属性 2/3/14/15/16/16/12/20/61/62）
  13817 preview : u64 uid + u8 code + u16 条数 + 同样条目（实测 181B）
  13814 rankup  : u64 uid + u8 返回码（==1 才继续读 u16/u8/u64/u64）→ 实测 9B（code 0）

用法:
    python3 "scripts/无限进化/无限进化.py" info <精灵 uid>
    python3 "scripts/无限进化/无限进化.py" preview <uid> <a u16> <b u16> <c u64>
    python3 "scripts/无限进化/无限进化.py" rankup  <uid> <a u16> <b u16> <c u64>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.parsers import parse_infinite_info, parse_infinite_preview
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path

def show_items(items):
    for it in items:
        print('  属性 %d: 数值 %d（附加 %d）' % (it['attr'], it['value'], it['a']))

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
            d = parse_infinite_info(s.request(13811, Writer().u64(int(av[0], 0)).build(), 8))
            print('无限进化信息: 精灵 uid=%d | %d 项' % (d['uid'], len(d['items'])))
            show_items(d['items'])
        elif cmd == 'preview':
            w = Writer().u64(int(av[0], 0)).u16(int(av[1], 0)).u16(int(av[2], 0)).u64(int(av[3], 0))
            d = parse_infinite_preview(s.request(13816, w.build(), 8))
            print('无限进化预览: uid=%d | 状态码 %d | %d 项' % (d['uid'], d['code'], len(d['items'])))
            show_items(d['items'])
        elif cmd == 'rankup':
            w = Writer().u64(int(av[0], 0)).u16(int(av[1], 0)).u16(int(av[2], 0)).u64(int(av[3], 0))
            r = s.request(13813, w.build(), 8)
            code = r[8] if len(r) >= 9 else -1
            print('无限进化: 返回码 %s' % (code if code != 1 else '成功（1）'))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
