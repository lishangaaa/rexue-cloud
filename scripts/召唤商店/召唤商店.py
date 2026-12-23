#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""召唤商店（扭蛋/抽卡）—— 详情 / 查看 / 刷新 / 抽卡 / 免费抽（120xx）。

响应结构（sc_ 反汇编，2026-12-23 实测）：
  12021 box_shopboxdtl : 3 个商店 × 3 个 u32 刷新时间（9×u32 = 36 字节恰好解完；
                         反汇编 PM_CallShopInterface::sc_box_shopboxdtl 双重循环 3×3 调 setShopRefreshTime）
  12022 box_shop_view(int, i8)   → 3 字节以上 = 返回码 + 数据（没抽卡时只回 1 字节 03「您没有抽卡」）
  12024 box_shop_refresh(int, i8) / 12026 box_shop_get(int, i8) / 12028 box_free_get(int, int, int)
界面：gui_main_summon.ccbi（「扭蛋」）、gui_summon_one.ccbi（「恭喜主人获得」）

用法:
    python3 "scripts/召唤商店/召唤商店.py" detail
    python3 "scripts/召唤商店/召唤商店.py" view <商店 u32> [槽位 i8]
    python3 "scripts/召唤商店/召唤商店.py" refresh <商店 u32> [槽位 i8]
    python3 "scripts/召唤商店/召唤商店.py" get <商店 u32> [槽位 i8]
    python3 "scripts/召唤商店/召唤商店.py" free-get <商店 u32> <槽位 i8> <次数 u32>
    python3 "scripts/召唤商店/召唤商店.py" draw <卡池 id> [draw_type=2]   # 12003，24001 精灵 / 24002 装备 / 24100 神装
"""
import datetime
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_box_shop_dtl, parse_box_shop_draw
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path

def ts(v):
    if not v:
        return '无'
    try:
        return datetime.datetime.fromtimestamp(v).strftime('%m-%d %H:%M:%S')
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
        if cmd == 'detail':
            d = parse_box_shop_dtl(s.request(12020))
            print('召唤商店刷新时间:')
            for i, row in enumerate(d['shops']):
                print('  商店%d: %s' % (i + 1, ' | '.join(ts(x) for x in row)))
        elif cmd in ('view', 'refresh', 'get'):
            proto = {'view': 12022, 'refresh': 12024, 'get': 12026}[cmd]
            if not av:
                print('要带商店编号（u32）')
                return 1
            idx = int(av[1]) if len(av) > 1 else 0
            r = s.request(proto, Writer().u32(int(av[0])).u8(idx).build(), 8)
            print('%s: %s' % ({'view': '查看', 'refresh': '刷新', 'get': '抽卡'}[cmd], code_line(proto, r)))
            if len(r) > 1:
                print('  附带数据 %d 字节' % (len(r) - 1))
        elif cmd == 'batch':
            # 批量扭蛋：对同一商店循环调 12026，遇失败码就停
            if len(av) < 2:
                print('用法: batch <商店 u32> <次数> [槽位 i8]')
                return 1
            shop = int(av[0], 0)
            times = int(av[1], 0)
            idx = int(av[2], 0) if len(av) > 2 else 0
            okn = 0
            for i in range(times):
                r = s.request(12026, Writer().u32(shop).u8(idx).build(), 8)
                if r and r[0] == 0:
                    okn += 1
                    print('  第 %d 次抽取: 成功' % (i + 1))
                else:
                    print('  第 %d 次抽取: %s（停止）' % (i + 1, code_line(12026, r)))
                    break
            print('批量扭蛋完成: 成功 %d / 尝试 %d' % (okn, min(times, okn + 1)))
        elif cmd == 'draw':
            # 12003 cs_box_shop(卡池id, draw_type)：UU 助手用的「钻石购买10次」入口（draw_type=2）
            if not av:
                print('用法: draw <卡池 id> [draw_type]；卡池 24001 精灵 / 24002 装备 / 24100 神装')
                return 1
            pool = int(av[0], 0)
            dtype = int(av[1], 0) if len(av) > 1 else 2
            d = parse_box_shop_draw(s.request(12003, Writer().u32(pool).u8(dtype).build(), 8))
            print('扭蛋抽卡（卡池 %d，类型 %d）: %s' % (pool, dtype, code_line(12003, bytes([d['code']]))))
            if d['items']:
                print('  获得 %d 个物品：' % len(d['items']))
                for it in d['items']:
                    print('    类型 %d · 物品 %d × %d' % (it['kind'], it['id'], it['count']))
            if d['rest']:
                print('  剩余未解析 %d 字节' % (len(d['rest']) // 2))
        elif cmd == 'gacha':
            # 自动扭蛋（照 UU gacha.js）：3 个卡池按顺序各抽 N 次「钻石购买10次」(12003 draw_type=2)
            # 用法: gacha <精灵池次数> <装备池次数> <神装池次数>；0 跳过该池；失败即停
            if len(av) < 3:
                print('用法: gacha <精灵池次数> <装备池次数> <神装池次数>（0=跳过）')
                return 1
            pools = [(24001, '精灵'), (24002, '装备'), (24100, '神装')]
            total_ok = 0
            for (pool, name), cnt in zip(pools, av[:3]):
                n = int(cnt, 0)
                if n <= 0:
                    continue
                done = 0
                for i in range(n):
                    d = parse_box_shop_draw(s.request(12003, Writer().u32(pool).u8(2).build(), 8))
                    if d['code'] == 1:
                        done += 1
                        total_ok += 1
                        got = ' '.join('%d×%d' % (it['id'], it['count']) for it in d['items'])
                        print('  %s池 第%d次 成功: %s' % (name, i + 1, got[:120]))
                    else:
                        print('  %s池 第%d次 失败: %s → 停止该池' % (name, i + 1, code_line(12003, bytes([d['code']]))))
                        break
                print('%s池: 成功 %d / 计划 %d' % (name, done, n))
            print('自动扭蛋完成: 共成功 %d 次' % total_ok)
        elif cmd == 'free-get':
            if len(av) < 3:
                print('参数：<商店 u32> <槽位 i8> <次数 u32>')
                return 1
            args = Writer().u32(int(av[0])).u8(int(av[1])).u32(int(av[2])).build()
            r = s.request(12028, args, 8)
            print('免费抽: %s' % code_line(12028, r))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
