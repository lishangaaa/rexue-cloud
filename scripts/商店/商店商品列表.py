#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""商店商品列表 —— 拉取商店商品购买次数（10701 → 10702），中文逐条输出。

结构（sc_shop_buy_num 反汇编核对，实测 5186 字节 / 576 条刚好解完）：
  u16 条数 + 每条 (u16 商店id, u16 商品id, u16 已购次数, u16 限购上限, u8 可用标记)
  上限 65535 = 不限购。

用法:
    python3 "scripts/商店/商店商品列表.py"           # 按商店分组汇总 + 前 20 条
    python3 "scripts/商店/商店商品列表.py" -a        # 列出全部 576 条
    python3 "scripts/商店/商店商品列表.py" -s 50001  # 只看某个商店
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.parsers import parse_shop_buy_num
from core.session import Session, load_cred, default_cred_path


def main():
    show_all = '-a' in sys.argv
    only = None
    if '-s' in sys.argv:
        only = int(sys.argv[sys.argv.index('-s') + 1])
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        b = s.request(10701, b'', 8)
        items = parse_shop_buy_num(b)
    finally:
        s.close()
    if only is not None:
        items = [x for x in items if x['shop'] == only]
    shops = {}
    for it in items:
        shops.setdefault(it['shop'], 0)
        shops[it['shop']] += 1
    print('商店商品: 共 %d 条，%d 个商店' % (len(items), len(shops)))
    if not show_all:
        print('  商店分布（前 10）：' + '，'.join(
            '商店%d:%d个' % (k, v) for k, v in sorted(shops.items(), key=lambda kv: -kv[1])[:10]))
        print('  前 20 条（想全看加 -a）：')
    rows = items if show_all else items[:20]
    for it in rows:
        lim = '不限购' if it['limit'] == 65535 else ('限购 %d' % it['limit'])
        print('  商店%-6d 商品%-6d 已购 %-4d %s %s'
              % (it['shop'], it['goods'], it['bought'], lim,
                 '可买' if it['flag'] else '不可买'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
