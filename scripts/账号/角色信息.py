#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""角色信息 —— 查询当前角色基础信息（名字等）（协议 10101 → 10102）。

用法: python3 "scripts/账号/角色信息.py"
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
        body = s.request(10101, b'')
        print("角色信息: 收到 %d 字节" % len(body))
        print(autodec.describe(10101, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
