#!/usr/bin/env python3
"""静态导出 libgame.so 里每个 cs_* 函数的协议号(proto id)与参数写入序列。
用法: python3 dump_proto.py libgame.so [out.json]
"""
import sys, json, re, subprocess, bisect
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

SO = sys.argv[1] if len(sys.argv) > 1 else 'libgame.so'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'proto_map.json'

data = open(SO, 'rb').read()
TEXT_VADDR = 0x108fa20   # readelf -S 确认 vaddr == offset
TEXT_OFF = 0x108fa20

nm = subprocess.run(['nm', '-D', '--defined-only', SO], capture_output=True, text=True).stdout
syms = []
for line in nm.splitlines():
    parts = line.split()
    if len(parts) == 3:
        try: addr = int(parts[0], 16)
        except ValueError: continue
        syms.append((addr, parts[2]))
syms.sort()
addrs = [a for a, _ in syms]

# 只对需要的符号批量 demangle（一次 c++filt）
need = [n for _, n in syms if ('cs_' in n or 'SerBuffer' in n)]
p = subprocess.run(['c++filt'], input='\n'.join(need), capture_output=True, text=True)
dem = dict(zip(need, p.stdout.splitlines()))

KEY = {}
cs_syms = []
for a, n in syms:
    d = dem.get(n)
    if d is None: continue
    if d.startswith('SerBuffer::'):
        KEY[a] = d.split('(')[0].split('::')[-1]
    if '::cs_' in d:
        cs_syms.append((a, d))

print('cs_ symbols:', len(cs_syms), 'key buf funcs:', len(KEY), file=sys.stderr)

md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
md.detail = True

def disasm_range(addr, size):
    off = TEXT_OFF + (addr - TEXT_VADDR)
    code = data[off:off + size]
    return list(md.disasm(code, addr))

def next_sym_addr(addr):
    i = bisect.bisect_right(addrs, addr)
    if i < len(addrs) and addrs[i] - addr < 0x2000:
        return addrs[i]
    return addr + 1024

results = []
for addr, name in cs_syms:
    end = min(next_sym_addr(addr), addr + 1600)
    insns = disasm_range(addr, end - addr)
    proto = None
    writes = []
    for idx, ins in enumerate(insns):
        if ins.mnemonic == 'bl' and ins.operands and ins.operands[0].type == 2:
            tgt = ins.operands[0].imm
            if tgt in KEY:
                writes.append(KEY[tgt])
                if KEY[tgt] == 'WriteUINT16' and proto is None:
                    for j in range(idx - 1, max(-1, idx - 5), -1):
                        pp = insns[j]
                        if pp.mnemonic in ('mov', 'movz') and pp.op_str.startswith('w1, #'):
                            m = re.search(r'#(0x[0-9a-fA-F]+|\d+)', pp.op_str)
                            if m: proto = int(m.group(1), 0)
                            break
    results.append({'func': name, 'addr': hex(addr), 'proto': proto, 'writes': writes})

ok = [r for r in results if r['proto']]
print('with proto:', len(ok), '/', len(results), file=sys.stderr)
json.dump(results, open(OUT, 'w'), ensure_ascii=False, indent=1)
for f in ['TK_RoleData::cs_role_info', 'TK_RoleData::cs_role_token',
          'TK_LayerFirstLogin::cs_account_login', 'SocketHeartBit::cs_account_heart']:
    hit = [r for r in results if f in r['func']]
    print(f, '->', hit[0]['proto'] if hit else None, hit[0]['writes'] if hit else '')
