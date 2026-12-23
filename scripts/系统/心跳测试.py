#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""心跳测试 —— 发送心跳并等待服务端回包（协议 10013 → 10014）。

用法: python3 "scripts/系统/心跳测试.py"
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
        body = s.request(10013, b'')
        print("心跳测试: 收到 %d 字节" % len(body))
        print(autodec.describe(10013, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
