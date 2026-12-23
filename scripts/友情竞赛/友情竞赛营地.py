#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""友情竞赛 / 营地 —— 营地列表、土地、种植、养动物、偷取、竞赛队伍、Boss（227xx）。

解析（来自反汇编，2026-12-23 实测对齐 57/14 字节恰好解完）：
  22781 camp_tent_list ：u16 条数 + 每条 (u16 帐篷id, u16 效果数, 效果×(u8,u8,u32))
  22795 camp_plant_list：u32 主人id + u16 条数 + 每条 (u8 序号, u16, u8, u32, u8, u32, u32)

成功码：这批协议 0 = 成功（code_text 已按「码 0 是成功文案」修正 ok=0，
例：22761 码0=购买成功 / 码1=土地还未解锁；22787 码0=偷取成功）。
实测（2026-12-23，probe 数据）：22780 3 个帐篷 21212/21213/21214（效果都为空），
22794 主人 100001 有 3 块地（序号 1/2/3 全空）；22705 create 空响应；
22712 search(0) → 0000；22718 answer → 010000；22741 boss_fight → 17163 字节战斗数据。

用法:
    python3 "scripts/友情竞赛/友情竞赛营地.py" tents
    python3 "scripts/友情竞赛/友情竞赛营地.py" plants
    python3 "scripts/友情竞赛/友情竞赛营地.py" random | update
    python3 "scripts/友情竞赛/友情竞赛营地.py" unlock 1 1
    python3 "scripts/友情竞赛/友情竞赛营地.py" plant-buy 1 100
    python3 "scripts/友情竞赛/友情竞赛营地.py" manure 1 1
    python3 "scripts/友情竞赛/友情竞赛营地.py" worm 1
    python3 "scripts/友情竞赛/友情竞赛营地.py" gain 1
    python3 "scripts/友情竞赛/友情竞赛营地.py" animal-buy 1 1 100
    python3 "scripts/友情竞赛/友情竞赛营地.py" animal-go 1 1
    python3 "scripts/友情竞赛/友情竞赛营地.py" animal-gain 1
    python3 "scripts/友情竞赛/友情竞赛营地.py" skin 21212
    python3 "scripts/友情竞赛/友情竞赛营地.py" steal 100001
    python3 "scripts/友情竞赛/友情竞赛营地.py" search 100001 | join 100001 | invite 100001
    python3 "scripts/友情竞赛/友情竞赛营地.py" answer 1 1 | task-commit 1 | bounty 1 1
    python3 "scripts/友情竞赛/友情竞赛营地.py" boss-red | boss-open | boss-active | boss-fight
    python3 "scripts/友情竞赛/友情竞赛营地.py" boss-box | boss-give 100001 | boss-view 100001
    python3 "scripts/友情竞赛/友情竞赛营地.py" kick-info 100001 | kick 100001
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_camp_lands, parse_camp_tents
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path

# 命令 → (proto, 参数类型, 名字)
SIMPLE = {
    'random': (22789, '', '随机玩家'),
    'update': (22778, '', '营地升级'),
    'create': (22705, '', '创建竞赛队伍'),
    'boss-red': (22732, '', 'Boss 红包'),
    'boss-open': (22737, '', '开法阵'),
    'boss-active': (22739, '', 'Boss 激活'),
    'boss-fight': (22741, '', 'Boss 挑战'),
    'boss-box': (22743, '', 'Boss 宝箱'),
}


def enc(spec, vals):
    w = Writer()
    types = [t for t in spec.split(',') if t]
    if len(vals) < len(types):
        raise ValueError('需要 %d 个参数: %s' % (len(types), spec))
    for t, v in zip(types, vals[:len(types)]):
        getattr(w, t)(int(v, 0))
    return w.build()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    av = sys.argv[2:]
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        if cmd == 'tents':
            b = s.request(22780)
            for t in parse_camp_tents(b):
                print('帐篷 %d: %d 个效果 %s' % (t['tent_id'], len(t['effects']),
                                              t['effects'] or ''))
        elif cmd == 'plants':
            b = s.request(22794)
            d = parse_camp_lands(b)
            print('营地主人 %d，%d 块地:' % (d['owner'], len(d['lands'])))
            for l in d['lands']:
                print('  地%s: %s' % (l['a'], l))
            if d.get('rest'):
                print('  未解字段:', d['rest'])
        elif cmd in SIMPLE:
            proto, _spec, name = SIMPLE[cmd]
            r = s.request(proto, b'', 8)
            print('%s: %s（%d 字节）' % (name, code_line(proto, r), len(r)))
            if r and len(r) > 1:
                print('  （服务端附带 %d 字节数据）' % (len(r) - 1))
        elif cmd in ('unlock', 'plant-buy', 'manure', 'worm', 'gain',
                     'animal-buy', 'animal-go', 'animal-gain', 'skin', 'steal',
                     'search', 'join', 'invite', 'answer', 'task-commit', 'bounty',
                     'boss-give', 'boss-view', 'kick-info', 'kick'):
            table = {
                'unlock': (22759, 'u8,u8', '解锁营地'),
                'plant-buy': (22761, 'u8,u16', '买种子/种植物'),
                'manure': (22763, 'u8,u16', '施肥'),
                'worm': (22765, 'u8', '除虫'),
                'gain': (22767, 'u8', '收获'),
                'animal-buy': (22769, 'u8,u8,u16', '雇佣动物'),
                'animal-go': (22774, 'u8,u8', '动物探险'),
                'animal-gain': (22776, 'u8', '动物收获'),
                'skin': (22782, 'u16', '换帐篷皮肤'),
                'steal': (22787, 'u32', '偷取'),
                'search': (22712, 'u32', '搜索队伍'),
                'join': (22714, 'u32', '加入队伍'),
                'invite': (22716, 'u32', '邀请'),
                'answer': (22718, 'u16,u8', '回应邀请'),
                'task-commit': (22721, 'u16', '提交任务'),
                'bounty': (22730, 'u8,u16', '悬赏任务提交'),
                'boss-give': (22745, 'u32', 'Boss 献祭'),
                'boss-view': (22747, 'u32', '查看他人 Boss'),
                'kick-info': (22749, 'u32', '踢人信息'),
                'kick': (22751, 'u32', '踢人'),
            }
            proto, spec, name = table[cmd]
            try:
                args = enc(spec, av)
            except ValueError as e:
                print(e)
                return 1
            r = s.request(proto, args, 8)
            print('%s(%s): %s（%d 字节）' % (name, ','.join(av), code_line(proto, r), len(r)))
            if r and len(r) > 1:
                print('  （服务端附带 %d 字节数据）' % (len(r) - 1))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
