#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""魂装（圣装/魂装）—— 物品信息、额外属性、融合、洗练、提炼、精炼（248xx）。

协议（参数类型来自 proto_map，响应结构来自 sc_ 反汇编）：
  24801 cs_soulEquip_fuse(u64, u64)        融合（响应码；probe 到 50 字节）
  24803 cs_soulEquip_fuse_commit(u64)      确认融合：u8 码 + u64
  24805 cs_soulEquip_item(u64)             装备信息：u64 uid + u16 + u16（无返回码）
  24807 cs_soulEquip_reforge(u64, u16, i8) 洗练：u8 码
  24809 cs_soulEquip_refine(u64)           精炼：u8 码 + u16 n + n×TK_ZItemAttribute(u8,u8,u32)
  24811 cs_soulEquip_extract(u64, i8)      提炼：u8 码 + PM_RewardInfo
  24813 cs_soulEquip_extra_z_attr(u64, u8) 额外属性：u8 码 + u64 uid + u16 n + n×ZItemAttribute
  24815 cs_soulEquip_refine_commit(u64)    确认精炼：u8 码

实测（2026-12-23）：
  24813 u64=0,u8=0 → 码 1（成功）+ uid=0x1234567 + 24 条属性（155 字节刚好解完）
  24809/24815/24807 → 01；24805 → 12 字节（uid/f1/f2）；24811 → 25 字节（码 1 + 空奖励）
  24801 → 50 字节（码 1 开头）

用法:
    python3 "scripts/魂装/魂装.py" item <uid>
    python3 "scripts/魂装/魂装.py" extra <uid> <slot>
    python3 "scripts/魂装/魂装.py" refine <uid>
    python3 "scripts/魂装/魂装.py" refine-commit <uid>
    python3 "scripts/魂装/魂装.py" reforge <uid> <u16> <i8>
    python3 "scripts/魂装/魂装.py" extract <uid> <i8>
    python3 "scripts/魂装/魂装.py" fuse <uid1> <uid2>
    python3 "scripts/魂装/魂装.py" fuse-commit <uid>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_soul_attrs, parse_soul_item, read_reward
from core.serbuffer import Reader, Writer
from core.session import Session, load_cred, default_cred_path


def fmt_reward(rw):
    parts = []
    for it in rw['items']:
        parts.append('道具%d×%d' % (it['id'], it['num']))
    for g in rw['gers']:
        parts.append('精灵%d Lv%d 品质%d' % (g['id'], g['level'], g['quality']))
    return '，'.join(parts) if parts else '无'


def show_attrs(attrs):
    for a in attrs:
        print('    属性 %2d: value=%d (flag=%d)' % (a['attr'], a['value'], a['flag']))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    av = sys.argv[2:]
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        if cmd == 'item':
            uid = int(av[0], 0) if av else 0
            r = s.request(24805, Writer().u64(uid).build(), 8)
            d = parse_soul_item(r)
            print('魂装道具: uid=%d f1=%d f2=%d（%d 字节）'
                  % (d['uid'], d['f1'], d['f2'], len(r)))
        elif cmd == 'extra':
            if len(av) < 2:
                print('用法: extra <uid> <slot>')
                return 1
            r = s.request(24813, Writer().u64(int(av[0], 0)).u8(int(av[1])).build(), 8)
            d = parse_soul_attrs(r, has_uid=True)
            print('额外属性: %s（%d 字节）' % (code_line(24813, r), len(r)))
            if len(r) > 1:
                print('  uid=%d，%d 条属性:' % (d.get('uid', 0), len(d['attrs'])))
                show_attrs(d['attrs'])
            if d.get('rest'):
                print('  未解字段:', d['rest'])
        elif cmd == 'refine':
            if not av:
                print('用法: refine <uid>')
                return 1
            r = s.request(24809, Writer().u64(int(av[0], 0)).build(), 8)
            d = parse_soul_attrs(r)
            print('精炼: %s（%d 字节）' % (code_line(24809, r), len(r)))
            show_attrs(d['attrs'])
        elif cmd == 'refine-commit':
            if not av:
                print('用法: refine-commit <uid>')
                return 1
            r = s.request(24815, Writer().u64(int(av[0], 0)).build(), 8)
            print('确认精炼: %s' % code_line(24815, r))
        elif cmd == 'reforge':
            if len(av) < 3:
                print('用法: reforge <uid> <u16> <i8>')
                return 1
            w = Writer().u64(int(av[0], 0)).u16(int(av[1], 0)).u8(int(av[2], 0))
            r = s.request(24807, w.build(), 8)
            print('洗练 %s: %s' % (','.join(av[:3]), code_line(24807, r)))
        elif cmd == 'extract':
            if len(av) < 2:
                print('用法: extract <uid> <i8>')
                return 1
            w = Writer().u64(int(av[0], 0)).u8(int(av[1], 0))
            r = s.request(24811, w.build(), 8)
            print('提炼 %s: %s' % (','.join(av[:2]), code_line(24811, r)))
            if len(r) > 1:
                rd = Reader(r[1:])
                rw = read_reward(rd)
                print('  奖励: %s' % fmt_reward(rw))
        elif cmd == 'fuse':
            if len(av) < 2:
                print('用法: fuse <uid1> <uid2>')
                return 1
            w = Writer().u64(int(av[0], 0)).u64(int(av[1], 0))
            r = s.request(24801, w.build(), 8)
            print('融合 %s: %s（服务端返回 %d 字节）'
                  % (','.join(av[:2]), code_line(24801, r), len(r)))
        elif cmd == 'fuse-commit':
            if not av:
                print('用法: fuse-commit <uid>')
                return 1
            r = s.request(24803, Writer().u64(int(av[0], 0)).build(), 8)
            echo = (' 回显 uid=%d' % int.from_bytes(r[1:9], 'big')) if len(r) >= 9 else ''
            print('确认融合: %s%s' % (code_line(24803, r), echo))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
