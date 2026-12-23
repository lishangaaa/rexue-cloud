#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一键签到合集 —— 把几个「无参数签到/领取」协议挨个发一遍。

包含：每日签到 16904、活动签到 11949、活动奖励 11947、
      世界BOSS一键 16217、双打签到 21211、卡洛斯签到 14801。
实测：11947/11949 返回 01 开头，16217 返回 01，21211 返回 01。
用法: python3 "scripts/日常/一键签到合集.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path
from core.fmt import code_line, ok_of

TASKS = [
    ("每日签到", 16904),
    ("活动签到", 11949),
    ("活动奖励", 11947),
    ("世界BOSS一键", 16217),
    ("双打签到", 21211),
    ("卡洛斯签到", 14801),
]


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        for name, proto in TASKS:
            try:
                r = s.request(proto, b'', 8)
                print("%-12s %d %s %s" % (name, proto, "OK " if ok_of(proto, r) else "-> ", code_line(proto, r)))
            except Exception as e:
                print("%-12s %d 超时/失败: %s" % (name, proto, e))
        return None
    finally:
        s.close()


if __name__ == '__main__':
    main()
