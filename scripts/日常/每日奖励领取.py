#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每日奖励领取 —— 领取每日可领列表里的奖励（协议 11005 → 11006，参数 u8=1）。

实测：调用前 每日可领列表(11001) 返回末字节 00，调用后变 01。
用法: python3 "scripts/日常/每日奖励领取.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core import autodec
from core.session import Session, load_cred, default_cred_path
from core.fmt import code_line


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        print("每日可领列表(前):")
        print(autodec.describe(11001, s.request(11001)))
        r = s.request(11005, b'\x01')   # u8 = 1
        print("领取结果: %s" % code_line(11005, r))
        print("每日可领列表(后):")
        print(autodec.describe(11001, s.request(11001)))
        return r
    finally:
        s.close()


if __name__ == '__main__':
    main()
