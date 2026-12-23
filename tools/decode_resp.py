#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 sc_xxx 的 Read* 序列解码某个协议的响应（薄封装，核心逻辑在 core/autodec.py）。

用法:
    python3 tools/decode_resp.py 11420                 # 从 probe_results 里取该 proto 的 ok 响应
    python3 tools/decode_resp.py 11420 --hex 000500...
    python3 tools/decode_resp.py --reads 21801         # 只看读取类型序列
"""
import argparse, glob, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from core import autodec
from core.parsers import result_text


def get_hex(proto, probe_file=''):
    files = [probe_file] if probe_file else sorted(
        glob.glob(os.path.join(HERE, 'probe_results', 'probe_*.json')), reverse=True)
    for f in files:
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        for r in d.get('results', []):
            if str(r.get('proto')) == str(proto) and r.get('result') == 'ok' and r.get('hex'):
                return r['hex'], f, r
    return '', '', None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('proto')
    ap.add_argument('--hex', default='')
    ap.add_argument('--probe', default='')
    ap.add_argument('--reads', action='store_true')
    a = ap.parse_args()
    seq = autodec.reads(a.proto)
    print('proto %s 读取序列: %s' % (a.proto, '+'.join(seq) or '(空/找不到函数)'))
    if a.reads:
        return
    hx = a.hex
    rec = None
    if not hx:
        hx, f, rec = get_hex(a.proto, a.probe)
        if not hx:
            print('没找到该 proto 的 ok 响应；可加 --hex')
            return
        print('取自 %s  len=%s' % (os.path.basename(f), rec.get('len')))
    body = bytes.fromhex(hx)
    fields, used, rest = autodec.decode_proto(a.proto, body)
    for i, (t, v) in enumerate(fields):
        print('  [%d] %-4s = %s' % (i, t, v))
    if body:
        print('  首字节文案: %s' % result_text(int(a.proto), body[0]))
    print('  用了 %d/%d 字节，剩余 %s' % (used, len(body), rest[:64]))


if __name__ == '__main__':
    main()
