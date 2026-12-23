#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在 libgame.so 的 .text 里找「谁调用了这个函数」+ 调用点前几条指令（看参数从哪来）。

用法:
    python3 tools/find_callers.py cs_fishing_rod_open
    python3 tools/find_callers.py cs_templeReplica_use_ball --ctx 8
"""
import argparse
import bisect
import os
import re
import struct
import subprocess

SO = os.environ.get('LIBGAME_SO', '/var/minis/mounts/minisapk/work/libgame.so')


def load():
    raw = open(SO, 'rb').read()
    out = subprocess.check_output(['readelf', '-SW', SO], text=True)
    secs = {}
    for line in out.splitlines():
        m = re.match(r'\s*\[\s*\d+\]\s+(\S+)\s+\S+\s+([0-9a-f]+)\s+([0-9a-f]+)\s+([0-9a-f]+)', line)
        if m:
            secs[m.group(1)] = (int(m.group(2), 16), int(m.group(3), 16), int(m.group(4), 16))
    syms = subprocess.check_output(['readelf', '-sW', '-D', SO], text=True)
    rows = re.findall(r'^\s*\d+:\s+([0-9a-f]+)\s+(\d+)\s+FUNC\s+\w+\s+\w+\s+\w+\s+(\S+)$', syms, re.M)
    dem = subprocess.run(['c++filt'], input='\n'.join(r[2] for r in rows), text=True,
                         capture_output=True).stdout.splitlines()
    funcs = {}
    for i, (a, s, n) in enumerate(rows):
        name = dem[i].strip() if i < len(dem) and dem[i].strip() else n
        funcs[int(a, 16)] = (int(s), name)
    return raw, secs['.text'], funcs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('kw')
    ap.add_argument('--ctx', type=int, default=6)
    a = ap.parse_args()
    raw, (tv, to, ts), funcs = load()
    text = raw[to:to + ts]
    targets = {ad: n for ad, (s, n) in funcs.items() if a.kw in n}
    if not targets:
        print('没找到函数', a.kw)
        return
    ranges = sorted((ad, ad + s, n) for ad, (s, n) in funcs.items())
    starts = [x[0] for x in ranges]

    def owner_of(addr):
        i = bisect.bisect_right(starts, addr) - 1
        if i >= 0 and ranges[i][0] <= addr < ranges[i][1]:
            return ranges[i][2]
        return '?'

    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)

    hits = []
    for i in range(0, len(text) - 3, 4):
        w = struct.unpack_from('<I', text, i)[0]
        if (w >> 26) == 0b100101:
            imm = w & 0x03ffffff
            if imm & 0x02000000:
                imm -= 0x04000000
            tgt = tv + i + imm * 4
            if tgt in targets:
                hits.append((tv + i, targets[tgt]))
    print('找到 %d 个调用点' % len(hits))
    for addr, tname in hits[:40]:
        owner = owner_of(addr)
        print('\n== %s  <-  %s  @0x%x' % (tname, owner, addr))
        start = max(tv, addr - 4 * a.ctx)
        off = to + (start - tv)
        code = raw[off:off + (addr - start) + 4]
        for ins in md.disasm(code, start):
            print('   %x: %s %s' % (ins.address, ins.mnemonic, ins.op_str))


if __name__ == '__main__':
    main()
