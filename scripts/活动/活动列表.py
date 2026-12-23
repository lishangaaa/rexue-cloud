#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""活动列表 —— 拉取当前活动列表（协议 11901 → 11902）。

用法: python3 "scripts/活动/活动列表.py"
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
        body = s.request(11901, b'')
        print("活动列表: 收到 %d 字节" % len(body))
        print(autodec.describe(11901, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
