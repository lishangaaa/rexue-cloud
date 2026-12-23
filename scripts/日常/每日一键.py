#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每日一键 —— 登录后把每天要点的东西一次性走完（带失败重连重试）。

顺序：每日签到 16904 → 每日奖励 11005(1) → 活动签到 11949 → 活动奖励 11947
      → 世界BOSS一键 16217 → 双打签到 21211 → 卡洛斯签到 14801
      → 免费宝箱 12017(1,2) → 七天签到奖励 16908 → 月签到标记 16912 → 签到抽奖 16914
      → 好友送体力 11749 → 邮件列表 11401 + 全部领取 11406

用法: python3 "scripts/日常/每日一键.py"
"""
import os, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path
from core.mailutil import parse_mails
from core.parsers import result_text, is_ok


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    report = []
    try:
        def step(name, proto, args=b'', judge=None):
            try:
                r = s.request_retry(proto, args)
                code = r[0] if r else None
                ok = is_ok(proto, code) if judge is None else judge(r)
                txt = result_text(proto, code)
                report.append((name, proto, ok, txt))
                print("%-14s %-6d %s %s" % (name, proto, "OK " if ok else "-> ", txt))
                return r
            except Exception as e:
                report.append((name, proto, False, str(e)))
                print("%-14s %-6d ERR %s" % (name, proto, e))
                return None

        step("每日签到", 16904)
        step("每日奖励领取", 11005, b'\x01')
        step("活动签到", 11949)
        step("活动奖励", 11947)
        step("世界BOSS一键", 16217)
        step("双打签到", 21211)
        step("卡洛斯签到", 14801)
        step("免费宝箱1", 12017, b'\x01')
        step("免费宝箱2", 12017, b'\x02')
        step("七天签到奖励", 16908)
        step("月签到标记", 16912)
        step("签到抽奖", 16914)
        step("好友送体力", 11749)

        # 邮件：拉列表 → 逐封领取
        try:
            b = s.request_retry(11401, bytes([0]) + struct.pack('>Q', 0))
            ids = parse_mails(b)
            print("邮件 %d 封" % len(ids))
            ok = 0
            for mid in ids:
                try:
                    r = s.request_retry(11406, struct.pack('>Q', mid))
                    ok += is_ok(11406, r[0] if r else -1)
                except Exception as e:
                    print("  领取 %s ERR %s" % (hex(mid), e))
            report.append(("邮件领取", 11406, ok == len(ids), "%d/%d" % (ok, len(ids))))
            print("邮件领取 %d / %d" % (ok, len(ids)))
        except Exception as e:
            print("邮件失败:", e)

        good = sum(1 for x in report if x[2])
        print("\n== 汇总: %d / %d 成功 ==" % (good, len(report)))
        return report
    finally:
        s.close()


if __name__ == '__main__':
    main()
