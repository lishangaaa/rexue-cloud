#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""斗技场信息 —— 拉取斗技场信息（协议 10229 → 10230）。

用法: python3 "scripts/竞技场/斗技场信息.py"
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
        body = s.request(10229)
        print("斗技场信息: 收到 %d 字节" % len(body))
        print(autodec.describe(10229, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
