#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""服务器公告 —— 拉取服务器公告列表（协议 10302 → 10303）。

用法: python3 "scripts/账号/服务器公告.py"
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
        body = s.request(10302, bytes(4))
        print("服务器公告: 收到 %d 字节" % len(body))
        print(autodec.describe(10302, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
