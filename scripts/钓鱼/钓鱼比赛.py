#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""钓鱼比赛 —— 信息 / 开竿 / 收竿 / 排行 / 奖励（221xx）。

结构（sc_ 反汇编 + getter 偏移，2026-12-23）：
  22102 fishingCompetition_info : 28 字节
      u8 状态 | u32 开竿 | u32 咬钩 | u32 超时 | u8 鱼竿等级 | u8 鱼竿皮肤 |
      u32 目标鱼ID | u8 已钓数量 | u8 目标总数量 | u8 比赛状态 | u32 比赛时间 | u16 排名
  22104 fishingCompetition_rod_open : 码 0 = 成功（之后读 3 个时间戳）；非 0 = 失败提示（实测回 01）
  22106 fishingCompetition_rod_close(u32 时间) : 码 0 = 成功（之后 u32/u16/u8）
  22108 fishingCompetition_rank / 22112 fishingCompetition_reward : 探测 timeout

用法:
    python3 "scripts/钓鱼/钓鱼比赛.py" info
    python3 "scripts/钓鱼/钓鱼比赛.py" open
    python3 "scripts/钓鱼/钓鱼比赛.py" close [时间戳]
    python3 "scripts/钓鱼/钓鱼比赛.py" rank | reward
"""
import datetime
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_fishing_match_info
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path

def ts(v):
    if not v:
        return '无'
    try:
        return datetime.datetime.fromtimestamp(v).strftime('%m-%d %H:%M:%S')
    except (ValueError, OSError, OverflowError):
        return str(v)

def show_info(d):
    print('钓鱼比赛: 状态 %d | 比赛状态 %d | 排名 %s'
          % (d['state'], d['match_state'], d['rank'] or '无'))
    print('  开竿 %s | 咬钩 %s | 超时 %s'
          % (ts(d['ts_start']), ts(d['ts_bite']), ts(d['ts_timeout'])))
    print('  目标鱼 %d（已钓 %d / 共 %d）| 比赛时间 %s'
          % (d['target_id'], d['target_num'], d['target_total'], ts(d['match_ts'])))
    print('  鱼竿等级 %d | 鱼竿皮肤 %d' % (d['rod_level'], d['rod_skin']))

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
            show_info(parse_fishing_match_info(s.request(22101)))
        elif cmd == 'open':
            r = s.request(22103, b'', 8)
            print('钓鱼比赛开竿: %s' % code_line(22103, r))
        elif cmd == 'close':
            t = int(av[0]) if av else int(time.time())
            r = s.request(22105, Writer().u32(t).build(), 8)
            print('钓鱼比赛收竿: %s' % code_line(22105, r))
        elif cmd == 'rank':
            r = s.request(22107, b'', 8)
            print('钓鱼比赛排行: %s（%d 字节）' % (code_line(22107, r), len(r)))
        elif cmd == 'reward':
            r = s.request(22111, b'', 8)
            print('钓鱼比赛奖励: %s（%d 字节）' % (code_line(22111, r), len(r)))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
