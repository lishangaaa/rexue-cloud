#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""征服之岛（海洋占点）—— 信息 / 报名 / 购买 / 移动 / 攻击 / 占点 / 复活 / 技能（215xx）。

结构（sc_ 反汇编 + 实测，2026-12-23）：
  21506 conquerisland_info : 与 14807（卡洛斯）/ 15501（卡拉狄加）同构 —— 5×u16
                             （次数/已用/可买/飞机等级/列表数量）+ n×u32 + u32 胜利气体
                             + u8 惩罚状态 + u32 惩罚时间（31 字节恰好解完）
  21502 conquerisland_sign : u8 返回码 + u32 剩余次数（实测: 00 00000006 → 成功，6 次）
  21504 buy                : u8 码 + u16 + u16
  21511 war_base_info      : u8 码（不在战场时只回 1 字节 00）
  21515 move(i8) / 21517 stop / 21519 centre_dtl(i8) / 21521 attack(int,int,i8) /
  21523 centre_occupy(i8) / 21525 reborn / 21535 self(u16 count + …) / 21540 get_talk
  / 21544 use_plane_skill(u8,u32,u32) / 21550 use_plane_laser
  推送：21509（u16，收到后客户端会自动回包）、21511（战场基础信息）、215xx 战场更新
  界面证据：21000065「征服之岛报名成功」、21000085「您加入了征服之岛的队列！」、
            obj_conquest_count_myself.ccbi（「占点」）

用法:
    python3 "scripts/征服之岛/征服之岛.py" info | sign | unrequest | buy | reborn
    python3 "scripts/征服之岛/征服之岛.py" war-base | self | rank | talk
    python3 "scripts/征服之岛/征服之岛.py" move <点数 i8> | stop
    python3 "scripts/征服之岛/征服之岛.py" attack <roleID> <serverID> <i8>
    python3 "scripts/征服之岛/征服之岛.py" occupy <点 i8> | centre-dtl <点 i8>
    python3 "scripts/征服之岛/征服之岛.py" dtl <roleID> <serverID> | replay <u64>
    python3 "scripts/征服之岛/征服之岛.py" skill <u8> <u32> <u32>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_galactica_info
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path

NOARG = {
    'sign': (21501, '报名'),
    'unrequest': (21507, '取消报名'),
    'buy': (21503, '购买次数'),
    'reborn': (21524, '复活'),
    'war-base': (21510, '战场基础信息'),
    'self': (21534, '个人数据'),
    'rank': (21536, '排行'),
    'get-talk': (21540, '聊天记录'),
    'stop': (21516, '停止移动'),
}

ONE_U8 = {
    'move': (21514, '移动'),
    'occupy': (21522, '占点'),
    'centre-dtl': (21518, '中心点详情'),
}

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
            d = parse_galactica_info(s.request(21505))
            print('征服之岛: 次数 %d（已用 %d，可买 %d）| 飞机等级 %d | 胜利气体 %d'
                  % (d['times'], d['cur_times'], d['buy_left'], d['plane_level'], d['win_gas']))
            print('  列表 %s | 惩罚状态 %d | 惩罚时间 %d' % (d['list'], d['punish_state'], d['punish_time']))
        elif cmd == 'sign':
            r = s.request(21501, b'', 8)
            extra = ''
            if len(r) >= 5:
                extra = ' | 剩余次数 %d' % int.from_bytes(r[1:5], 'big')
            print('报名: %s%s' % (code_line(21501, r), extra))
        elif cmd in NOARG:
            proto, name = NOARG[cmd]
            r = s.request(proto, b'', 8)
            print('%s: %s' % (name, code_line(proto, r)))
        elif cmd in ONE_U8:
            if not av:
                print('要带一个 u8 参数')
                return 1
            proto, name = ONE_U8[cmd]
            r = s.request(proto, Writer().u8(int(av[0], 0)).build(), 8)
            print('%s %s: %s' % (name, av[0], code_line(proto, r)))
        elif cmd == 'attack':
            if len(av) < 3:
                print('用法: attack <roleID> <serverID> <i8>')
                return 1
            w = Writer().u32(int(av[0], 0)).u32(int(av[1], 0)).u8(int(av[2], 0))
            r = s.request(21520, w.build(), 8)
            print('攻击 %s: %s' % (','.join(av[:3]), code_line(21520, r)))
        elif cmd == 'dtl':
            if len(av) < 2:
                print('用法: dtl <roleID> <serverID>')
                return 1
            w = Writer().u32(int(av[0], 0)).u32(int(av[1], 0))
            r = s.request(21512, w.build(), 8)
            print('角色详情: %s（%d 字节）' % (code_line(21512, r), len(r)))
        elif cmd == 'replay':
            if not av:
                print('用法: replay <u64>')
                return 1
            r = s.request(21526, Writer().u64(int(av[0], 0)).build(), 8)
            print('战报 %s: %s（%d 字节）' % (av[0], code_line(21526, r), len(r)))
        elif cmd == 'talk':
            if not av:
                print('用法: talk <文字>')
                return 1
            r = s.request(21539, Writer().str(' '.join(av)).build(), 8)
            print('发聊天: %s' % code_line(21539, r))
        elif cmd == 'skill':
            if len(av) < 3:
                print('用法: skill <u8> <u32> <u32>')
                return 1
            w = Writer().u8(int(av[0], 0)).u32(int(av[1], 0)).u32(int(av[2], 0))
            r = s.request(21544, w.build(), 8)
            print('技能 %s: %s' % (','.join(av[:3]), code_line(21544, r)))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
