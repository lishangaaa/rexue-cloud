"""每日一键的公共逻辑（scripts/日常/每日一键.py 与 bot.py 共用，避免两份列表走偏）。"""
import struct

from .mailutil import parse_mails
from .parsers import is_ok, result_text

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
    ("七天签到奖励", 16908, b''),
    ("月签到标记", 16912, b''),
    ("签到抽奖", 16914, b''),
    ("好友送体力", 11749, b''),
]


def run_daily(s, log=print):
    """按 DAILY_STEPS 跑一遍 + 领取邮件；返回 report[(name, proto, ok, text)]。"""
    report = []

    def step(name, proto, args=b''):
        try:
            r = s.request_retry(proto, args)
            code = r[0] if r else -1
            ok = is_ok(proto, code)
            txt = result_text(proto, code)
            report.append((name, proto, ok, txt))
            log("%-14s %-6d %s %s" % (name, proto, "OK " if ok else "-> ", txt))
            return r
        except Exception as e:
            report.append((name, proto, False, str(e)))
            log("%-14s %-6d ERR %s" % (name, proto, e))
            return None

    for name, proto, args in DAILY_STEPS:
        step(name, proto, args)

    # 邮件：拉列表 → 逐封领取
    try:
        b = s.request_retry(11401, bytes([0]) + struct.pack('>Q', 0))
        ids = parse_mails(b)
        log("邮件 %d 封" % len(ids))
        ok = 0
        for mid in ids:
            try:
                r = s.request_retry(11406, struct.pack('>Q', mid))
                ok += is_ok(11406, r[0] if r else -1)
            except Exception as e:
                log("  领取 %s ERR %s" % (hex(mid), e))
        report.append(("邮件领取", 11406, ok == len(ids), "%d/%d" % (ok, len(ids))))
        log("邮件领取 %d / %d" % (ok, len(ids)))
    except Exception as e:
        log("邮件失败: %s" % e)

    good = sum(1 for x in report if x[2])
    log("\n== 汇总: %d / %d 成功 ==" % (good, len(report)))
    return report
