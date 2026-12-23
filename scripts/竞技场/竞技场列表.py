#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""竞技场列表 —— 拉取 PVP 竞技场排行列表（协议 10801 → 10802）。

用法: python3 "scripts/竞技场/竞技场列表.py"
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
        body = s.request(10801)
        print("竞技场列表: 收到 %d 字节" % len(body))
        print(autodec.describe(10801, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
