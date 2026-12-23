#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量调协议（一次登录连发多条），打印返回码文案 + 首段 hex。

用法:
    python3 tools/batch_call.py 23901 23905
    python3 tools/batch_call.py 23903:u8=0,1 23907:u8=1,u8=1
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path


def encode(spec):
    w = Writer()
    if not spec:
        return b''
    for part in spec.split(','):
        if '=' not in part:
            raise ValueError('bad arg: %r' % part)
        k, v = part.split('=', 1)
        k = k.strip().lower()
        v = v.strip()
        if k == 'u8':
            w.u8(int(v, 0))
        elif k == 'u16':
            w.u16(int(v, 0))
        elif k == 'u32':
            w.u32(int(v, 0))
        elif k == 'u64':
            w.u64(int(v, 0))
        elif k == 'str':
            w.str(v)
        else:
            raise ValueError('unknown type %r' % k)
    return w.build()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        for item in sys.argv[1:]:
            if ':' in item:
                proto, spec = item.split(':', 1)
            else:
                proto, spec = item, ''
            proto = int(proto)
            args = encode(spec)
            try:
                r = s.request(proto, args, 3)
            except Exception as e:
                print('%d %s  ERROR %s' % (proto, spec, e))
                continue
            print('%d %-24s len=%-5d %s | %s' % (proto, spec, len(r),
                                                code_line(proto, r), r[:48].hex()))
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
