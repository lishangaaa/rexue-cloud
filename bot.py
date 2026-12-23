#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""常驻协议机器人 —— 登录 → 心跳保活 → 每天自动跑一次「每日一键」。

用法:
    python3 bot.py --once      # 只跑一次每日动作然后退出
    python3 bot.py             # 常驻：每 20s 心跳，跨天自动跑每日；断线自动重登
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.daily import run_daily
from core.session import Session, load_cred, default_cred_path

HEARTBEAT_SEC = 20


def do_daily(s):
    report = run_daily(s, log=lambda m: print("[daily] " + m))
    return [x[0] for x in report if x[2]]


def main():
    cred = load_cred(default_cred_path())
    s = Session(cred)
    s.login()

    if '--once' in sys.argv:
        do_daily(s)
        s.close()
        return

    last_day = None
    while True:
        try:
            today = time.strftime('%Y-%m-%d')
            if last_day != today:
                print("[bot] 跑每日:", today)
                do_daily(s)
                last_day = today
            s.heartbeat()
            time.sleep(HEARTBEAT_SEC)
        except KeyboardInterrupt:
            break
        except Exception as e:
            print("[bot] 异常 %s，重连..." % e)
            time.sleep(3)
            try:
                s.relogin()
            except Exception as e2:
                print("[bot] 重登失败 %s，等 10s" % e2)
                time.sleep(10)
    s.close()


if __name__ == '__main__':
    main()
