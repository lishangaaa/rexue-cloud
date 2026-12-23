#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""无尽塔（rushTower）—— 时间 / 排行奖励 / 商店 / 个人记录 / 挑战 / 买次数（236xx）。

响应结构（sc_ 反汇编 + 实测，2026-12-23）：
  23602 rushTower_time      : u32 开始, u32 结束, u32 展示（12 字节）
  23610 rushTower_rankReward: u16 条数 + 每条 (u32 排名起, u32 排名止, PM_RewardInfo)
                              实测 5 条：1-1 / 2-3 / 4-10 / 11-50 / 51-200（162 字节恰好解完）
  23621 rushTower_shop      : u16 条数 + 每条 (u32 id, PM_RewardInfo, u32 a, u32 b, u32 c)
                              （ShopItem::Read；实测 3 条 136 字节解完，a/b 似价格/限购）
  23615 rushTower_towerPlayer(u32) : u32 + u16 + …（实测只回 6 字节 0）
  23617 rushTower_fight     : 战斗大包（实测 5415 字节，TK_NetStructFight 未解）
  23619 rushTower_buyFightCount : u8 + u16（实测 3 字节 00 0001）
  23623 rushTower_shopBuy(u32,u32) : 实测 4 字节 0000 0001
  23611 rushTower_info      : 实测 timeout（服务端可能没开 / 要特定状态）
  23603 worldProgress / 23606 rank(u8) / 23624~23629 排行奖励: 探测到 timeout / 有回包见 docs

用法:
    python3 "scripts/无尽塔/无尽塔.py" time | rank-reward | shop | buy-fight | world-progress
    python3 "scripts/无尽塔/无尽塔.py" tower-player <u32>
    python3 "scripts/无尽塔/无尽塔.py" rank <u8>
    python3 "scripts/无尽塔/无尽塔.py" fight
    python3 "scripts/无尽塔/无尽塔.py" shop-buy <u32> <u32>
"""
import datetime
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_tower_time, parse_tower_rank_reward, parse_tower_shop
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path

def ts(v):
    if not v:
        return '无'
    try:
        return datetime.datetime.fromtimestamp(v).strftime('%Y-%m-%d %H:%M:%S')
    except (ValueError, OSError, OverflowError):
        return str(v)

def fmt_reward(rw):
    parts = ['道具%d×%d' % (it['id'], it['num']) for it in rw['items']]
    parts += ['精灵%d Lv%d' % (g['id'], g['level']) for g in rw['gers']]
    if not parts and any(rw['head']):
        parts = ['数值 %s' % '/'.join(str(x) for x in rw['head'] if x)]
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
        if cmd == 'time':
            d = parse_tower_time(s.request(23601))
            print('无尽塔时间: 开始 %s | 结束 %s | 展示 %s'
                  % (ts(d['start_time']), ts(d['end_time']), ts(d['show_time'])))
        elif cmd == 'rank-reward':
            d = parse_tower_rank_reward(s.request(23609))
            print('无尽塔排行奖励:')
            for it in d['ranks']:
                print('  第 %d - %d 名: %s' % (it['rank_lo'], it['rank_hi'], fmt_reward(it['reward'])))
        elif cmd == 'shop':
            d = parse_tower_shop(s.request(23620))
            print('无尽塔商店（%d 项）:' % len(d['items']))
            for it in d['items']:
                print('  #%d: %s | 价格/限购 %d / %d' % (it['id'], fmt_reward(it['reward']), it['a'], it['b']))
        elif cmd == 'tower-player':
            if not av:
                print('用法: tower-player <u32>')
                return 1
            r = s.request(23614, Writer().u32(int(av[0])).build(), 8)
            if len(r) >= 6:
                print('无尽塔玩家记录: 第 %d 名，%d 层' % (int.from_bytes(r[:4], 'big'), int.from_bytes(r[4:6], 'big')))
            else:
                print('无尽塔玩家记录: %s（%d 字节）' % (code_line(23614, r), len(r)))
        elif cmd == 'rank':
            if not av:
                print('用法: rank <u8>')
                return 1
            r = s.request(23606, Writer().u8(int(av[0])).build(), 8)
            print('无尽塔排行(%s): %s（%d 字节）' % (av[0], code_line(23606, r), len(r)))
        elif cmd == 'fight':
            r = s.request(23616, b'', 10)
            print('无尽塔挑战: %s（%d 字节战斗数据）' % (code_line(23616, r), len(r)))
        elif cmd == 'buy-fight':
            r = s.request(23618, b'', 8)
            if len(r) >= 3:
                print('买挑战次数: %s | 数值 %d' % (code_line(23618, r), int.from_bytes(r[1:3], 'big')))
            else:
                print('买挑战次数: %s' % code_line(23618, r))
        elif cmd == 'shop-buy':
            if len(av) < 2:
                print('用法: shop-buy <u32> <u32>')
                return 1
            w = Writer().u32(int(av[0])).u32(int(av[1]))
            r = s.request(23622, w.build(), 8)
            print('商店兑换 %s: %s（%d 字节）' % (','.join(av[:2]), code_line(23622, r), len(r)))
        elif cmd == 'world-progress':
            r = s.request(23603, b'', 8)
            print('无尽塔世界进度: %s（%d 字节）' % (code_line(23603, r), len(r)))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
