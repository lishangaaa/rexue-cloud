#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""神庙副本 —— 信息 / 查看槽位 / 用珠子 / 锁定 / 刷新 / 选 tag / 合成 / 领取（9902~9920）。

结构（来自 libgame.so 反汇编，2026-12-23 实测解析对齐）：
  9902 cs_templeReplica_info → core.parsers.parse_temple_info
    2 组 × (u16 条数 + 每条 u16 id, PM_RewardInfo, u8 isLockRaw(0=锁), u16 num)
    + u8 have_up + u16 n + n×u16 标签表 + u16 m + m×{u8 up_id, u8 type, u8 selected, RewardInfo, u32 end}
    + u8, u8, u32
  9908 cs_templeReplica_refresh(u8 group 1|2) → 码 0 时: u8 group + u16 条数 + 每条
    (u16 id, RewardInfo, u8 isLockRaw, u16 num)
  9912 cs_templeReplica_get(u8 group, u8 index) → 码（1 字节；实测都是 1 = 无内容可看/领）
  9904 cs_templeReplica_use_ball(u16 tagId, u8 index)   tagId 取自 9902 的标签表
        (21511~21514 → 第一组槽位, 21515~21518 → 第二组)
  9906 cs_templeReplica_set_lock(u8 index, u8 group, u8 flag)
       客户端写法：index+1, group+1, flag^1；响应 = (index, lockRaw(0=锁), group)
  9910 cs_templeReplica_combine(u16, u16)   服务端不回包
  9914 cs_templeReplica_pay()              支付珠子（服务端回 7 字节）
  9919 cs_templereplica_choose_up_tag(u8 a, u8 b)  实测 (0,2) → 码 0（成功）

实测（2026-12-23）：
  9901 → 2 组各 4 槽（首槽 id=120 num=375），标签表 [21511..21517]（缺 21514/21518）
  9908 group=1 / group=2 → 码 0 + 4 条槽位（148 字节，恰好解完）
  9906 (0,0,1) → 010101；9919 (0,2) → 000002；9904 (21511,0) → 02 拒绝
  9912 任意组合 → 01；9910 不回包；9914 → 00000000000000

用法:
    python3 "scripts/神庙/神庙副本.py" info
    python3 "scripts/神庙/神庙副本.py" refresh 1
    python3 "scripts/神庙/神庙副本.py" get 1 1
    python3 "scripts/神庙/神庙副本.py" use-ball 21511 1
    python3 "scripts/神庙/神庙副本.py" lock 1 1 0
    python3 "scripts/神庙/神庙副本.py" tag 0 2
    python3 "scripts/神庙/神庙副本.py" combine 1 1
    python3 "scripts/神庙/神庙副本.py" pay
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import (parse_temple_info, parse_temple_slots, read_reward, result_text)
from core.serbuffer import Reader, Writer
from core.session import Session, load_cred, default_cred_path


def fmt_reward(rw):
    parts = []
    for it in rw['items']:
        parts.append('道具%d×%d(阶%d)' % (it['id'], it['num'], it['rank']))
    for g in rw['gers']:
        parts.append('精灵%d Lv%d 品质%d' % (g['id'], g['level'], g['quality']))
    return '，'.join(parts) if parts else '无'


def show_slots(slots):
    for i, sl in enumerate(slots):
        state = '锁定' if sl['locked'] else '开放'
        print('    槽%d: id=%d 数量=%d %s 奖励=%s'
              % (i + 1, sl['id'], sl['num'], state, fmt_reward(sl['reward'])))


def show_info(s):
    b = s.request(9901)
    d = parse_temple_info(b)
    print('神庙副本信息: %d 字节' % len(b))
    for gi, g in enumerate(d['groups']):
        print('  第 %d 组（%d 槽）:' % (gi + 1, len(g)))
        show_slots(g)
    print('  have_up=%d 标签表(%d): %s' % (d['have_up'], len(d['tags']), d['tags']))
    for i, u in enumerate(d['up_items']):
        print('  UP%d: up_id=%d type=%d 选中=%d 截止=%d 奖励=%s'
              % (i, u['up_id'], u['type'], u['selected'], u['end'], fmt_reward(u['reward'])))
    print('  尾部: %d %d %d' % (d['t1'], d['t2'], d['t3']))
    if d.get('rest'):
        print('  未解字段:', d['rest'])
    return d


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    av = sys.argv[2:]
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        if cmd == 'info':
            show_info(s)
        elif cmd == 'refresh':
            g = int(av[0]) if av else 1
            r = s.request(9908, Writer().u8(g).build(), 8)
            d = parse_temple_slots(r)
            if d['code'] == 0:
                print('刷新第 %d 组: 成功，%d 槽' % (d['group'], len(d['slots'])))
                show_slots(d['slots'])
            else:
                print('刷新第 %d 组: 返回码 %02x → %s' % (g, d['code'], result_text(9908, d['code'])))
            if d.get('rest'):
                print('  未解字段:', d['rest'])
        elif cmd == 'get':
            if len(av) < 2:
                print('用法: get <group 1|2> <index 1..4>')
                return 1
            r = s.request(9912, Writer().u8(int(av[0])).u8(int(av[1])).build(), 8)
            print('查看/领取 第%s组 第%s槽: %s' % (av[0], av[1], code_line(9912, r)))
            if r and r[0] == 0 and len(r) >= 3:
                rd = Reader(r[1:])
                grp, idx = rd.u8(), rd.u8()
                print('  服务器回显: 第 %d 组 第 %d 槽' % (grp, idx))
                if len(r) >= 12:
                    iid = rd.u16()
                    rw = read_reward(rd)
                    lock = rd.u8()
                    num = rd.u16()
                    print('    槽位：道具 %d | %s | 数量 %d | 奖励 %s'
                          % (iid, '锁定' if lock == 0 else '开放', num, fmt_reward(rw)))
        elif cmd == 'use-ball':
            if len(av) < 2:
                print('用法: use-ball <tagId 如 21511> <index>')
                return 1
            r = s.request(9904, Writer().u16(int(av[0])).u8(int(av[1])).build(), 8)
            print('用珠子 tag=%s idx=%s: %s' % (av[0], av[1], code_line(9904, r)))
        elif cmd == 'lock':
            if len(av) < 3:
                print('用法: lock <index 1..4> <group 1|2> <flag 0|1>')
                return 1
            i, g, f = int(av[0]), int(av[1]), int(av[2])
            r = s.request(9906, Writer().u8(i).u8(g).u8(f).build(), 8)
            if len(r) >= 3:
                print('锁定 (%d,%d,%d) → 回显 index=%d lockRaw=%d(0=锁) group=%d'
                      % (i, g, f, r[0], r[1], r[2]))
            else:
                print('锁定 (%d,%d,%d) → 服务端返回 %d 字节（内容未识别）' % (i, g, f, len(r)))
        elif cmd == 'tag':
            if len(av) < 2:
                print('用法: tag <a> <group 1|2>')
                return 1
            r = s.request(9919, Writer().u8(int(av[0])).u8(int(av[1])).build(), 8)
            if r and r[0] == 0 and len(r) >= 3:
                print('选 tag (%s,%s): 成功，回显 [%d, %d, %d]' % (av[0], av[1], r[0], r[1], r[2]))
            else:
                print('选 tag (%s,%s): %s' % (av[0], av[1], code_line(9919, r)))
        elif cmd == 'combine':
            if len(av) < 2:
                print('用法: combine <u16> <u16>')
                return 1
            r = s.request(9910, Writer().u16(int(av[0])).u16(int(av[1])).build(), 3)
            print('合成 %s,%s: %s' % (av[0], av[1], '服务端没有返回数据（该操作可能不开放）' if not r else '收到 %d 字节' % len(r)))
        elif cmd == 'pay':
            r = s.request(9914, b'', 8)
            print('支付: %s' % ('已提交，服务端返回 %d 字节确认' % len(r) if r else '服务端没有返回数据'))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
