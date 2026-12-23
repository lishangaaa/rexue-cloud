#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""双打（doublematch）—— 报名 / 取消 / 买次数 / 我的信息 / 排行 / 战绩 / 回放（212xx）。

响应（反汇编核对，2026-12-23）：
  21215 times_buy：码 1=购买成功（随后 u16 今日次数 + u32 下次购买花费 NextBuyCost[0x94]），
                   2=钻石不足 / 3=请稍候尝试 / 其它=已达到购买上限
  21217 roleinfo ：43 字节：u8 码, u8, u16, u32×2, u32 可战斗次数, u32 下次购买花费, u32 赛季时间,
                   u32×4, u8, u16, u32（parse_doublematch_roleinfo，43B 刚好解完）
  21223 record_list(int, i8, int)：3867 字节（战绩列表，data 协议）
  21219 rankinfo(i8, int, int) → 1 字节；21225 replay(u64)

实测（2026-12-23）：21215 → 01 0014 0000003c（今日 20 次，下次花费 60）；
21217 → 43B；21211 在每日一键里已用（码 2 = 重复报名 / 成功）.

用法:
    python3 "scripts/双打/双打.py" sign | cancel | roleinfo | times-buy
    python3 "scripts/双打/双打.py" rank <i8> <int> <int>
    python3 "scripts/双打/双打.py" records <int> <i8> <int>
    python3 "scripts/双打/双打.py" replay <u64>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_doublematch_roleinfo
from core.serbuffer import Reader, Writer
from core.session import Session, load_cred, default_cred_path


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    av = sys.argv[2:]
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        if cmd == 'sign':
            r = s.request(21211, b'', 8)
            print('双打报名: %s' % code_line(21211, r))
        elif cmd == 'cancel':
            r = s.request(21213, b'', 8)
            print('取消报名: %s' % code_line(21213, r))
        elif cmd == 'times-buy':
            r = s.request(21215, b'', 8)
            if r and r[0] == 1 and len(r) >= 7:
                rd = Reader(r[1:])
                cnt, cost = rd.u16(), rd.u32()
                print('买次数: 购买成功 — 今日次数 %d，下次花费 %d' % (cnt, cost))
            else:
                print('买次数: %s' % code_line(21215, r))
        elif cmd == 'roleinfo':
            r = s.request(21217, b'', 8)
            d = parse_doublematch_roleinfo(r)
            print('双打信息（%d 字节）: 码 %d — 可战斗次数 %d | 下次购买花费 %d | maxTime=%d'
                  % (len(r), d['code'], d['can_battle_time'], d['next_buy_cost'], d['max_time']))
            print('  f1=%d f2=%d seasonTime=%d f3=%d f4=%d f5=%d f6=%d f7=%d f8=%d%s'
                  % (d['f1'], d['f2'], d['season_time'], d['f3'], d['f4'], d['f5'],
                     d['f6'], d['f7'], d['f8'],
                     (' | 未解 ' + d['rest']) if d.get('rest') else ''))
        elif cmd == 'rank':
            if len(av) < 3:
                print('用法: rank <i8 type> <int page> <int size>')
                return 1
            w = Writer().u8(int(av[0], 0)).u32(int(av[1], 0)).u32(int(av[2], 0))
            r = s.request(21219, w.build(), 8)
            print('排行 %s: %s（%d 字节）' % (','.join(av[:3]), code_line(21219, r), len(r)))
        elif cmd == 'records':
            if len(av) < 3:
                print('用法: records <int 类型> <i8 页> <int 参>')
                return 1
            w = Writer().u32(int(av[0], 0)).u8(int(av[1], 0)).u32(int(av[2], 0))
            r = s.request(21223, w.build(), 8)
            print('战绩 %s: %s' % (','.join(av[:3]),
                                   code_line(21223, r) if r else '服务端没有返回数据'))
        elif cmd == 'replay':
            if not av:
                print('用法: replay <u64>')
                return 1
            r = s.request(21225, Writer().u64(int(av[0], 0)).build(), 8)
            print('回放 %s: %s（%d 字节）' % (av[0], code_line(21225, r), len(r)))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
