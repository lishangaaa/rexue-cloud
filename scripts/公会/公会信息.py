#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公会信息 —— 13317 公会信息（只读）。

字段按 sc_family_get_info 的 Read* 顺序自动编号（语义未完全确认）。
返回码：1 = 成功；其它码客户端不弹提示（多半是「还没有公会」）。
用法: python3 "scripts/公会/公会信息.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core import autodec
from core.fmt import code_line
from core.session import Session, load_cred, default_cred_path


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        body = s.request(13317, b'', 8)
        print('公会信息 13317: %d 字节  %s' % (len(body), code_line(13317, body)))
        fields, used, rest = autodec.decode_proto(13317, body, 'TK_UnionManager')
        if fields:
            print('  ' + '  '.join('f%d(%s)=%s' % (i, t, v) for i, (t, v) in enumerate(fields)))
        if rest:
            print('  剩余 %d 字节: %s%s' % (len(rest) // 2, rest[:120], '...' if len(rest) > 120 else ''))
        return body
    finally:
        s.close()


if __name__ == '__main__':
    main()
