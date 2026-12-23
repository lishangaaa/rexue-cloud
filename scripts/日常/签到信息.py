#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""签到信息 —— 查询每日签到状态（协议 16902 → 16903）。

用法: python3 "scripts/日常/签到信息.py"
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
        body = s.request(16902)
        print("签到信息: 收到 %d 字节" % len(body))
        print(autodec.describe(16902, body))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
