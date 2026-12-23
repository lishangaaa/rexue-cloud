#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""邮件列表 —— 拉取邮件表（协议 11401 → 11402，参数 u8 表号 + u64 起始 id）。

输出：邮件数量 + 每封的 id / 标题（正文里的附件字段结构未完全解析，领附件走 11406）。
注意：标题/正文的切片是在 parse_mails 的锚点扫描基础上补的，**当前老号邮箱已清空（0 封），没能用真实邮件复核**。
用法: python3 "scripts/邮件/邮件列表.py"            # 默认表 0
      python3 "scripts/邮件/邮件列表.py" 1          # 指定表号
"""
import os, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.mailutil import parse_mail_entries
from core.session import Session, load_cred, default_cred_path


def fetch(s, table=0, start=0):
    return s.request(11401, bytes([table]) + struct.pack('>Q', start))


def main():
    table = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        body = fetch(s, table)
        entries = parse_mail_entries(body)
        print("邮件列表(表 %d): %d 字节 / %d 封" % (table, len(body), len(entries)))
        for e in entries:
            print("  %-12s %s" % (hex(e['id']), e['title']))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
