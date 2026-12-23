#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公会搜索 —— 按名字搜索公会（13339，参数 str）。

用法: python3 "scripts/公会/公会搜索.py" 小
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.parsers import parse_family_search
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path


def main():
    kw = sys.argv[1] if len(sys.argv) > 1 else ''
    if not kw:
        print('用法: python3 "scripts/公会/公会搜索.py" <名字关键字>')
        return 1
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        b = s.request(13339, Writer().str(kw).build(), 8)
        rows = parse_family_search(b)
        print("搜索 %r: 返回码 %02x，%d 个结果" % (kw, b[0] if b else -1, len(rows)))
        for g in rows:
            print("  %-8d %-14s f3=%-5d f4=%-3d %s"
                  % (g['id'], g['name'], g['f3'], g['f4'], g['notice']))
        return rows
    finally:
        s.close()


if __name__ == '__main__':
    main()
