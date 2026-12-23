#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""精灵图鉴（gerBook）—— 图鉴条目 / 限时信息 / 限时榜奖励 / 交任务（232xx）。

实测（2026-12-23）：这个服务端只开了这几个协议，其余（23201 总览 / 23204 排行 / 23207 任务 /
23215 排行奖励 / 23218 能力 / 23224 限时排行）都 timeout。

  23214 gerbook_ger           : u8 + u32 + u16（客户端 Skip）+ u16 条数 + 条数×u8
                                （实测 9B：a=1, b=0, c=0, 0 条）
  23222 gerBook_timeLimitInfo : u32 + u32 + str（实测 10B：0 / 0 / 空串）
  23229 gerBook_limitRankReward : u16 条数 + 条数×(u16, u16, PM_RewardInfo)（实测 2B = 0 条）
  23210 gerBook_commitTask(u16) : 1 字节返回码（实测 02）

用法:
    python3 "scripts/精灵图鉴/精灵图鉴.py" ger [页 u32] [参数 u16]
    python3 "scripts/精灵图鉴/精灵图鉴.py" timelimit
    python3 "scripts/精灵图鉴/精灵图鉴.py" limit-reward
    python3 "scripts/精灵图鉴/精灵图鉴.py" commit <任务id u16>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import (parse_gerbook_ger, parse_gerbook_timelimit, parse_gerbook_limit_reward)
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
        if cmd == 'ger':
            a = int(av[0]) if len(av) > 0 else 0
            b = int(av[1]) if len(av) > 1 else 0
            r = s.request(23213, Writer().u32(a).u16(b).build(), 8)
            d = parse_gerbook_ger(r)
            print('图鉴条目: 头部 %d / %d / %d | 数量 %d%s'
                  % (d['a'], d['b'], d['c'], len(d['list']),
                     (' | 列表 ' + ' '.join(str(x) for x in d['list'][:40])) if d['list'] else ''))
        elif cmd == 'timelimit':
            d = parse_gerbook_timelimit(s.request(23222, b'', 8))
            print('图鉴限时信息: %d / %d | 文字 %s' % (d['a'], d['b'], d['text'] or '（空）'))
        elif cmd == 'limit-reward':
            d = parse_gerbook_limit_reward(s.request(23228, b'', 8))
            print('图鉴限时榜奖励: %d 条' % len(d['items']))
            for it in d['items']:
                print('  %d / %d → %s' % (it['a'], it['b'],
                                          ['数值%s' % '/'.join(str(x) for x in it['reward']['head'] if x)]))
        elif cmd == 'commit':
            if not av:
                print('用法: commit <任务id u16>')
                return 1
            r = s.request(23210, Writer().u16(int(av[0])).build(), 8)
            print('交图鉴任务 %s: %s' % (av[0], code_line(23210, r)))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
