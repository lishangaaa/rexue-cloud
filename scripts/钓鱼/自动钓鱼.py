#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""自动钓鱼 —— 开自动钓鱼 → 等咬钩窗口 → 收竿 → 重复（21801~21805）。

状态（实测 2026-12-23）：
  state 0 = 未开竿，1 = 手动钓鱼中，2 = 自动钓鱼中
  21803 rod_open(2) 成功 → 返回 状态 + 开竿/咬钩/超时时间，服务端还会推 21802（同样结构）
  ts_bite = 开竿 + 1200s（20 分钟），ts_timeout = ts_bite + 10s（咬钩后 10 秒窗口）
  21805 rod_close(服务器时间 u32)：窗口内收竿；不在咬钩窗口时服务端不回包（实测超时）
  21805 返回码: 1 成功, 2 鱼篓已满

用法:
    python3 "scripts/钓鱼/自动钓鱼.py" status        # 看当前状态（中文）
    python3 "scripts/钓鱼/自动钓鱼.py" run [秒数]    # 自动循环（默认 1800 秒）
    python3 "scripts/钓鱼/自动钓鱼.py" open          # 只开自动钓鱼
"""
import datetime
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.fmt import code_line
from core.parsers import parse_fishing_info
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path, ConnectionClosed

STATE_TEXT = {0: '未开竿', 1: '手动钓鱼中', 2: '自动钓鱼中'}


def ts(v):
    if not v:
        return '无'
    return datetime.datetime.fromtimestamp(v).strftime('%m-%d %H:%M:%S')


def show_info(d):
    print('钓鱼状态：%s | 剩余 %d 次 | 咬钩 %s | 超时 %s'
          % (STATE_TEXT.get(d['state'], '状态%d' % d['state']), d['left_count'],
             ts(d['ts_bite']), ts(d['ts_timeout'])))


def get_info(s):
    return parse_fishing_info(s.request(21801, b'', 5))


def open_auto(s):
    r = s.request(21803, Writer().u8(2).build(), 5)
    print('开自动钓鱼：%s' % code_line(21803, r))
    return r


def try_close(s):
    r = s.request(21805, Writer().u32(int(time.time())).build(), 5)
    print('收竿：%s' % code_line(21805, r))
    return r


def cmd_status(s):
    show_info(get_info(s))


def cmd_open(s):
    d = get_info(s)
    if d['state'] != 0:
        print('已经在钓鱼中：', end='')
        show_info(d)
        return
    open_auto(s)
    show_info(get_info(s))


def cmd_run(s, max_sec=1800.0):
    t0 = time.time()
    d = get_info(s)
    show_info(d)
    if d['state'] == 0:
        if d['left_count'] <= 0:
            print('次数用完了，明天再来')
            return
        open_auto(s)
        d = get_info(s)
        show_info(d)

    closed = False
    last_poll = 0.0
    while time.time() - t0 < max_sec:
        now = int(time.time())
        # 推送：21802 = 钓鱼状态刷新（自动钓鱼时服务端会推）
        try:
            p = s.poll(0.5)
        except ConnectionClosed as e:
            print('  连接被服务端断开（%s），重连…' % e)
            try:
                s.relogin()
            except Exception as e2:
                print('  重连失败：%s' % e2)
                time.sleep(2)
            continue
        if p is not None:
            proto, body = p
            if proto == 21802:
                d = parse_fishing_info(body)
                print('  [推送 21802] ', end='')
                show_info(d)
        # 每 3 秒主动刷一次状态
        if time.time() - last_poll > 3.0:
            last_poll = time.time()
            try:
                d = get_info(s)
            except ConnectionClosed:
                print('  连接被服务端断开，重连…')
                try:
                    s.relogin()
                except Exception as e2:
                    print('  重连失败：%s' % e2)
                continue
            except Exception as e:
                print('查状态失败：%s' % e)
                time.sleep(1)
                continue
            if d['state'] == 0:
                print('钓鱼结束（剩余 %d 次）' % d['left_count'])
                if d['left_count'] > 0:
                    open_auto(s)
                    d = get_info(s)
                    closed = False
                    show_info(d)
                else:
                    break
            # 咬钩窗口内收竿
            if (not closed and d['state'] != 0 and d['ts_bite']
                    and now >= d['ts_bite'] - 1 and now <= d['ts_timeout'] + 1):
                print('到了咬钩时间（%s），收竿！' % ts(d['ts_bite']))
                try_close(s)
                closed = True
                time.sleep(0.5)
                d = get_info(s)
                show_info(d)
    print('自动钓鱼结束（跑了 %.0f 秒）' % (time.time() - t0))


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 1
    cmd = args[0]
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        if cmd == 'status':
            cmd_status(s)
        elif cmd == 'open':
            cmd_open(s)
        elif cmd == 'run':
            max_sec = float(args[1]) if len(args) > 1 else 1800.0
            cmd_run(s, max_sec)
        else:
            print(__doc__)
            return 1
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
