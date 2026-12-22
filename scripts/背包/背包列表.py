#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""背包列表 —— 拉取背包物品列表（协议 10601 → 10602）。

用法: python3 "scripts/背包/背包列表.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        body = s.request(10601, b'')
        print("背包列表: 收到 %d 字节" % len(body))
        print(body.hex())
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
