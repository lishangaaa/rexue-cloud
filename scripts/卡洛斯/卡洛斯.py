#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""卡洛斯（megawar 大战场）—— 信息 / 赛季 / 报名 / 购买 / 复活 / 技能（148xx）。

响应结构（sc_ 反汇编 + getter 偏移，2026-12-23 实测对齐）：
  14807 carlos_info  : 与卡拉狄加 15501 同构 —— 5×u16（次数/已用/可买/飞机等级/列表数量）
                       + 数量×u32 + u32 胜利气体 + u8 惩罚状态 + u32 惩罚时间（31 字节恰好解完）
  14852 carlos_season_info : u8 返回码 + u32 赛季结束时间戳
  14801 carlos_sign : 返回码（0=您加入了卡洛斯的队列！ 1=10秒内只能进行1次匹配 2=钻石不足 …）
  14847 unrequest / 14845 reborn / 14805 buy / 14815 war_base_info / 14820 self /
  14829 role_dtl(int,int) / 14831 replay(u64) / 14839 get_talk / 14841 get_rank /
  14849 rank_list(i8) / 14854 plane_select(i8) / 14856 use_plane_skill(u8,u32,u32)

实测（2026-12-23）：14807 → 次数 20 / 已用 3 / 可买 0 / 飞机等级 6 / 列表 [50,100,200] / 胜利气体 2500；
14852 → 赛季结束 1798595072；14801 报名 → 码 0 加入队列；14847 → 01。

用法:
    python3 "scripts/卡洛斯/卡洛斯.py" info | season | war-base | self | talk | rank
    python3 "scripts/卡洛斯/卡洛斯.py" sign | unrequest | buy | reborn
    python3 "scripts/卡洛斯/卡洛斯.py" rank-list <u8> | plane-select <i8>
    python3 "scripts/卡洛斯/卡洛斯.py" dtl <u32> <u32> | replay <u64>
    python3 "scripts/卡洛斯/卡洛斯.py" skill <u8> <u32> <u32>
"""
import datetime
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core import autodec
from core.fmt import code_line
from core.parsers import parse_galactica_info
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path

NOARG = {
    'sign': (14801, '报名'),
    'unrequest': (14847, '取消报名'),
    'buy': (14805, '购买次数'),
    'reborn': (14845, '复活'),
    'war-base': (14815, '战场基础信息'),
    'self': (14820, '个人数据'),
    'talk': (14839, '聊天记录'),
    'rank': (14841, '排行'),
}


def ts(v):
    try:
        return datetime.datetime.fromtimestamp(v).strftime('%Y-%m-%d %H:%M:%S')
    except (ValueError, OSError, OverflowError):
        return str(v)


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
            d = parse_galactica_info(s.request(14807))
            print('卡洛斯: 次数 %d（已用 %d，可买 %d）| 飞机等级 %d | 胜利气体 %d'
                  % (d['times'], d['cur_times'], d['buy_left'], d['plane_level'], d['win_gas']))
            print('  列表 %s | 惩罚状态 %d | 惩罚时间 %d' % (d['list'], d['punish_state'], d['punish_time']))
        elif cmd == 'season':
            r = s.request(14852, b'', 8)
            if len(r) >= 5:
                print('卡洛斯赛季: %s — 赛季结束时间 %s（%d）'
                      % (code_line(14852, r), ts(int.from_bytes(r[1:5], 'big')),
                         int.from_bytes(r[1:5], 'big')))
            else:
                print('卡洛斯赛季: %s' % code_line(14852, r))
        elif cmd in NOARG:
            proto, name = NOARG[cmd]
            r = s.request(proto, b'', 8)
            print('%s: %s' % (name, code_line(proto, r)))
            if proto in (14815, 14820, 14839, 14841) and r and not autodec.is_data_proto(proto):
                print('  （服务端附带 %d 字节数据，结构未解析）' % (len(r) - 1))
        elif cmd == 'rank-list':
            if not av:
                print('用法: rank-list <u8>')
                return 1
            r = s.request(14849, Writer().u8(int(av[0], 0)).build(), 8)
            print('排行列表(%s): %s' % (av[0], code_line(14849, r)))
        elif cmd == 'plane-select':
            if not av:
                print('用法: plane-select <i8>')
                return 1
            r = s.request(14854, Writer().u8(int(av[0], 0)).build(), 8)
            print('选飞机 %s: %s' % (av[0], code_line(14854, r)))
        elif cmd == 'dtl':
            if len(av) < 2:
                print('用法: dtl <u32> <u32>')
                return 1
            w = Writer().u32(int(av[0], 0)).u32(int(av[1], 0))
            r = s.request(14829, w.build(), 8)
            print('详情 %s: %s' % (','.join(av[:2]), code_line(14829, r) if r else '服务端没有返回数据'))
        elif cmd == 'replay':
            if not av:
                print('用法: replay <u64>')
                return 1
            r = s.request(14831, Writer().u64(int(av[0], 0)).build(), 8)
            print('战报 %s: %s（%d 字节）' % (av[0], code_line(14831, r), len(r)))
        elif cmd == 'skill':
            if len(av) < 3:
                print('用法: skill <u8> <u32> <u32>')
                return 1
            w = Writer().u8(int(av[0], 0)).u32(int(av[1], 0)).u32(int(av[2], 0))
            r = s.request(14856, w.build(), 8)
            print('技能 %s: %s' % (','.join(av[:3]), code_line(14856, r)))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
