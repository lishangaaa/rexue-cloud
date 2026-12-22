#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""邮件列表 —— 拉取邮件表（协议 11401 → 11402，参数 u8 表号 + u64 起始 id）。

返回 1458 字节原始数据（含邮件标题/正文/附件字段，结构未完全解析）。
用法: python3 "scripts/邮件/邮件列表.py"
"""
import os, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        body = s.request(11401, bytes([0]) + struct.pack('>Q', 0))
        print("邮件列表: 收到 %d 字节" % len(body))
        print(body[:200].hex())
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
