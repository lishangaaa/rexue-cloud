#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""钓鱼信息 —— 21801 钓鱼信息 / 21809 鱼篓（只读，中文逐字段说明）。

字段名来自 PM_FishManager 的 getter 偏移（sc_fishing_info 反汇编核对，2026-12-23）：
  poolId 渔场 / fishLevel 钓鱼等级 / fishExp 经验 / leftCount 剩余次数 / state 状态(0 未开竿, 1 钓鱼中)
  tsStart 开竿时间 / tsBite 上钩时间 / tsTimeout 超时时间 / creelUse 鱼篓已用 / creelLevel 鱼篓等级
  rodLevel 鱼竿等级 / leftBuyCount 剩余可买次数 / buyConsume 购买消耗 / alreadyBuyCount 已买次数
  rodSkinId 鱼竿皮肤 / 已解锁鱼竿等级列表

用法: python3 "scripts/钓鱼/钓鱼信息.py"
"""
import datetime
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.parsers import parse_fishing_creel, parse_fishing_info
from core.session import Session, load_cred, default_cred_path

POOL_NAMES = {1: '南海渔场', 2: '月湖渔场', 3: '河谷渔场'}


def ts(v):
    if not v:
        return '无'
    try:
        return datetime.datetime.fromtimestamp(v).strftime('%m-%d %H:%M:%S')
    except (ValueError, OSError, OverflowError):
        return str(v)


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        b = s.request(21801, b'', 8)
        d = parse_fishing_info(b)
        pool = POOL_NAMES.get(d['pool_id'], '渔场%d' % d['pool_id'])
        state = {0: '未开竿', 1: '钓鱼中'}.get(d['state'], '未知(%d)' % d['state'])
        print('钓鱼信息:')
        print('  %s（%d）| 钓鱼等级 %d | 经验 %d | 剩余次数 %d | 状态：%s'
              % (pool, d['pool_id'], d['fish_level'], d['fish_exp'], d['left_count'], state))
        print('  开竿时间 %s | 上钩时间 %s | 超时时间 %s'
              % (ts(d['ts_start']), ts(d['ts_bite']), ts(d['ts_timeout'])))
        print('  鱼篓：已用 %d / 等级 %d | 鱼竿：等级 %d 皮肤 %d'
              % (d['creel_use'], d['creel_level'], d['rod_level'], d['rod_skin']))
        print('  购买次数：今天已买 %d 次，还可买 %d 次，每次 %d 钻'
              % (d['already_buy_count'], d['left_buy_count'], d['buy_consume']))
        print('  已解锁鱼竿等级 %s' % (d['rod_levels'] or '无'))
        if d.get('rest'):
            print('  （还有 %d 字节未识别）' % (len(d['rest']) // 2))

        b2 = s.request(21809, b'', 8)
        c = parse_fishing_creel(b2)
        print('鱼篓:')
        print('  鱼 %d 条 | 钓鱼经验加成 %d' % (len(c['items']), c['exp_add']))
        for i, it in enumerate(c['items']):
            print('  第 %d 条：类别 %d / 数值 %d / 数量 %d' % (i + 1, it['a'], it['b'], it['c']))
        if c.get('rest'):
            print('  （还有 %d 字节未识别）' % (len(c['rest']) // 2))
    finally:
        s.close()


if __name__ == '__main__':
    main()
