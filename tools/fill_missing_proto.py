#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 proto_map.json 里没解析出 proto 号的函数补上（别名/重载/thunk/立即数重扫）。"""
import json, re, sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

SO = sys.argv[1] if len(sys.argv) > 1 else '/var/minis/workspace/rexue/libgame.so'
MAP = 'proto/proto_map.json'

data = open(SO, 'rb').read()
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
maps = json.load(open(MAP, encoding='utf-8'))

by_addr = {}
by_cname = {}
for x in maps:
    a = int(x['addr'], 16)
    by_addr[a] = x
    by_cname.setdefault((x['module'], x['name']), []).append(x)

def dis(a, n=400):
    return list(md.disasm(data[a:a + n], a))

fixed = 0
still = []
for x in maps:
    if x['proto']:
        continue
    a = int(x['addr'], 16)
    p = None; how = None
    # 1) 同类同名重载里有 proto 的
    for y in by_cname.get((x['module'], x['name']), []):
        if y is not x and y.get('proto'):
            p = y['proto']; how = 'overload'; break
    # 2) tail-call / bl 到另一个 cs_ 函数
    if p is None:
        for ins in dis(a):
            if ins.mnemonic in ('b', 'bl'):
                mm = re.search(r'#0x([0-9a-f]+)', ins.op_str)
                if mm:
                    t = int(mm.group(1), 16)
                    y = by_addr.get(t)
                    if y is not None and y is not x and y.get('proto'):
                        p = y['proto']; how = 'alias:' + y['name']; break
    # 3) 直接扫 WriteUINT16 前的 w1 立即数
    if p is None:
        ins = dis(a)
        for i, ii in enumerate(ins):
            if ii.mnemonic == 'bl' and '0x1128b08' in ii.op_str:
                for j in range(i - 1, max(-1, i - 7), -1):
                    mm = re.search(r'\bw1, #(0x[0-9a-fA-F]+|\d+)', ins[j].op_str)
                    if mm and ins[j].mnemonic in ('mov', 'movz'):
                        p = int(mm.group(1), 0); how = 'imm'; break
                break
    if p:
        x['proto'] = p; x['resp'] = p + 1; x['proto_how'] = how
        fixed += 1
    else:
        x['proto_how'] = None
        still.append(x)

json.dump(maps, open(MAP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('fixed', fixed, 'still unknown', len(still))
for x in still:
    print('  ?', x['module'] + '::' + x['name'])
