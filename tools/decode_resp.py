#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 sc_xxx 的 Read* 序列自动解码某个协议的响应。

用法:
    python3 tools/decode_resp.py 11420                 # 按 proto 号（从 probe 结果里取 hex）
    python3 tools/decode_resp.py 11420 --hex 000500...
    python3 tools/decode_resp.py sc_mail_unread_num --probe probe_results/probe_xxx.json
    python3 tools/decode_resp.py --reads sc_mail_unread_num      # 只看读取序列
"""
import argparse, glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
SO = os.environ.get('LIBGAME_SO', '/var/minis/mounts/minisapk/work/libgame.so')

READ_MAP = {'ReadUINT8': 'u8', 'ReadUINT16': 'u16', 'ReadUINT32': 'u32',
            'ReadUINT64': 'u64', 'ReadString': 's', 'ReadUINT128': 'u128'}


def find_sc(kw):
    out = subprocess.check_output(['readelf', '-sW', '-D', SO], text=True, errors='replace')
    hits = []
    for line in out.splitlines():
        m = re.match(r'\s*\d+:\s+([0-9a-f]+)\s+(\d+)\s+FUNC\s+\w+\s+\w+\s+\w+\s+(.+)$', line)
        if not m:
            continue
        nm = m.group(3).strip()
        if kw in nm:
            hits.append((int(m.group(1), 16), int(m.group(2)), nm))
    return hits


def reads_of(addr, size):
    """从 objdump 里按顺序抽出 SerBuffer::ReadXXX 调用（到第一次 ret 前）。"""
    out = subprocess.run(['objdump', '-d', '--start-address=%d' % addr,
                          '--stop-address=%d' % (addr + size), SO],
                         text=True, capture_output=True).stdout
    seq = []
    for line in out.splitlines():
        m = re.search(r'<(_ZN9SerBuffer\d+Read\w+)', line)
        if m:
            nm = m.group(1)
            for k in READ_MAP:
                if k in nm:
                    seq.append(k)
                    break
        if re.search(r'\bret\b', line):
            break
    return seq


def decode(seq, b):
    """按 seq 解码；字符串 u16 长度前缀。返回 ([(type, value)], used)。"""
    out = []
    i = 0
    for raw in seq:
        t = READ_MAP.get(raw, raw)
        try:
            if t == 'u8':
                v = b[i]; i += 1
            elif t == 'u16':
                v = int.from_bytes(b[i:i + 2], 'big'); i += 2
            elif t == 'u32':
                v = int.from_bytes(b[i:i + 4], 'big'); i += 4
            elif t == 'u64':
                v = int.from_bytes(b[i:i + 8], 'big'); i += 8
            elif t == 'u128':
                v = int.from_bytes(b[i:i + 16], 'big'); i += 16
            elif t == 's':
                n = int.from_bytes(b[i:i + 2], 'big'); i += 2
                v = b[i:i + n].decode('utf-8', 'replace'); i += n
            else:
                break
        except Exception:
            out.append((t, '<未读够>'))
            return out, i
        out.append((t, v))
    return out, i


def get_hex(proto, probe_file=''):
    if probe_file:
        files = [probe_file]
    else:
        files = sorted(glob.glob(os.path.join(HERE, 'probe_results', 'probe_*.json')), reverse=True)
    for f in files:
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        for r in d.get('results', []):
            if str(r.get('proto')) == str(proto) and r.get('result') == 'ok':
                return r.get('hex', ''), f, r
    return '', '', None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('proto')
    ap.add_argument('--hex', default='')
    ap.add_argument('--probe', default='')
    ap.add_argument('--reads', action='store_true')
    a = ap.parse_args()
    # 找 sc_ 符号：proto 数字 → 从 proto_map 找 cs_ 名 → sc_
    kw = a.proto
    if kw.isdigit():
        pm = json.load(open(os.path.join(HERE, 'proto', 'proto_map.json'), encoding='utf-8'))
        names = [e['name'][3:] for e in pm if e.get('proto') == int(kw)]
        kw = ('sc_' + names[0]) if names else kw
    hits = find_sc(kw)
    if not hits:
        print('找不到符号:', kw)
        return
    addr, size, name = hits[0]
    seq = reads_of(addr, size)
    print('%s  0x%x  %s' % (name, addr, '+'.join(READ_MAP.get(x, x) for x in seq)))
    if a.reads:
        return
    hx = a.hex
    if not hx:
        hx, f, rec = get_hex(a.proto, a.probe)
        if not hx:
            print('没找到该 proto 的 ok 响应；可加 --hex')
            return
        print('取自', os.path.basename(f), 'len', rec.get('len'))
    b = bytes.fromhex(hx)
    vals, used = decode(seq, b)
    for idx, (t, v) in enumerate(vals):
        print('  [%d] %-4s = %s' % (idx, t, v))
    print('  用了 %d/%d 字节，剩余 %s' % (used, len(b), b[used:used + 32].hex()))


if __name__ == '__main__':
    main()
