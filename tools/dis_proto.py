#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""反汇编 libgame.so 的 sc_xxx(SerBuffer*) 响应函数，抽出 SerBuffer Read* 调用序列。

用法:
    python3 tools/dis_proto.py <关键字>          # 列出匹配符号
    python3 tools/dis_proto.py -f <关键字>       # 打印函数的 Read/调用 序列（前 5 个）
    python3 tools/dis_proto.py --addr 0x1e38450  # 原样反汇编一段
"""
import argparse, os, re, subprocess

SO = os.environ.get('LIBGAME_SO', '/var/minis/mounts/minisapk/work/libgame.so')
_cache = {}


def symbols():
    if 's' in _cache:
        return _cache['s']
    out = subprocess.check_output(['readelf', '-sW', '-D', SO], text=True, errors='replace')
    raw = []
    for line in out.splitlines():
        m = re.match(r'\s*\d+:\s+([0-9a-f]+)\s+(\d+)\s+FUNC\s+\w+\s+\w+\s+\w+\s+(.+)$', line)
        if m:
            raw.append((int(m.group(1), 16), int(m.group(2)), m.group(3).strip()))
    p = subprocess.run(['c++filt'], input='\n'.join(x[2] for x in raw), text=True,
                       capture_output=True)
    dem = p.stdout.splitlines()
    res = [(a, s, (dem[i].strip() if i < len(dem) and dem[i].strip() else n))
           for i, (a, s, n) in enumerate(raw)]
    _cache['s'] = res
    return res


def disasm(addr, size):
    return subprocess.run(['objdump', '-d', '--start-address=%d' % addr,
                           '--stop-address=%d' % (addr + size), SO],
                          text=True, capture_output=True).stdout


def events(addr, size):
    """返回 [(off, kind, text)]：kind ∈ call / cmp / mov / other"""
    out = []
    for line in disasm(addr, size).splitlines():
        m = re.match(r'\s*([0-9a-f]+):\s+([0-9a-f ]+)\t(.*)$', line)
        if not m:
            continue
        off = int(m.group(1), 16) - addr
        ins = m.group(3).strip()
        cm = re.search(r'\bbl\s+[0-9a-f]+ <([^+>]+)(?:\+0x[0-9a-f]+)?>$', ins)
        if cm:
            out.append((off, 'call', cm.group(1)))
            continue
        if ins.startswith('cmp') or ins.startswith('cmn'):
            out.append((off, 'cmp', ins))
        elif re.match(r'mov\s+w\d+, #', ins):
            out.append((off, 'mov', ins))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('kw', nargs='?', default='')
    ap.add_argument('-f', '--full', action='store_true')
    ap.add_argument('--addr', default='')
    ap.add_argument('--size', type=int, default=2000)
    ap.add_argument('--n', type=int, default=5)
    a = ap.parse_args()
    if a.addr:
        print(disasm(int(a.addr, 16), a.size))
        return
    hits = [x for x in symbols() if a.kw in x[2]]
    print('匹配 %d 个:' % len(hits))
    for addr, size, name in hits[:100]:
        print('  0x%08x %6d  %s' % (addr, size, name))
    if a.full:
        for addr, size, name in hits[:a.n]:
            print('\n' + '=' * 72)
            print('0x%08x %d %s' % (addr, size, name))
            for off, kind, ins in events(addr, size):
                if kind == 'call':
                    low = ins.lower()
                    if ('serbuffer' in low and ('read' in low or 'write' in low)) \
                            or 'showmessage' in low or 'serbuffer' in low:
                        print('  +0x%03x  CALL %s' % (off, ins))
                elif kind == 'mov':
                    print('  +0x%03x       %s' % (off, ins))


if __name__ == '__main__':
    main()
