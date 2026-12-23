#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""好友列表 —— 拉取好友列表（参数 1 = 好友）（协议 11701 → 11702）。

用法: python3 "scripts/好友/好友列表.py"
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
        body = s.request(11701, bytes([1]))
        print("好友列表: 收到 %d 字节" % len(body))
        print(autodec.describe(11701, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
