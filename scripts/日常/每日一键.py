#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每日一键 —— 登录后把每天要点的东西一次性走完（带失败重连重试）。

顺序见 core/daily.py:DAILY_STEPS（签到 / 奖励 / 活动 / 宝箱 / 签到扩展 / 好友送体力）
+ 邮件列表 11401 与全部领取 11406。返回码文案来自 core.parsers.result_text。

用法: python3 "scripts/日常/每日一键.py" [--server N]
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.daily import run_daily
from core.session import Session, load_cred, default_cred_path


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        return run_daily(s)
    finally:
        s.close()


if __name__ == '__main__':
    main()
