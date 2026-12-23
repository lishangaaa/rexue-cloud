"""按 libgame.so 里 sc_xxx(SerBuffer*) 的读取顺序，自动把响应解成字段列表。

限制：只线性扫到第一个 ret；函数里提前 return 的分支（如 sc_item_decompose）会让序列偏少，
循环结构（u16 数量 + N 条）只解第一层 —— 这些场景要手写解析器（如 parsers.parse_bag）。

用途：给「协议单发」这类通用脚本用 —— 不逐个手写解码器也能把响应说成人话。
依赖本机有 libgame.so（路径可用环境变量 LIBGAME_SO 覆盖）。
找不到 so / 找不到符号时返回空序列，调用方退回 hex。
"""
import os
import re
import subprocess

DEFAULT_SO = '/var/minis/mounts/minisapk/work/libgame.so'
READ_TYPES = {
    'ReadUINT8': 'u8', 'ReadUINT16': 'u16', 'ReadUINT32': 'u32',
    'ReadUINT64': 'u64', 'ReadUINT128': 'u128', 'ReadString': 's',
}

_sym_cache = {}
_read_cache = {}


def so_path():
    return os.environ.get('LIBGAME_SO', DEFAULT_SO)


def _syms():
    """{addr: name} + [(addr, size, name)]，来自动态符号表（demangle 后）。"""
    p = so_path()
    if p in _sym_cache:
        return _sym_cache[p]
    if not os.path.exists(p):
        _sym_cache[p] = ({}, [])
        return _sym_cache[p]
    out = subprocess.check_output(['readelf', '-sW', '-D', p], text=True, errors='replace')
    raw = []
    for line in out.splitlines():
        m = re.match(r'\s*\d+:\s+([0-9a-f]+)\s+(\d+)\s+FUNC\s+\w+\s+\w+\s+\w+\s+(.+)$', line)
        if m:
            raw.append((int(m.group(1), 16), int(m.group(2)), m.group(3).strip()))
    dem = subprocess.run(['c++filt'], input='\n'.join(x[2] for x in raw),
                         text=True, capture_output=True).stdout.splitlines()
    by_addr = {}
    funcs = []
    for i, (a, s, n) in enumerate(raw):
        name = dem[i].strip() if i < len(dem) and dem[i].strip() else n
        by_addr.setdefault(a, name)
        funcs.append((a, s, name))
    _sym_cache[p] = (by_addr, funcs)
    return _sym_cache[p]


_bytes_cache = {}


def _elf_bytes():
    p = so_path()
    if p not in _bytes_cache:
        with open(p, 'rb') as f:
            _bytes_cache[p] = f.read()
    return _bytes_cache[p]


_sec_cache = {}


def _sections():
    p = so_path()
    if p in _sec_cache:
        return _sec_cache[p]
    out = subprocess.check_output(['readelf', '-SW', p], text=True, errors='replace')
    secs = []
    for line in out.splitlines():
        m = re.match(r'\s*\[\s*\d+\]\s+(\S+)\s+\S+\s+([0-9a-f]+)\s+([0-9a-f]+)\s+([0-9a-f]+)', line)
        if m:
            secs.append((m.group(1), int(m.group(2), 16), int(m.group(3), 16), int(m.group(4), 16)))
    _sec_cache[p] = secs
    return secs


def _vaddr_to_off(addr):
    for _n, vaddr, off, size in _sections():
        if vaddr <= addr < vaddr + size:
            return off + (addr - vaddr)
    return None


_pm_cache = None


def _proto_map():
    global _pm_cache
    if _pm_cache is None:
        import json
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        _pm_cache = json.load(open(os.path.join(here, 'proto', 'proto_map.json'), encoding='utf-8'))
    return _pm_cache


_sc_index_cache = {}
_class_index_cache = {}

def _sc_index():
    """sc_ 函数名 → [func] 的索引（只建一次；以前每次 find_sc 都全量扫符号表，1000+ 次很慢）。"""
    p = so_path()
    if p not in _sc_index_cache:
        _by_addr, funcs = _syms()
        idx = {}
        for f in funcs:
            nm = f[2]
            if '::sc_' in nm:
                base = nm.split('::')[-1].split('(')[0]
                idx.setdefault(base, []).append(f)
        _sc_index_cache[p] = idx
    return _sc_index_cache[p]

def _class_pool(cls):
    """某个类前缀下的所有 sc_ 函数 {名字: func}（模糊匹配兜底用，按类缓存）。"""
    p = so_path()
    key = (p, cls)
    if key not in _class_index_cache:
        _by_addr, funcs = _syms()
        pool = {}
        for f in funcs:
            nm = f[2]
            if '::sc_' in nm and (not cls or nm.split('::')[0].endswith(cls)):
                pool.setdefault(nm.split('::')[-1].split('(')[0], f)
        _class_index_cache[key] = pool
    return _class_index_cache[key]

def find_sc(proto, module=''):
    """按 proto 号找 sc_ 函数：优先 module 匹配，否则取第一个同名；找不到时按类名做模糊匹配
    （客户端有拼写不一致，例如 cs_galatica_info ↔ sc_galatiac_info）。"""
    pm = _proto_map()
    cands = [e for e in pm if e.get('proto') == int(proto)]
    if not cands:
        return None
    idx = _sc_index()
    for e in cands:
        sc = 'sc_' + e['name'][3:]
        cls = module or (e.get('module') or '').split('(')[0]
        hits = idx.get(sc)
        if not hits:
            import difflib
            names = _class_pool(cls)
            got = difflib.get_close_matches(sc, list(names), n=1, cutoff=0.8)
            if not got:
                continue
            return names[got[0]]
        if module:
            for f in hits:
                if f[2].split('::')[0].endswith(module):
                    return f
        return hits[0]
    return None


def reads(proto, module=''):
    """返回该协议的响应读取类型序列，如 ['u8', 'u16', 's']；找不到返回 []。"""
    key = (int(proto), module)
    if key in _read_cache:
        return _read_cache[key]
    hit = find_sc(proto, module)
    if not hit:
        _read_cache[key] = []
        return []
    addr, size, _name = hit
    off = _vaddr_to_off(addr)
    if off is None:
        _read_cache[key] = []
        return []
    try:
        from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
    except ImportError:
        _read_cache[key] = []
        return []
    code = _elf_bytes()[off:off + size]
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    by_addr, _ = _syms()
    seq = []
    for ins in md.disasm(code, addr):
        if ins.mnemonic == 'ret':
            break
        if ins.mnemonic in ('bl', 'b'):
            m = re.search(r'#?(0x[0-9a-f]+)', ins.op_str)
            if not m:
                continue
            nm = by_addr.get(int(m.group(1), 16), '')
            hit = None
            for k, t in READ_TYPES.items():
                if 'SerBuffer' in nm and k in nm:
                    hit = t
                    break
            if hit:
                seq.append(hit)
                if ins.mnemonic == 'b':   # 尾调用（b ReadXxx）读完就返回
                    break
    _read_cache[key] = seq
    return seq


def is_data_proto(proto, module=''):
    """该协议的响应是不是「数据型」（没有首字节返回码）。

    判据：sc_xxx(SerBuffer*) 的第一个 Read* 不是 u8（例如 15501 先读 u16、19810 先读 u16）。
    这类协议的 is_ok/result_text 不适用，返回码那套输出要换成数据协议提示。
    """
    seq = reads(proto, module)
    return bool(seq) and seq[0] != 'u8'


SIZES = {'u8': 1, 'u16': 2, 'u32': 4, 'u64': 8, 'u128': 16}


def decode(body, seq):
    """按 seq 解出 [(type, value)] 和已用字节数；不够读就停下（不越界读）。"""
    n = len(body)
    i = 0
    out = []
    for t in seq:
        if t in SIZES:
            sz = SIZES[t]
            if i + sz > n:
                break
            v = int.from_bytes(body[i:i + sz], 'big')
            i += sz
        elif t == 's':
            if i + 2 > n:
                break
            ln = int.from_bytes(body[i:i + 2], 'big')
            i += 2
            if i + ln > n:
                break
            v = body[i:i + ln].decode('utf-8', 'replace')
            i += ln
        else:
            break
        out.append((t, v))
    return out, i


def decode_proto(proto, body, module=''):
    """一步到位：返回 (fields, used, rest_hex)。"""
    seq = reads(proto, module)
    fields, used = decode(body, seq)
    return fields, used, body[used:].hex()


def describe(proto, body, module='', max_fields=24):
    """把响应变成可直接打印的多行文本：首字节文案 + 自动解出的字段 + 剩余 hex。"""
    from .parsers import result_text
    lines = []
    if not body:
        return '（空响应）'
    if is_data_proto(proto, module):
        lines.append('数据协议（无返回码，%d 字节）' % len(body))
    else:
        txt = result_text(proto, body[0])
        if txt.startswith('返回码 '):
            lines.append('首字节 %02x（没查到该码文案，可能不是返回码）' % body[0])
        else:
            lines.append('返回码 %02x → %s' % (body[0], txt))
    fields, used, rest = decode_proto(proto, body, module)
    if not fields:
        hx = body[:300].hex()
        lines.append('  原始 hex: %s%s' % (hx, '...' if len(body) > 300 else ''))
        return '\n'.join(lines)
    for i, (t, v) in enumerate(fields[:max_fields]):
        lines.append('  第%d个字段 (%s): %s' % (i + 1, t, v))
    if len(fields) > max_fields:
        lines.append('  …共 %d 个字段' % len(fields))
    if rest:
        lines.append('  还有 %d 字节未识别字段' % (len(rest) // 2))
    return '\n'.join(lines)
