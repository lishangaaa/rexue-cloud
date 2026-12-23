#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""免费宝箱开启 —— 开启免费宝箱（协议 12017 → 12018，参数 u8：宝箱序号 1 起）。

实测：u8=1 / u8=2 返回首字节 01（成功），u8=0 返回 03。
用法: python3 "scripts/抽卡/免费宝箱开启.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path
from core.fmt import code_line


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        for idx in (1, 2):
            r = s.request(12017, bytes([idx]))
            print("免费宝箱 %d: %s" % (idx, code_line(12017, r)))
        return None
    finally:
        s.close()


if __name__ == '__main__':
    main()
