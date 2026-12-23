#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公会列表 —— 拉取全服公会列表（13305，参数 u8,u16,u16 = 0,0,0）。

响应：u8,u8 | u16 条数 | 若干条 PM_FamilySummary（id/名称/宣言/等级?/人数?/排名/公告…，
见 core/parsers.parse_family_list，1123 字节 10 条刚好解完）。
用法: python3 "scripts/公会/公会列表.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.parsers import parse_family_list
from core.session import Session, load_cred, default_cred_path


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        b = s.request(13305, b'\x00\x00\x00\x00\x00', 8)
        rows = parse_family_list(b)
        print("公会列表: %d 字节 / %d 个公会" % (len(b), len(rows)))
        for g in rows:
            print("  %-8d %-14s 排名=%-4d f3=%-5d f4=%-3d %s"
                  % (g['id'], g['name'], g['rank'], g['f3'], g['f4'], g['notice']))
        return rows
    finally:
        s.close()


if __name__ == '__main__':
    main()
