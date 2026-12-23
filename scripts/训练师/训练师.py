#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""训练师（trainerprof —— 不是协调训练！协调训练是 21720 balancetrainer）—— 信息 / 升级（166xx）。

界面：gui_main_profession_coordination.ccbi（「协调训练」）；文案 21321001「超级/闪光/粉宠精灵 才能使用协调训练」

反汇编结构（2026-12-23 实测）：
  16601 cs_trainerprof_info → 16602：u16 条数 + 条数×(u8, u8)（实测 6B：2 条 (1,1) 与 (2,1)）
  16604 cs_trainerprof_uplevel(u8 职业) → 16605：u8 码 + u8 + u8
        文案：2 已达当前阶段最高等级 / 3 升级前置条件不满足 / 4 材料不足 / 5 不存在的训练师职业
  16651 cs_trainerProf_battle_info → 16652：8B（实测 00 02 01 00 1e 02 00 04）

用法:
    python3 "scripts/协调训练/协调训练.py" info
    python3 "scripts/协调训练/协调训练.py" uplevel <职业编号>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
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
        if cmd == 'info':
            r = s.request(16601)
            rd = Reader(r)
            n = rd.u16()
            items = [(rd.u8(), rd.u8()) for _ in range(n)] if rd.i + 2 * n <= len(r) else []
            print('训练师信息: %d 个职业 %s' % (n, items))
        elif cmd == 'uplevel':
            if not av:
                print('要带职业编号')
                return 1
            r = s.request(16604, Writer().u8(int(av[0], 0)).build(), 8)
            print('训练师升级 %s: %s' % (av[0], code_line(16604, r)))
        elif cmd == 'battle-info':
            r = s.request(16651, b'', 8)
            print('训练师战斗信息: %d 字节' % len(r))
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
