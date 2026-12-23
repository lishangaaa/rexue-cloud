#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""邮件未读数 —— 查询未读邮件数量（协议 11420 → 11421）。

响应结构（实测）：u16 分页数 n + n 个 u8（每页未读数）。
用法: python3 "scripts/邮件/邮件未读数.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core import autodec
from core.session import Session, load_cred, default_cred_path


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        body = s.request(11420, b'')
        if len(body) < 2:
            print(autodec.describe(11420, body))
            return body
        n = int.from_bytes(body[:2], 'big')
        pages = [body[2 + i] for i in range(n) if 2 + i < len(body)]
        print("未读邮件: %d 封" % sum(pages))
        print("各页未读: " + ("，".join("第%d页 %d 封" % (i + 1, v) for i, v in enumerate(pages)) or "无"))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
