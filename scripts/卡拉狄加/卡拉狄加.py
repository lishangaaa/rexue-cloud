#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""卡拉狄加 —— 信息 / 报名 / 买次数 / 移动 / 技能 / 战报（155xx）。

响应结构（sc_ 反汇编 + getter 偏移 2026-12-23）：
  15502 cs_galatica_info（sc_galatiac_info，客户端拼写如此）:
        u16 times, u16 curTimes, u16 buyLeft, u16 planeLevel, u16 n + n×u32,
        u32 winGas, u8 punishState, u32 punishTime（31B 恰好解完）
  15518 war_base_info → 1B；15520 self → 26B（PM_Galactica_Player 结构）
  15505 buy → 码 0=成功（+u16,u16），码 1=钻石不够，其它=达到了购买上限
  15522 mov(i8) / 15549 mov_in(i8) → 1B 码（1=成功）
  15522 mov 错误文案：2=正在移动中，4=飞机被禁锢不能移动
  15503 sign → 码 0=您加入了卡拉狄加的队列！(1=您不是队长 / 2=钻石不够 / 4=重复报名 …)
  15547 unrequest → 码 0=您退出了卡拉狄加的队列！
  15551 use_plane_skill(u8, u32, u32) / 15557 use_plane_laser(u16 n, n×u32×3)
  15524 attack(u32,u32,i8) / 15529 dtl(u32,u32) / 15531 replay(u64)

实测（2026-12-23）：15501 → times 6 cur 1 buyLeft 2 planeLevel 20 list [50,100,200] winGas 500；
15503 → 00 加入队列成功；15505 → 00 0002 0001；15522/15549 → 01 成功；15518 → 00。

用法:
    python3 "scripts/卡拉狄加/卡拉狄加.py" info
    python3 "scripts/卡拉狄加/卡拉狄加.py" self | war-base | rank | talk
    python3 "scripts/卡拉狄加/卡拉狄加.py" sign | unrequest | buy | reborn | mov-stop
    python3 "scripts/卡拉狄加/卡拉狄加.py" mov <i8> | mov-in <i8>
    python3 "scripts/卡拉狄加/卡拉狄加.py" attack <u32> <u32> <i8>
    python3 "scripts/卡拉狄加/卡拉狄加.py" dtl <u32> <u32> | replay <u64>
    python3 "scripts/卡拉狄加/卡拉狄加.py" skill <u8> <u32> <u32> | laser <u32> <u32> <u32>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_galactica_info
from core.serbuffer import Reader, Writer
from core.session import Session, load_cred, default_cred_path

NOARG = {
    'sign': (15503, '报名'),
    'unrequest': (15547, '退出队列'),
    'buy': (15505, '买次数'),
    'war-base': (15518, '战场基础信息'),
    'self': (15520, '我的信息'),
    'mov-stop': (15533, '停止移动'),
    'talk': (15539, '聊天记录'),
    'rank': (15541, '排行'),
    'reborn': (15545, '复活'),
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
            d = parse_galactica_info(s.request(15501))
            print('卡拉狄加: 次数 %d(已用 %d, 可买 %d) | 飞机等级 %d | 胜利气体 %d'
                  % (d['times'], d['cur_times'], d['buy_left'], d['plane_level'], d['win_gas']))
            print('  列表 %s | 惩罚状态 %d | 惩罚时间 %d%s'
                  % (d['list'], d['punish_state'], d['punish_time'],
                     (' | 未解字段 ' + d['rest']) if d.get('rest') else ''))
        elif cmd in NOARG:
            proto, name = NOARG[cmd]
            r = s.request(proto, b'', 8)
            print('%s: %s' % (name, code_line(proto, r)))
            if proto == 15505 and r and r[0] == 0 and len(r) >= 5:
                rd = Reader(r[1:])
                print('  回显 u16=%d u16=%d' % (rd.u16(), rd.u16()))
            elif proto == 15520:
                print('  （个人/基地数据 %d 字节，结构未解析）' % len(r))
        elif cmd in ('mov', 'mov-in'):
            if not av:
                print('用法: %s <i8>' % cmd)
                return 1
            proto = 15522 if cmd == 'mov' else 15549
            r = s.request(proto, Writer().u8(int(av[0], 0)).build(), 8)
            print('%s %s: %s' % (cmd, av[0], code_line(proto, r)))
        elif cmd == 'attack':
            if len(av) < 3:
                print('用法: attack <u32> <u32> <i8>')
                return 1
            w = Writer().u32(int(av[0], 0)).u32(int(av[1], 0)).u8(int(av[2], 0))
            r = s.request(15524, w.build(), 8)
            print('攻击 %s: %s' % (','.join(av[:3]), code_line(15524, r)))
        elif cmd == 'dtl':
            if len(av) < 2:
                print('用法: dtl <u32> <u32>')
                return 1
            w = Writer().u32(int(av[0], 0)).u32(int(av[1], 0))
            r = s.request(15529, w.build(), 8)
            print('详情 %s: %s' % (','.join(av[:2]), code_line(15529, r) if r else '服务端没有返回数据'))
        elif cmd == 'replay':
            if not av:
                print('用法: replay <u64>')
                return 1
            r = s.request(15531, Writer().u64(int(av[0], 0)).build(), 8)
            print('战报 %s: %s（%d 字节）' % (av[0], code_line(15531, r), len(r)))
        elif cmd == 'skill':
            if len(av) < 3:
                print('用法: skill <u8> <u32> <u32>')
                return 1
            w = Writer().u8(int(av[0], 0)).u32(int(av[1], 0)).u32(int(av[2], 0))
            r = s.request(15551, w.build(), 8)
            print('技能 %s: %s' % (','.join(av[:3]), code_line(15551, r)))
        elif cmd == 'laser':
            if len(av) < 3:
                print('用法: laser <u32> <u32> <u32>')
                return 1
            w = Writer().u16(1)  # 数组长度
            w.u32(int(av[0], 0)).u32(int(av[1], 0)).u32(int(av[2], 0))
            r = s.request(15557, w.build(), 8)
            print('激光 %s: %s' % (','.join(av[:3]), code_line(15557, r) if r else '服务端没有返回数据'))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
