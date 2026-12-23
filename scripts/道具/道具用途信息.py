#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""道具用途信息 —— 查询道具用途（use_info）（协议 10637 → 10638）。

用法: python3 "scripts/道具/道具用途信息.py"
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
        body = s.request(10637)
        print("道具用途信息: 收到 %d 字节" % len(body))
        print(autodec.describe(10637, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
