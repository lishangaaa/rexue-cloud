#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""维度空间 —— 信息 / 开始 / 挑战 / 加属性 / 抽奖（协议 23901~23923）。

协议（参数来自 proto_map 与 man 层调用点）：
  23901 cs_DimensionSpace_info()              活动状态（开始/结束时间、所选星级）
  23903 cs_DimensionSpace_select(u8 star)     选星级
  23905 cs_DimensionSpace_maininfo()          当前挑战进度（怪物/战力/次数/星级）
  23907 cs_DimensionSpace_fight(u8 type, u8 idx)  挑战：type=1 普通（无次数 → 码1），
                                              type=3 跳过战斗（实测成功并返回战斗数据）
                                              idx = 关卡序号（界面传的是 当前层+1）
  23912 cs_DimensionSpace_add_attr(u8, u8, u32)   加属性（参数取自 23909 的配置表条目 + 数值）
  23914 cs_DimensionSpace_reward()            领奖（服务端不回包）
  23917 cs_DimensionSpace_refresh_reward()    刷新奖励（实测码 0 成功）
  23919 cs_DimensionSpace_roll()              抽奖（码 1 = 次数不足）
  23921 cs_DimensionSpace_rank(u8)            榜单（服务端不回包）

成功码：0 是成功（code_text 已标 ok=0：23907/23917/23919 + 本文件实测 23903/23912）。
实测（2026-12-23）：
  23901 → 02 | start=1797991200 end=1798034399 selectStar=1 firstEnter=0
  23903 star=1 → 00（成功），star=2 → 01（失败）
  23905 → dungeon_id=1 monster_id=2010 reward_dungeon_id=30 fight_count=3 star_list=[10,20,30]
  23907 type=1 idx=1 → 01 没有挑战次数；type=3 idx=1 → 00 + 1588B 战斗数据
  23917 → 00 成功；23919 → 01 次数不足；23909/23914/23921 服务端不回包

用法:
    python3 "scripts/维度空间/维度空间.py" info
    python3 "scripts/维度空间/维度空间.py" main
    python3 "scripts/维度空间/维度空间.py" select 1
    python3 "scripts/维度空间/维度空间.py" fight 3 1
    python3 "scripts/维度空间/维度空间.py" add-attr 0 0 0
    python3 "scripts/维度空间/维度空间.py" refresh-reward | roll | attr-cfg
    python3 "scripts/维度空间/维度空间.py" rank 0
"""
import datetime
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_dimension_info, parse_dimension_main, read_reward
from core.serbuffer import Reader, Writer
from core.session import Session, load_cred, default_cred_path


def try_req(s, proto, args=b'', timeout=3):
    """发请求；服务端不回包（超时）返回 None，不抛异常。"""
    try:
        return s.request(proto, args, timeout)
    except Exception:
        return None


def ts(v):
    if not v:
        return '0'
    return datetime.datetime.fromtimestamp(v).strftime('%Y-%m-%d %H:%M:%S')


def show_info(s):
    b = s.request(23901)
    d = parse_dimension_info(b)
    print('维度空间状态: %s | 开始 %s | 结束 %s | 所选星级 %s | 首次进入 %s'
          % ({0: '未开启', 1: '已开启', 2: '进行中'}.get(d['state'], d['state']),
             ts(d['start_time']), ts(d['end_time']), d['select_star'], d['first_enter']))
    return d


def show_main(s):
    b = s.request(23905)
    d = parse_dimension_main(b)
    rw = d['reward']
    print('维度空间进度: 关卡 %d | 怪物 %d(品质 %d) | 奖励关卡 %d | 所选星级 %d'
          % (d['dungeon_id'], d['monster_id'], d['monster_quality'],
             d['reward_dungeon_id'], d['select_star']))
    print('  维度之力 %d | 攻击 %d%% | 生命 %d%% | 剩余挑战次数 %d | 上关 %d'
          % (d['dimension_power'], d['atk_percent'], d['hp_percent'],
             d['fight_count'], d['last_dungeon_id']))
    print('  星级列表 %s | 奖励 %s' % (d['star_list'], fmt_reward(rw)))
    if d.get('rest'):
        print('  未解字段:', d['rest'])
    return d


def fmt_reward(rw):
    parts = []
    for it in rw['items']:
        parts.append('道具 %d×%d(阶%d)' % (it['id'], it['num'], it['rank']))
    for g in rw['gers']:
        parts.append('精灵 %d Lv%d 品质%d' % (g['id'], g['level'], g['quality']))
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
        if cmd == 'info':
            show_info(s)
        elif cmd == 'main':
            show_main(s)
        elif cmd == 'select':
            star = int(av[0]) if av else 1
            r = s.request(23903, Writer().u8(star).build(), 8)
            print('选择星级 %d: %s' % (star, code_line(23903, r)))
        elif cmd == 'fight':
            if len(av) < 2:
                print('用法: fight <type 1=普通 3=跳过战斗> <关卡序号>')
                return 1
            typ, idx = int(av[0]), int(av[1])
            r = s.request(23907, Writer().u8(typ).u8(idx).build(), 8)
            print('挑战%s idx=%d: %s' % ('（跳过战斗）' if typ == 3 else '（普通）', idx, code_line(23907, r)))
            if r and r[0] == 0 and len(r) > 1:
                print('  已进入战斗：服务端返回 %d 字节战斗数据（客户端直接切战斗场景）' % (len(r) - 1))
        elif cmd == 'add-attr':
            if len(av) < 3:
                print('用法: add-attr <a> <b> <value>（a/b 取自 attr-cfg 配置表）')
                return 1
            r = s.request(23912, Writer().u8(int(av[0])).u8(int(av[1])).u32(int(av[2])).build(), 8)
            print('加属性 %s,%s,%s: %s' % (av[0], av[1], av[2], code_line(23912, r)))
        elif cmd == 'refresh-reward':
            r = s.request(23917, b'', 8)
            print('刷新奖励: %s' % code_line(23917, r))
        elif cmd == 'roll':
            r = s.request(23919, b'', 8)
            print('抽奖: %s' % code_line(23919, r))
            if r and r[0] == 0:
                rd = Reader(r[1:])
                rw = read_reward(rd)
                rest = rd.rest()
                print('  奖励: %s%s' % (fmt_reward(rw), '' if not rest else '（另有 %d 字节未识别）' % len(rest)))
        elif cmd == 'attr-cfg':
            r = try_req(s, 23909)
            print('属性配置: %s' % ('服务端无响应（该功能当前不可用）' if r is None else '收到 %d 字节数据' % len(r)))
        elif cmd == 'rank':
            p = int(av[0]) if av else 0
            r = try_req(s, 23921, Writer().u8(p).build())
            print('榜单(%d): %s' % (p, '服务端无响应（该功能当前不可用）' if r is None else '收到 %d 字节数据' % len(r)))
        elif cmd == 'reward':
            r = try_req(s, 23914)
            print('领奖: %s' % ('服务端无响应（该功能当前不可用）' if r is None else '收到 %d 字节数据' % len(r)))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
