#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 libgame.so 自动提取「返回码 → 客户端提示文案」映射（capstone 版，秒级）。

各 sc_xxx(SerBuffer*) 的 switch 分支形如
    cmp w1, #N ; b.eq LBL
LBL: adrp x1, page ; add x1, x1, #off ; bl TK_Message::showMessage(const char*)

用法:
    python3 tools/code_text.py sc_doublematch_sign
    python3 tools/code_text.py --all
"""
import argparse, json, os, re, subprocess

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN

SO = os.environ.get('LIBGAME_SO', '/var/minis/mounts/minisapk/work/libgame.so')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_buf = None
_secs = None
_syms = None


def image():
    global _buf, _secs
    if _buf is not None:
        return _buf, _secs
    global _raw
    _raw = open(SO, 'rb').read()
    _secs = []
    out = subprocess.check_output(['readelf', '-SW', SO], text=True, errors='replace')
    for line in out.splitlines():
        m = re.match(r'\s*\[\s*\d+\]\s+(\S+)\s+\S+\s+([0-9a-f]+)\s+([0-9a-f]+)\s+([0-9a-f]+)', line)
        if m:
            _secs.append((m.group(1), int(m.group(2), 16), int(m.group(3), 16), int(m.group(4), 16)))
    _buf = True
    return _buf, _secs


def sec_of(addr):
    image()
    for name, vaddr, off, size in _secs:
        if vaddr <= addr < vaddr + size:
            return name, vaddr, off, size
    return None, 0, 0, 0


def vaddr_to_off(addr):
    name, vaddr, off, size = sec_of(addr)
    return None if name is None else off + (addr - vaddr)


def read_cstr(addr, maxlen=240):
    off = vaddr_to_off(addr)
    if off is None:
        return None
    b = _raw[off:off + maxlen]
    e = b.find(b'\x00')
    if e <= 0:
        return None
    try:
        s = b[:e].decode('utf-8')
    except Exception:
        return None
    if any(ord(c) < 9 for c in s):
        return None
    return s


def all_syms():
    global _syms
    if _syms is not None:
        return _syms
    out = subprocess.check_output(['readelf', '-sW', '-D', SO], text=True, errors='replace')
    raw = []
    for line in out.splitlines():
        m = re.match(r'\s*\d+:\s+([0-9a-f]+)\s+(\d+)\s+FUNC\s+\w+\s+\w+\s+\w+\s+(.+)$', line)
        if m:
            raw.append((int(m.group(1), 16), int(m.group(2)), m.group(3).strip()))
    p = subprocess.run(['c++filt'], input='\n'.join(x[2] for x in raw), text=True,
                       capture_output=True)
    dem = p.stdout.splitlines()
    _syms = [(a, s, dem[i].strip() if i < len(dem) and dem[i].strip() else n)
             for i, (a, s, n) in enumerate(raw)]
    return _syms


_addr2name = None


def _name_of(addr):
    global _addr2name
    if _addr2name is None:
        _addr2name = {}
        for a, s, n in all_syms():
            _addr2name.setdefault(a, n)
    return _addr2name.get(addr, '')


_md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
_md.detail = False


def extract(addr, size):
    image()
    off = vaddr_to_off(addr)
    if off is None:
        return {}
    code = _raw[off:off + size]
    ins = [(i.address, i.mnemonic, i.op_str) for i in _md.disasm(code, addr)]
    if not ins:
        return {}
    idx_of = {a: i for i, (a, m, o) in enumerate(ins)}
    regs = {}
    msg_at = {}
    for a, m, o in ins:
        if m == 'adrp':
            mm = re.match(r'(x\d+), #?(0x[0-9a-f]+)', o)
            if mm:
                regs[mm.group(1)] = int(mm.group(2), 16)
            continue
        if m == 'mov':
            mm = re.match(r'(x\d+), (x\d+)$', o)
            if mm and mm.group(2) in regs:
                regs[mm.group(1)] = regs[mm.group(2)]
            continue
        if m == 'add':
            mm = re.match(r'(x\d+), (x\d+), #?(0x[0-9a-f]+|\d+)', o)
            if mm and mm.group(2) in regs:
                regs[mm.group(1)] = regs[mm.group(2)] + int(mm.group(3), 0)
            continue
        if m == 'bl':
            tgt_n = re.search(r'#?(0x[0-9a-f]+)', o)
            tgt = _name_of(int(tgt_n.group(1), 16)) if tgt_n else ''
            if 'showMessage' in tgt:
                v = regs.get('x1')
                s = read_cstr(v) if v else None
                if s:
                    msg_at[a] = s
            elif 'createWithFormat' in tgt:
                # 格式化文案：TK_Message::showMessage(CCString::createWithFormat("...%d", code))
                v = regs.get('x0')
                s = read_cstr(v) if v else None
                if s:
                    msg_at[a] = s
    out = {}
    nonzero_fail = False
    # cbnz wX, #target：非 0 码 → 错误提示（说明 0 码是成功路径）
    for i, (a, m, o) in enumerate(ins):
        if m == 'cbnz':
            mb = re.search(r'#?(0x[0-9a-f]+)', o)
            if not mb:
                continue
            k = idx_of.get(int(mb.group(1), 16))
            if k is None:
                continue
            for q in range(k, min(k + 20, len(ins))):
                if ins[q][0] in msg_at:
                    out.setdefault('other', msg_at[ins[q][0]])
                    nonzero_fail = True
                    break
                if ins[q][1] in ('ret', 'b'):
                    break
    # cbz wX, #target 等价于 cmp wX,#0; b.eq target
    for i, (a, m, o) in enumerate(ins):
        if m == 'cbz':
            mb = re.search(r'#?(0x[0-9a-f]+)', o)
            if not mb:
                continue
            tgt = int(mb.group(1), 16)
            k = idx_of.get(tgt)
            if k is None:
                continue
            for q in range(k, min(k + 20, len(ins))):
                if ins[q][0] in msg_at:
                    out.setdefault(0, msg_at[ins[q][0]])
                    break
                if ins[q][1] in ('ret', 'b'):
                    break
    for i, (a, m, o) in enumerate(ins):
        if m != 'cmp':
            continue
        mc = re.match(r'w\d+, #?(0x[0-9a-f]+|\d+)$', o)
        if not mc:
            continue
        code_v = int(mc.group(1), 0)
        if code_v > 0x400:
            continue
        for j in range(i + 1, min(i + 3, len(ins))):
            m2, o2 = ins[j][1], ins[j][2]
            if not m2.startswith('b.') or m2 == 'bl':
                continue
            mb = re.match(r'#?(0x[0-9a-f]+)', o2)
            if not mb:
                continue
            tgt = int(mb.group(1), 16)
            k = idx_of.get(tgt)
            if k is None:
                continue
            for q in range(k, min(k + 24, len(ins))):
                if ins[q][0] in msg_at:
                    out.setdefault(code_v, msg_at[ins[q][0]])
                    break
                mq = ins[q][1]
                if mq == 'ret' or (mq == 'b'):
                    break
            # 相等跳走 = 该码走正常分支；落空分支（fallthrough）里的文案就是「其它码」的失败提示
            if m2 == 'b.eq':
                k2 = j + 1
                for q in range(k2, min(k2 + 16, len(ins))):
                    if ins[q][0] in msg_at:
                        out.setdefault('other', msg_at[ins[q][0]])
                        break
                    mq = ins[q][1]
                    if mq == 'ret' or mq == 'b':
                        break
            break
    # ---- 另一类：错误文案查语言表（sprintf('%d', base+code) → TK_TextMgr::getText）----
    # mov wN, #lo ; movk wN, #hi, lsl #16 → 文本 id 基址（2000xxxx 段）；code 1.. 对应 base+code
    conc = {}
    text_base = None
    for i, (a, m, o) in enumerate(ins):
        if m not in ('mov', 'movk'):
            continue
        mm = re.match(r'(w\d+), #?(0x[0-9a-f]+|\d+)(?:, lsl #(\d+))?', o)
        if not mm:
            continue
        reg, v = mm.group(1), int(mm.group(2), 0)
        if m == 'mov' and 0 < v < 0x10000:
            conc[reg] = v
        elif m == 'movk':
            shift = int(mm.group(3)) if mm.group(3) else 16
            if reg in conc and v == 0x131 and shift == 16:
                cand = (v << 16) | conc[reg]
                if 0x1310000 <= cand <= 0x1313fff:
                    text_base = cand
                    break
    if text_base:
        L = lang()
        found = False
        for c in range(1, 40):
            t = L.get(str(text_base + c))
            if t and not any(ord(ch) < 9 for ch in t):
                out.setdefault(c, t)
                found = True
        if found:
            nonzero_fail = True

    out['_nonzero_fail'] = nonzero_fail
    return out


_lang = None


def lang():
    global _lang
    if _lang is not None:
        return _lang
    _lang = {}
    path = os.path.join(HERE, 'proto', 'lang', 'language_zh.ini')
    if os.path.exists(path):
        for line in open(path, encoding='utf-8', errors='replace'):
            line = line.strip()
            if '=' in line:
                k, v = line.split('=', 1)
                _lang[k.strip()] = v.strip()
    return _lang


def resolve_lang(res):
    L = lang()
    for k, v in res.items():
        cc = v.get('code', {})
        for c, t in list(cc.items()):
            if t.isdigit() and t in L:
                cc[c] = L[t]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('kw', nargs='?', default='')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--json', default=os.path.join(HERE, 'proto', 'code_text.json'))
    a = ap.parse_args()
    syms = all_syms()
    if a.all:
        pm = json.load(open(os.path.join(HERE, 'proto', 'proto_map.json'), encoding='utf-8'))
        byname = {}
        norm = {}
        bymod = {}
        for e in pm:
            if e.get('proto'):
                byname.setdefault(e['name'], e['proto'])
                norm.setdefault(e['name'].replace('_', '').lower(), e['proto'])
                bymod.setdefault((e.get('module') or '') + '::' + e['name'], e['proto'])
        res = {}
        for addr, size, name in syms:
            m = re.search(r'::(sc_\w+)\(', name)
            if not m:
                continue
            fn = m.group(1)
            csn = 'cs_' + fn[3:]
            cls = name.split('::')[0].rsplit('(', 1)[0]
            key = csn.replace('_', '').lower()
            proto = bymod.get(cls + '::' + csn) or byname.get(csn) or norm.get(key)
            if not proto:
                import difflib
                hit = difflib.get_close_matches(key, list(norm.keys()), n=1, cutoff=0.9)
                if hit:
                    proto = norm[hit[0]]
            if not proto:
                continue
            c = extract(addr, size)
            if c:
                nz = c.pop('_nonzero_fail', False)
                if not c:
                    continue
                res[str(proto)] = {'name': fn, 'proto': proto, 'nz': bool(nz),
                                   'code': {str(k): v for k, v in c.items()}}
        resolve_lang(res)
        # 推断成功码：默认 1；只有当「码 1 有文案且不是成功文案、码 0 没文案」时才判 0
        # （例：sc_DimensionSpace_fight 码1='没有挑战次数'，码0 走正常读数据分支）
        def looks_success(t):
            return isinstance(t, str) and ('成功' in t or '获得' in t or '完成' in t)

        for v in res.values():
            c = v.get('code', {})
            nz = v.pop('nz', False)
            t1 = c.get('1')
            other = c.get('other')
            if looks_success(c.get('0')):
                ok = 0
            elif looks_success(other):
                ok = 1
            elif nz and '0' not in c:
                ok = 0
            elif t1 and not looks_success(t1) and '0' not in c:
                ok = 0
            else:
                ok = 1
            v['ok'] = ok
        json.dump(res, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
        print('提取 %d 个函数的文案 -> %s' % (len(res), a.json))
        return
    hits = [x for x in syms if a.kw in x[2]]
    print('匹配 %d' % len(hits))
    for addr, size, name in hits[:5]:
        print('0x%08x %s' % (addr, name))
        for k, v in sorted((x, y) for x, y in extract(addr, size).items() if not str(x).startswith('_')):
            print('   %d -> %s' % (k, v))


if __name__ == '__main__':
    main()
