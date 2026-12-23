#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""解析层单元测试（不连服务器）：result_text / is_ok / parse_bag / autodec.decode。

跑法: python3 tests/test_parsers.py
"""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core.parsers import result_text, is_ok, parse_bag, parse_family_list
from core import autodec


def main():
    ok = True

    def check(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print('FAIL', msg)
        else:
            print('ok  ', msg)

    # ---- is_ok / result_text ----
    check(is_ok(16904, 1) is True, '16904 码 1 成功')
    check(is_ok(11949, 2) is False, '11949 码 2 失败')
    check(is_ok(14801, 0) is True, '14801 码 0 成功（手工表）')
    check(is_ok(21211, 2) is True, '21211 码 2 成功（手工表）')
    check(is_ok(23907, 0) is True and is_ok(23907, 1) is False, '23907 码 0 成功（自动推断）')
    check(result_text(11949, 2) == '已签过到', '11949 码 2 文案')
    check(result_text(16904, 1) == '成功', '16904 码 1 文案')
    t = result_text(21803, 1)
    check('抛竿失败' in t and '%d' not in t and '1' in t, '21803 码 1 文案带码值: ' + repr(t))

    # ---- parse_bag ----
    def bag_bytes():
        w = bytearray()
        w += struct.pack('>H', 1) + struct.pack('>H', 1) + struct.pack('>H', 2)  # total/table/count
        for i, (iid, cnt) in enumerate([(5501, 1), (20002, 2667)]):
            w += struct.pack('>Q', 0x1122334400000000 + i)
            w += struct.pack('>H', iid) + struct.pack('>H', 0) + struct.pack('>B', 0)
            w += struct.pack('>I', cnt) + struct.pack('>I', 0) + struct.pack('>I', 0)
            w += struct.pack('>BBB', 0, 0, 0) + struct.pack('>H', 0)
            w += struct.pack('>H', 1) + struct.pack('>BBI', 0, 17, 20000)  # 1 个属性
            w += struct.pack('>H', 0)                                     # 命格 0
            w += struct.pack('>H', 0) + struct.pack('>H', 0) + struct.pack('>Q', 0)
        return bytes(w)

    d = parse_bag(bag_bytes())
    check(len(d['items']) == 2, 'parse_bag 解出 2 条')
    check(d['items'][0]['id'] == 5501 and d['items'][1]['count'] == 2667, 'parse_bag id/count')
    check(d['items'][0]['attrs'] == [(0, 17, 20000)], 'parse_bag 属性')

    # ---- autodec.decode ----
    body = struct.pack('>H', 5) + b'\x01' + struct.pack('>I', 7)
    fields, used = autodec.decode(body, ['u16', 'u8', 'u32'])
    check(fields == [('u16', 5), ('u8', 1), ('u32', 7)] and used == 7, 'autodec.decode 顺序解')
    fields2, used2 = autodec.decode(b'\x01', ['u32'])
    check(fields2 == [] and used2 == 0, 'autodec.decode 读不够时停下')

    # ---- parse_family_list ----
    def fam_bytes():
        w = bytearray(b'\x00\x00' + struct.pack('>H', 1))
        w += struct.pack('>I', 100074)
        for txt in ('记得开心1点', '幻想与现实'):
            b = txt.encode(); w += struct.pack('>H', len(b)) + b
        w += struct.pack('>H', 84) + struct.pack('>H', 8) + struct.pack('>I', 1)
        b = '公告'.encode(); w += struct.pack('>H', len(b)) + b
        w += struct.pack('>B', 1) + struct.pack('>I', 0) + struct.pack('>I', 0)
        b = '会长'.encode(); w += struct.pack('>H', len(b)) + b
        w += struct.pack('>16s', b'\x00' * 16) + struct.pack('>I', 0) + struct.pack('>I', 0) + struct.pack('>H', 0)
        return bytes(w)
    fl = parse_family_list(fam_bytes())
    check(len(fl) == 1 and fl[0]['id'] == 100074 and fl[0]['name'] == '记得开心1点'
          and fl[0]['rank'] == 1, 'parse_family_list 1 条')

    print('\nOK 全部通过' if ok else '\n有失败')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
