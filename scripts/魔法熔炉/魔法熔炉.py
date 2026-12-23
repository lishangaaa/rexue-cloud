#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""魔法熔炉 —— 信息 / 时间 / 进度 / 开箱 / 熔炼 / 经验（191xx）。

响应结构（来自 sc_ 反汇编 + getter 偏移，2026-12-23 真机对齐）：
  19102 cs_magicFurnace_time       = u32 开始, u32 结束, u32 展示（12B）
  19109 cs_magicFurnace_short_info = u64 当前进度, u64 最大进度, u16 箱子数（18B）
  19115 cs_magicFurnace_info       = u8 等级, u32 当前经验, u32 最大经验, u16 箱子数,
                                     u64 当前进度, u64 最大进度（27B 恰好）
  19117 cs_magicFurnace_do         = 1B 返回码（1=熔炼成功！ other=熔炼失败！；参数是结构体，
                                     客户端写 u16,u64,u32 ×3 组，脚本用 --raw 传）
  19119 cs_magicFurnace_box        = u8 返回码（1=成功拿奖励, 2=次数不足！）+ u16
  19121 cs_magicFurnace_exp(u8, u16 n, n×u64)  投经验
  19103 cs_magicFurnace_item / 19110 cs_magicFurnace_reward  服务端不回包

实测（2026-12-23）：
  19101 → 12B: start=1767225600(2026-01-01 00:00) end/show=0x7ffea06f/0x7ffff1ef（哨兵值）
  19108 → progress 7830/150000, box 0；19114 → 等级 1, 经验 0/10000, 进度 7830/150000
  19119 空参 → 02 次数不足！；19117 空参 → 02 熔炼失败！；19121(0, []) → 00

用法:
    python3 "scripts/魔法熔炉/魔法熔炉.py" info | short | time
    python3 "scripts/魔法熔炉/魔法熔炉.py" box
    python3 "scripts/魔法熔炉/魔法熔炉.py" do [hex 参数]
    python3 "scripts/魔法熔炉/魔法熔炉.py" exp <等级 u8> [uid u64 ...]
    python3 "scripts/魔法熔炉/魔法熔炉.py" item | reward
"""
import datetime
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import (parse_magic_info, parse_magic_short, parse_magic_time,
                          read_reward)
from core.serbuffer import Reader, Writer
from core.session import Session, load_cred, default_cred_path


def ts(v):
    if not v or v > 0x70000000:
        return '%s(哨兵)' % v
    return datetime.datetime.fromtimestamp(v).strftime('%Y-%m-%d %H:%M:%S')


def fmt_reward(rw):
    parts = ['道具%d×%d' % (it['id'], it['num']) for it in rw['items']]
    parts += ['精灵%d Lv%d' % (g['id'], g['level']) for g in rw['gers']]
    return '，'.join(parts) if parts else '无'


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
            d = parse_magic_info(s.request(19114))
            print('魔法熔炉: 等级 %d | 经验 %d/%d | 箱子 %d | 进度 %d/%d'
                  % (d['box_level'], d['box_cur_exp'], d['box_max_exp'],
                     d['box_count'], d['progress_cur'], d['progress_max']))
        elif cmd == 'short':
            d = parse_magic_short(s.request(19108))
            print('熔炉进度: %d/%d | 箱子 %d'
                  % (d['progress_cur'], d['progress_max'], d['box_count']))
        elif cmd == 'time':
            d = parse_magic_time(s.request(19101))
            print('熔炉时间: 开始 %s | 结束 %s | 展示 %s'
                  % (ts(d['start_time']), ts(d['end_time']), ts(d['show_time'])))
        elif cmd == 'box':
            r = s.request(19119, b'', 8)
            if r and r[0] == 1 and len(r) > 2:
                rd = Reader(r[1:])
                rd.u16()
                print('开箱: 成功 — 奖励 %s' % fmt_reward(read_reward(rd)))
            else:
                print('开箱: %s' % code_line(19119, r))
        elif cmd == 'do':
            if av:
                args = bytes.fromhex(av[0])
            else:
                args = b''
            r = s.request(19117, args, 8)
            print('熔炼: %s' % code_line(19117, r))
        elif cmd == 'exp':
            if not av:
                print('用法: exp <u8> [uid u64 ...]')
                return 1
            w = Writer().u8(int(av[0], 0))
            uids = [int(x, 0) for x in av[1:]]
            w.u16(len(uids))
            for u in uids:
                w.u64(u)
            r = s.request(19121, w.build(), 8)
            print('投经验 %d 个道具: %s' % (len(uids), code_line(19121, r)))
        elif cmd == 'item':
            r = s.request(19103, b'', 3)
            print('熔炉道具: %s' % ('服务端无响应（该功能当前不可用）' if not r else '收到 %d 字节数据' % len(r)))
        elif cmd == 'reward':
            r = s.request(19110, b'', 3)
            print('熔炉奖励: %s' % ('服务端无响应（该功能当前不可用）' if not r else '收到 %d 字节数据' % len(r)))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
