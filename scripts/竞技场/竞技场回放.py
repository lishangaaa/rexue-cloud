#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""竞技场回放 —— 拉取前八名回放记录（协议 10806 → 10807）。

用法: python3 "scripts/竞技场/竞技场回放.py"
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
        body = s.request(10806)
        print("竞技场回放: 收到 %d 字节" % len(body))
        print(autodec.describe(10806, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
