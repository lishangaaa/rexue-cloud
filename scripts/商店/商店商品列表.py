#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""商店商品列表 —— 拉取商店/商品购买次数信息（协议 10701 → 10702）。

实测：返回 5186 字节（含各商品 id 与可买次数）。
用法: python3 "scripts/商店/商店商品列表.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path
from core import protocols as P


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        b = P.call(s, 'TK_ShopManager::cs_shop_buy_num')
        print("商店商品信息: 收到 %d 字节" % len(b))
        print(b[:200].hex())
        return b
    finally:
        s.close()


if __name__ == '__main__':
    main()
