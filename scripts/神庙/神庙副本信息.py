#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""神庙副本信息 —— 查询神庙副本状态（协议 9901 → 9902）。

用法: python3 "scripts/神庙/神庙副本信息.py"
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
        body = s.request(9901)
        print("神庙副本信息: 收到 %d 字节" % len(body))
        print(autodec.describe(9901, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
