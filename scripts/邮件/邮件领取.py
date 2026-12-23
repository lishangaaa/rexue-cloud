#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""邮件领取 —— 拉取邮件列表，解析 mailId，逐封领取附件（协议 11406 → 11407，u64 mailId）。

已实测：逐封返回 01（成功），领取后邮件从列表消失。
用法: python3 "scripts/邮件/邮件领取.py"
"""
import os, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path
from core.mailutil import parse_mails
from core.fmt import code_line


def claim_all_mails(s):
    """拉列表并领取全部邮件；返回 (领取成功数, 邮件总数)。"""
    b = s.request(11401, bytes([0]) + struct.pack('>Q', 0))
    ids = parse_mails(b)
    ok = 0
    for mid in ids:
        r = s.request(11406, struct.pack('>Q', mid))
        ok += (len(r) >= 1 and r[0] == 1)
        print("  领取 %s -> %s" % (hex(mid), code_line(11406, r)))
    return ok, len(ids)


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        ok, total = claim_all_mails(s)
        print("成功 %d / %d" % (ok, total))
        print("剩余邮件: %d" % len(parse_mails(s.request(11401, bytes([0]) + struct.pack('>Q', 0)))))
        return ok
    finally:
        s.close()


if __name__ == '__main__':
    main()
