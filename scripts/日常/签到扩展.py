#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""签到扩展 —— 七天签到奖励 / 月签到标记 / 签到抽奖（16908 / 16912 / 16914）。

返回码文案（由 tools/code_text.py 从 libgame.so 自动提取）：
  16908 七天签到奖励：1=成功；其它码客户端不弹提示
  16912 月签到标记  ：1=成功；2=已经签到过
  16914 签到抽奖    ：1=成功；其它码 → 「次数不足」
用法: python3 "scripts/日常/签到扩展.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path
from core.fmt import code_line, ok_of

TASKS = [
    ("七天签到奖励", 16908),
    ("月签到标记", 16912),
    ("签到抽奖", 16914),
]


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        ok = 0
        for name, proto in TASKS:
            try:
                r = s.request(proto, b'', 8)
                good = ok_of(proto, r)
                ok += good
                print("%-10s %d %s %s" % (name, proto, "OK " if good else "-> ", code_line(proto, r)))
            except Exception as e:
                print("%-10s %d 超时/失败: %s" % (name, proto, e))
        print("完成: %d / %d 成功" % (ok, len(TASKS)))
        return ok
    finally:
        s.close()


if __name__ == '__main__':
    main()
