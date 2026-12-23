#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公会信息 —— 13317 公会信息（只读）。

响应（在公会里）：u8 code(0=有公会，1=没有公会) + PM_FamilyInfo（按反汇编 update() 的读取顺序）：
  u32 id | str 名称 | u16 等级? | u32 会长id | str 会长名 | u32 ? | str ? | u16 ? | u32 ? | str 公告 | …
实测 ~220 字节；头部已解，后面成员/权限段未全解（剩余打 hex）。

用法: python3 "scripts/公会/公会信息.py"
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core import autodec
from core.fmt import code_line
from core.serbuffer import Reader
from core.session import Session, load_cred, default_cred_path


def parse_head(b):
    r = Reader(b)
    out = {'code': r.u8()}
    if out['code'] != 0:
        return out
    try:
        out['id'] = r.u32()
        out['name'] = r.str()
        out['level'] = r.u16()
        out['leader_id'] = r.u32()
        out['leader_name'] = r.str()
        out['notice'] = None
    except Exception:
        pass
    return out


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        b = s.request(13317, b'', 8)
        h = parse_head(b)
        print('公会信息 13317: %d 字节  %s' % (len(b), code_line(13317, b)))
        if h.get('code', 1) != 0:
            print('  （不在公会里）')
        else:
            print('  公会: %s (id=%s)' % (h.get('name'), h.get('id')))
            print('  等级?: %s  会长: %s (id=%s)' % (h.get('level'), h.get('leader_name'), h.get('leader_id')))
            fields, used, rest = autodec.decode_proto(13317, b, 'TK_UnionManager')
            if rest:
                print('  剩余 %d 字节: %s%s' % (len(rest) // 2, rest[:60], '...' if len(rest) > 60 else ''))
        return b
    finally:
        s.close()


if __name__ == '__main__':
    main()
