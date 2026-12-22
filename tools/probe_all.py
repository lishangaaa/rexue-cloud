#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全量协议测试 —— 把协议表里的协议逐个发一遍，记录响应情况。

用法:
    python3 tools/probe_all.py --safe            # 默认：跳过看起来是写操作的协议
    python3 tools/probe_all.py --all             # 全部 1339 个（含写操作，用测试号）
    python3 tools/probe_all.py --all --only mail # 只试名字含 mail 的
    python3 tools/probe_all.py --all --timeout 1.5

输出: probe_results/probe_<时间>.json  （逐条: 协议名/proto/结果/响应长度/前 32 字节hex）
会自己重连：某条超时后会话流会脱同步，脚本下一条前自动 relogin。
"""
import argparse, json, os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path
from core import protocols as P

WRITE_WORDS = ['delete', 'sell', 'quit', 'leave', 'kick', 'dismiss', 'dissolve', 'unbind',
               'discard', 'drop', 'buy', 'pay', 'recharge', 'exchange', 'activate', 'use',
               'eat', 'draw', 'open', 'upgrade', 'up_', 'reinforce', 'compose', 'unlock',
               'choose', 'select', 'set_', 'reset', 'clear', 'cancel', 'give', 'send',
               'create', 'sign', 'claim', 'buy', 'gift', 'trade', 'invite', 'join', 'accept']


def is_write(name):
    n = name.lower()
    return any(w in n for w in WRITE_WORDS)


def default_args(spec):
    types = spec.split(',') if spec else []
    return ['' if t == 's' else 0 for t in types]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--safe', action='store_true')
    ap.add_argument('--only', default='')
    ap.add_argument('--timeout', type=float, default=2.0)
    a = ap.parse_args()

    names = sorted(P.PROTOCOLS)
    if a.only:
        names = [n for n in names if a.only.lower() in n.lower()]
    if not a.all:
        names = [n for n in names if not is_write(n)]

    cred = load_cred(default_cred_path())
    s = Session(cred, log=lambda *x: None)
    s.login()
    results = []
    t0 = time.time()
    for i, name in enumerate(names):
        proto, resp, spec = P.PROTOCOLS[name]
        args = default_args(spec)
        rec = {'name': name, 'proto': proto, 'spec': spec}
        try:
            b = P.call(s, name, *args, timeout=a.timeout)
            rec['result'] = 'ok'
            rec['len'] = len(b)
            rec['head'] = b[:32].hex()
        except Exception as e:
            rec['result'] = 'timeout' if 'timed out' in str(e).lower() or '超时' in str(e) else 'error'
            rec['err'] = str(e)[:120]
            if rec['result'] != 'timeout':
                # 超时不用重连（缓冲里保留了半包）；其它错误才 relogin
                try:
                    s.relogin()
                except Exception:
                    pass
        results.append(rec)
        if (i + 1) % 50 == 0:
            print('... %d/%d (%.0fs)' % (i + 1, len(names), time.time() - t0), flush=True)
    s.close()

    os.makedirs(os.path.join(ROOT, 'probe_results'), exist_ok=True)
    fn = os.path.join(ROOT, 'probe_results', 'probe_%s.json' % time.strftime('%Y%m%d-%H%M%S'))
    json.dump({'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'total': len(names),
               'results': results}, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ok = sum(1 for r in results if r['result'] == 'ok')
    to = sum(1 for r in results if r['result'] == 'timeout')
    er = sum(1 for r in results if r['result'] == 'error')
    print('done: %d 个 | ok %d | timeout %d | error %d | 用时 %.0fs' % (len(results), ok, to, er, time.time() - t0))
    print('结果文件:', fn)


if __name__ == '__main__':
    main()
