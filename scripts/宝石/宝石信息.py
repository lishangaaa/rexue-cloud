#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""宝石信息 —— 查询宝石（石）信息（协议 10901 → 10902）。

用法: python3 "scripts/宝石/宝石信息.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core import autodec
from core.session import Session, load_cred, default_cred_path


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        body = s.request(10901)
        print("宝石信息: 收到 %d 字节" % len(body))
        print(autodec.describe(10901, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
