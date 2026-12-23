#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每日可领列表 —— 查询每日奖励可领取状态（协议 11001 → 11002）。

用法: python3 "scripts/日常/每日可领列表.py"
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
        body = s.request(11001, b'')
        print("每日可领列表: 收到 %d 字节" % len(body))
        print(autodec.describe(11001, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
