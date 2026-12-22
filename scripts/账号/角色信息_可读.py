#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""角色信息_可读 —— 调 10101 并用 core.parsers.parse_role_info 解成可读字段。

用法: python3 "scripts/账号/角色信息_可读.py"
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path
from core.parsers import parse_role_info


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        b = s.request(10101)
        print(json.dumps(parse_role_info(b), ensure_ascii=False, indent=2))
        return b
    finally:
        s.close()


if __name__ == '__main__':
    main()
