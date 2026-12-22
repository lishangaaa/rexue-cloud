#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""常驻协议机器人 —— 登录 → 心跳保活 → 每天自动跑一次「每日一键」。

用法:
    python3 bot.py --once      # 只跑一次每日动作然后退出
    python3 bot.py             # 常驻：每 20s 心跳，跨天自动跑每日；断线自动重登
"""
import os
import struct
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.session import Session, load_cred, default_cred_path
from core.mailutil import parse_mails

HEARTBEAT_SEC = 20

DAILY_STEPS = [
    ("每日签到", 16904, b''),
    ("每日奖励领取", 11005, b'\x01'),
    ("活动签到", 11949, b''),
    ("活动奖励", 11947, b''),
    ("世界BOSS一键", 16217, b''),
    ("双打签到", 21211, b''),
    ("卡洛斯签到", 14801, b''),
    ("免费宝箱1", 12017, b'\x01'),
    ("免费宝箱2", 12017, b'\x02'),
]


def run_daily(s):
    """跑一遍每日动作；返回成功项列表。"""
    done = []
    for name, proto, args in DAILY_STEPS:
        try:
            r = s.request_retry(proto, args)
            ok = bool(r) and r[0] == 1
            print("[daily] %-12s -> %s" % (name, r[:24].hex()))
            if ok:
                done.append(name)
        except Exception as e:
            print("[daily] %-12s ERR %s" % (name, e))
    try:
        b = s.request_retry(11401, bytes([0]) + struct.pack('>Q', 0))
        ids = parse_mails(b)
        ok = 0
        for mid in ids:
            try:
                r = s.request_retry(11406, struct.pack('>Q', mid))
                ok += (len(r) >= 1 and r[0] == 1)
            except Exception as e:
                print("[daily] mail %s ERR %s" % (hex(mid), e))
        print("[daily] 邮件领取 %d / %d" % (ok, len(ids)))
        done.append("邮件%d封" % ok)
    except Exception as e:
        print("[daily] 邮件失败:", e)
    return done


def main():
    cred = load_cred(default_cred_path())
    s = Session(cred)
    s.login()

    if '--once' in sys.argv:
        run_daily(s)
        s.close()
        return

    last_day = None
    while True:
        try:
            today = time.strftime('%Y-%m-%d')
            if last_day != today:
                print("[bot] 跑每日:", today)
                run_daily(s)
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
