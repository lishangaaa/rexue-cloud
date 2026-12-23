#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""好友一键送体力 —— cs_friend_send_all_enargy（11749，无参）。

返回码文案（libgame.so 提取）：
  0 = 赠送失败；1 = 赠送成功
用法: python3 "scripts/好友/一键送体力.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path
from core.fmt import code_line


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        r = s.request(11749, b'', 8)
        print("好友一键送体力: %s" % code_line(11749, r))
        return r
    finally:
        s.close()


if __name__ == '__main__':
    main()
