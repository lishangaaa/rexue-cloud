#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每日签到 —— 触发一次每日签到（协议 16904 → 16905），前后各查一次签到信息。

用法: python3 "scripts/日常/每日签到.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core import autodec
from core.session import Session, load_cred, default_cred_path
from core.fmt import code_line


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        before = s.request(16902)          # 签到信息
        print("签到信息(前):")
        print(autodec.describe(16902, before))
        r = s.request(16904)               # 执行签到
        print("签到结果: %s" % code_line(16904, r))
        after = s.request(16902)
        print("签到信息(后):")
        print(autodec.describe(16902, after))
        return r
    finally:
        s.close()


if __name__ == '__main__':
    main()
