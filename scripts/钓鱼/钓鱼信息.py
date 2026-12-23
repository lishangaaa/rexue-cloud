#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""钓鱼信息 —— 21801 钓鱼信息 / 21809 鱼篓（只读）。

字段按 libgame.so 里 sc_fishing_info 的 Read* 顺序自动编号（语义未完全确认，标为 f0/f1…）。
返回码：1 = 成功（客户端对这两个响应只解数据，不弹提示）。
用法: python3 "scripts/钓鱼/钓鱼信息.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core import autodec
from core.session import Session, load_cred, default_cred_path


def show(s, name, proto):
    body = s.request(proto, b'', 8)
    print('%s (%d): %d 字节' % (name, proto, len(body)))
    fields, used, rest = autodec.decode_proto(proto, body, 'PM_FishManager')
    if not fields:
        print('  原始 hex: %s' % body.hex())
        return body
    print('  ' + '  '.join('f%d(%s)=%s' % (i, t, v) for i, (t, v) in enumerate(fields)))
    if rest:
        print('  剩余 %d 字节: %s%s' % (len(rest) // 2, rest[:100], '...' if len(rest) > 100 else ''))
    return body


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        show(s, '钓鱼信息', 21801)
        show(s, '鱼篓', 21809)
    finally:
        s.close()


if __name__ == '__main__':
    main()
