#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""邮件未读数 —— 查询未读邮件数量（协议 11420 → 11421）。

用法: python3 "scripts/邮件/邮件未读数.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        body = s.request(11420, b'')
        print("邮件未读数: 收到 %d 字节" % len(body))
        print(body.hex())
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
