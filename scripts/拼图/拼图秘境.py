#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""拼图秘境 —— 状态检查 / 购买次数 / 购买步数 / 进入 / 挑战 / 移动方块 / 战斗 / 领取 / 停（230xx）。

协议（参数类型来自 proto_map）：
  23001 cs_puzzle_info()                    服务端不回包
  23007 cs_puzzle_fight_dungeon(u16)        挑战关卡
  23009 cs_puzzle_enter_dungeon(u16)        进入关卡（响应：u8 状态 + readDungeon）
  23011 cs_puzzle_buy_count()               买次数：码 0 = 成功 → u8 +0x50, u16 花费, u8 次数
                                            （码 1 = 已经没有购买次数了！ 码 2 = 购买失败）
  23013 cs_puzzle_buy_step()                买步数
  23015 cs_puzzle_cube_move(i8,i8,i8,i8)    移动方块（4 个有符号字节，响应：码 + 4 字节）
  23017 cs_puzzle_cube_fight(i8,i8)         方块战斗
  23019 cs_puzzle_check()                   检查（实测 36 字节全 0）
  23024 cs_puzzle_stop_game()               停止游戏
  23028 cs_puzzle_cube_reward()             领奖（响应就是 PM_RewardInfo，无返回码）

实测（2026-12-23）：23011 → 00 03 0096 03（码 0 成功：3 / 150 / 3）；
23019/23028 → 全 0；23013/23024 → 01；23015→01；23007/23009 → 01；23021 rank 不回包。

用法:
    python3 "scripts/拼图/拼图秘境.py" check | buy-count | buy-step | stop | cube-reward
    python3 "scripts/拼图/拼图秘境.py" enter 1 | fight 1
    python3 "scripts/拼图/拼图秘境.py" move 0 0 0 0
    python3 "scripts/拼图/拼图秘境.py" cube-fight 0 0
    python3 "scripts/拼图/拼图秘境.py" rank 0
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import read_reward
from core.serbuffer import Reader, Writer
from core.session import Session, load_cred, default_cred_path


def fmt_reward(rw):
    parts = []
    for it in rw['items']:
        parts.append('道具%d×%d' % (it['id'], it['num']))
    for g in rw['gers']:
        parts.append('精灵%d Lv%d 品质%d' % (g['id'], g['level'], g['quality']))
    return '，'.join(parts) if parts else '无'


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    av = sys.argv[2:]
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        if cmd == 'check':
            r = s.request(23019, b'', 8)
            print('检查: %s' % ('没有进行中的拼图（返回 %d 字节全 0）' % len(r) if r and not any(r) else '收到 %d 字节数据' % len(r)))
        elif cmd == 'cube-reward':
            r = s.request(23028, b'', 8)
            rd = Reader(r)
            rw = read_reward(rd)
            print('方块奖励: %s' % fmt_reward(rw))
        elif cmd == 'buy-count':
            r = s.request(23011, b'', 8)
            if r and r[0] == 0 and len(r) >= 5:
                rd = Reader(r[1:])
                print('买次数: 成功 — 已买 %d 次 / 花费 %d / 下次 %d'
                      % (rd.u8(), rd.u16(), rd.u8()))
            else:
                print('买次数: %s' % code_line(23011, r))
        elif cmd == 'buy-step':
            r = s.request(23013, b'', 8)
            print('买步数: %s' % code_line(23013, r))
        elif cmd == 'stop':
            r = s.request(23024, b'', 8)
            print('停止游戏: %s' % code_line(23024, r))
        elif cmd == 'enter':
            if not av:
                print('用法: enter <关卡 u16>')
                return 1
            r = s.request(23009, Writer().u16(int(av[0])).build(), 8)
            print('进入关卡 %s: %s（%d 字节）' % (av[0], code_line(23009, r), len(r)))
            if r and len(r) > 1:
                print('  服务端附带 %d 字节关卡数据' % (len(r) - 1))
        elif cmd == 'fight':
            if not av:
                print('用法: fight <关卡 u16>')
                return 1
            r = s.request(23007, Writer().u16(int(av[0])).build(), 8)
            print('挑战关卡 %s: %s' % (av[0], code_line(23007, r)))
        elif cmd == 'move':
            if len(av) < 4:
                print('用法: move <a> <b> <c> <d>（有符号字节，可传负数）')
                return 1
            w = Writer()
            for v in av[:4]:
                w.u8(int(v))
            r = s.request(23015, w.build(), 8)
            print('移动方块 %s: %s%s'
                  % (','.join(av[:4]), code_line(23015, r),
                     '（附带 %d 字节回显）' % (len(r) - 1) if len(r) > 1 else ''))
        elif cmd == 'cube-fight':
            if len(av) < 2:
                print('用法: cube-fight <a> <b>（有符号字节）')
                return 1
            w = Writer().u8(int(av[0])).u8(int(av[1]))
            r = s.request(23017, w.build(), 8)
            print('方块战斗 %s: %s（%d 字节）' % (','.join(av[:2]), code_line(23017, r), len(r)))
        elif cmd == 'rank':
            p = int(av[0]) if av else 0
            r = s.request(23021, Writer().u16(p).build(), 3)
            print('排行榜(%d): %s' % (p, '服务端无响应（该功能当前不可用）' if not r else '收到 %d 字节数据' % len(r)))
        elif cmd == 'info':
            r = s.request(23001, b'', 3)
            print('拼图信息: %s' % ('服务端无响应（该功能当前不可用）' if not r else '收到 %d 字节数据' % len(r)))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
