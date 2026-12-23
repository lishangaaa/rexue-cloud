#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""协议单发 —— 发任意一条协议，输出「返回码文案 + 按读取顺序自动解的字段」。

用法:
    python3 "scripts/系统/协议单发.py" 21801                     # 按 proto 号
    python3 "scripts/系统/协议单发.py" mail_unread               # 按名字（模糊）
    python3 "scripts/系统/协议单发.py" 13336 --u16 1             # 带参数（--u8/--u16/--u32/--u64/--str）
    python3 "scripts/系统/协议单发.py" 10101 --raw               # 只打 hex

说明：字段是按 libgame.so 里 sc_xxx(SerBuffer*) 的 Read* 顺序自动解的，**语义（字段名）不一定知道**，
所以按读取顺序编号输出；带循环/数量的结构只解到第一个元素，剩余字节打印 hex。
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core import protocols, autodec
from core.parsers import result_text
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path

ARG_TYPES = ('--u8', '--u16', '--u32', '--u64', '--str')


def parse_args(argv):
    """返回 (值列表, 参数类型列表, raw 标记, 其余)"""
    vals, types, raw = [], [], False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--raw':
            raw = True
        elif a in ARG_TYPES:
            t = a[2:]
            v = argv[i + 1] if i + 1 < len(argv) else ''
            vals.append(v if t == 'str' else int(v, 0))
            types.append(t)
            i += 1
        else:
            vals.append(int(a, 0) if a.isdigit() or a.startswith('0x') else a)
            types.append('auto')
        i += 1
    return vals, types, raw


def build(vals, types):
    w = Writer()
    for v, t in zip(vals, types):
        if t == 'u8':
            w.u8(int(v))
        elif t == 'u16':
            w.u16(int(v))
        elif t == 'u32':
            w.u32(int(v))
        elif t == 'u64':
            w.u64(int(v))
        elif t == 'str':
            w.str(str(v))
        else:  # auto: 数字给 u32，字符串给 str
            if isinstance(v, int):
                w.u32(v)
            else:
                w.str(v)
    return w.build()


def resolve(target):
    """proto 号或协议名（模糊）→ (proto, 完整名)。名字里没模块时用 find()。"""
    if target.isdigit():
        p = int(target)
        names = [n for n, (proto, _r, _s) in protocols.PROTOCOLS.items() if proto == p]
        return p, (names[0] if names else '')
    if target in protocols.PROTOCOLS:
        return protocols.PROTOCOLS[target][0], target
    hits = protocols.find(target)
    if not hits:
        return None, None
    return protocols.PROTOCOLS[hits[0]][0], hits[0]


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    proto, name = resolve(sys.argv[1])
    if not proto:
        print('找不到协议 %r（用 协议调用.py list 关键字 查）' % sys.argv[1])
        return 1
    vals, types, raw = parse_args(sys.argv[2:])
    args = build(vals, types)
    module = name.split('::')[0] if '::' in name else ''

    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        body = s.request(proto, args, 10)
    finally:
        s.close()

    print('%s  proto=%d  参数=%s' % (name or '-', proto, args.hex() or '(无)'))
    if not body:
        print('响应 0 字节（空响应）')
    else:
        txt = result_text(proto, body[0])
        if txt.startswith('返回码 '):
            print('响应 %d 字节  首字节 %02x（没查到该码文案，可能不是返回码）' % (len(body), body[0]))
        else:
            print('响应 %d 字节  返回码 %02x → %s' % (len(body), body[0], txt))
    if raw:
        print('hex: %s' % body.hex())
        return 0
    fields, used, rest = autodec.decode_proto(proto, body, module)
    if not fields:
        print('（无法自动解码，原始 hex）: %s' % body.hex())
        return 0
    for i, (t, v) in enumerate(fields):
        print('  [%2d] %-4s %s' % (i, t, v))
    if rest:
        print('  剩余 %d 字节: %s%s' % (len(rest) // 2, rest[:120], '...' if len(rest) > 120 else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
