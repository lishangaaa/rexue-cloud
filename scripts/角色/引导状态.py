#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""引导状态 —— 查询新手指引状态（协议 10153 → 10154）。

用法: python3 "scripts/角色/引导状态.py"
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
        body = s.request(10153)
        print("引导状态: 收到 %d 字节" % len(body))
        print(autodec.describe(10153, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
