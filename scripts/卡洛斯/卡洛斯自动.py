#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""卡洛斯自动打飞机 —— 报名 → 监听战场推送 → 自动攻击 / 复活。

协议（148xx，推送解析在 core/karos_battle.py）：
  14801 sign 报名       → 14802 返回码（0=已加入队列）
  14817 war_update      → 玩家列表（u16 n + n×(u32 roleID, u32 serverID, 玩家字段)）
  14828 update          → 玩家列表 + 矿点（同上 + u16 m + m×(u8 mineId, 矿点字段)）
  14821 self            → 自己（u32 roleID, u32 serverID, 玩家字段 + 技能列表）
  14824 attack(roleID, serverID, 目标字段146) 主动攻击某架飞机
  14822 mov(资源点id) / 14826 ownMine(资源点id) / 14833 mov_stop
  14845 reborn 复活
  14859 bomb_new / 14858 bomb_invalid 导弹推送

用法:
    python3 "scripts/卡洛斯/卡洛斯自动.py" listen [秒数]    # 报名后只监听，打印推送（调试）
    python3 "scripts/卡洛斯/卡洛斯自动.py" auto [秒数]      # 自动打（默认 180 秒）
    python3 "scripts/卡洛斯/卡洛斯自动.py" auto --no-sign   # 不报名，直接监听/打（已在队列/战场）
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core import autodec, karos_battle as kb
from core.fmt import code_line
from core.parsers import parse_role_info
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path

PUSH_NAMES = {
    14802: '报名结果', 14804: '飞机升级结果', 14806: '购买结果', 14808: '信息',
    14816: '战场基础信息', 14817: '战场更新(玩家)', 14819: '矿点详情', 14821: '自己+技能',
    14823: '移动结果', 14825: '攻击结果', 14827: '占领结果', 14828: '战场更新(玩家+矿点)',
    14830: '角色详情', 14832: '战报', 14840: '聊天记录', 14842: '排行', 14843: '聊天',
    14846: '复活结果', 14853: '赛季信息', 14857: '技能结果', 14858: '导弹失效', 14859: '新导弹',
}


def show_push(proto, body):
    name = PUSH_NAMES.get(proto, '')
    if proto == 14817:
        d = kb.parse_war_update(body)
        print('  [14817 战场更新] 玩家 %d 个%s' % (len(d['players']), ('：' + describe_players(d['players'])) if d['players'] else ''))
        return d
    if proto == 14828:
        d = kb.parse_update(body)
        print('  [14828 战场更新] 玩家 %d 个，矿点 %d 个%s'
              % (len(d['players']), len(d['mines']),
                 ('：' + describe_players(d['players'])) if d['players'] else ''))
        return d
    if proto == 14821:
        d = kb.parse_self(body)
        print('  [14821 自己] %s Lv%d 血量 %d 坐标 (%d,%d) 技能 %d 个%s'
              % (d.get('name', ''), d['level'], d['blood'], d['start_x'], d['start_y'],
                 len(d.get('skills', [])), (' 剩余 %d 字节' % (len(d['rest']) // 2)) if d.get('rest') else ''))
        return d
    if proto == 14859:
        d = kb.parse_bomb_new(body)
        print('  [14859 新导弹] %d→%d 技能位 %d 坐标(%d,%d) %d→%d 秒%s'
              % (d['server_id'], d['target_server'], d['skill_pos'], d['start_x'], d['start_y'],
                 d['start_sec'], d['end_sec'], (' 剩余 %d 字节' % (len(d['rest']) // 2)) if d.get('rest') else ''))
        return d
    if proto == 14858:
        arr = kb.parse_bomb_invalid(body)
        print('  [14858 导弹失效] %d 枚' % len(arr))
        return arr
    if proto == 14823:
        print('  [14823 移动] %s' % code_line(14823, body))
        return None
    print('  [%d %s] %s' % (proto, name or '推送', autodec.describe(proto, body).replace('\n', ' | ')[:200]))
    return None


def describe_players(players):
    parts = []
    for p in players[:6]:
        parts.append('%s(%d,%d) 血%d 坐标(%d,%d)'
                     % (p.get('name', '?'), p['role_id'], p['server_id'],
                        p['blood'], p['start_x'], p['start_y']))
    return '，'.join(parts)


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 1
    cmd = args[0]
    max_sec = 180.0
    no_sign = '--no-sign' in args
    for a in args[1:]:
        if not a.startswith('--'):
            try:
                max_sec = float(a)
            except ValueError:
                pass
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        role = parse_role_info(s.request(10101))
        my_role = role.get('role_id')
        print('我的角色: %s (role_id=%d)' % (role.get('name'), my_role))
        if not no_sign:
            r = s.request(14801, b'', 8)
            print('报名: %s' % code_line(14801, r))
            # 码 0=加入队列；4=重复报名（已经在队列里）也继续等；1=10秒内只能匹配一次 → 等一下再继续
            if r and r[0] not in (0, 4):
                if r[0] == 1:
                    print('10 秒内只能匹配一次，继续等待战场推送…')
                else:
                    print('报名没成功（%s），退出' % code_line(14801, r))
                    return 1

        players = {}
        self_player = None
        mines = {}
        t0 = time.time()
        last_action = 0.0
        last_reborn = 0.0
        n_atk = 0
        n_push = 0
        print('开始%s，最多 %.0f 秒（Ctrl+C 停）' % ('监听' if cmd == 'listen' else '自动战斗', max_sec))
        while time.time() - t0 < max_sec:
            p = s.poll(0.2)
            if p is not None:
                proto, body = p
                n_push += 1
                if proto in (14817, 14828, 14821, 14858, 14859, 14823):
                    d = show_push(proto, body)
                    if proto in (14817, 14828) and d:
                        for pl in d.get('players', []):
                            players[(pl['role_id'], pl['server_id'])] = pl
                        if proto == 14828:
                            for m in d.get('mines', []):
                                mines[m['id']] = m
                    elif proto == 14821 and d:
                        self_player = d
                        players[(d['role_id'], d['server_id'])] = d
                elif proto in PUSH_NAMES or 14800 <= proto < 14900:
                    show_push(proto, body)
                else:
                    continue

            if cmd != 'auto' or self_player is None:
                continue
            now = time.time()
            if now - last_action < 0.8:
                continue
            # 1) 自己死了/血空 → 复活
            if self_player.get('blood', 0) <= 0:
                if now - last_reborn > 3.0:
                    r = s.request(14845, b'', 5)
                    print('  → 复活: %s' % code_line(14845, r))
                    last_reborn = now
                    last_action = now
                continue
            # 2) 找最近的敌人（不是自己）
            me = (self_player['role_id'], self_player['server_id'])
            cands = [pl for k, pl in players.items()
                     if k != me and pl.get('blood', 0) > 0]
            if not cands:
                continue
            # 按坐标离自己近的优先（没坐标的排后面）
            def dist(pl):
                dx = pl.get('start_x', 0) - self_player.get('start_x', 0)
                dy = pl.get('start_y', 0) - self_player.get('start_y', 0)
                return abs(dx) + abs(dy)
            cands.sort(key=dist)
            tgt = cands[0]
            args = Writer().u32(tgt['role_id']).u32(tgt['server_id']).u8(tgt.get('target', 0)).build()
            r = s.request(14824, args, 3)
            n_atk += 1
            print('  → 攻击 %s(%d,%d) 血量 %d: %s'
                  % (tgt.get('name', '?'), tgt['role_id'], tgt['server_id'],
                     tgt.get('blood', 0), code_line(14825, r) if r else '无响应'))
            last_action = now
        print('结束：收到推送 %d 条，发起攻击 %d 次，玩家表 %d 个，矿点 %d 个'
              % (n_push, n_atk, len(players), len(mines)))
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
