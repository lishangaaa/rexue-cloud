#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 proto/proto_map.json 生成：
   core/protocols.py      全量协议表 + 参数编码/调用助手
   scripts/协议调用.py    统一 CLI 入口（list / call / search）
   docs/协议功能一览.md    按模块分组的功能表
"""
import json, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'proto', 'proto_map.json')

MAP = {
    'WriteUINT8': 'u8', 'WriteUINT16': 'u16', 'WriteUINT32': 'u32',
    'WriteUINT64': 'u64', 'WriteUINT128': 'u128', 'Write': 's',
}


def spec_of(writes):
    w = list(writes)
    try:
        i = w.index('WriteUINT16')
        tail = w[i + 1:]
    except ValueError:
        tail = w
    if tail and tail[-1] == 'WriteEnd':
        tail = tail[:-1]
    return [MAP.get(x, '?') for x in tail if x != 'WriteEnd']


def main():
    data = json.load(open(SRC, encoding='utf-8'))
    rows = []
    for x in data:
        if not x.get('proto'):
            continue
        rows.append((x['module'], x['name'], x['proto'], x['resp'], spec_of(x['writes']), x.get('args', '')))
    rows.sort(key=lambda r: (r[0], r[2]))

    # ---------- core/protocols.py ----------
    with open(os.path.join(ROOT, 'core', 'protocols.py'), 'w', encoding='utf-8') as f:
        f.write('"""全量协议表（自动生成，勿手改 —— 改 tools/gen_protocol_api.py 后重跑）。"""\n')
        f.write('from .serbuffer import Writer\n\n')
        f.write('# name -> (proto, resp, spec)\nPROTOCOLS = {\n')
        for mod, name, proto, resp, spec, args in rows:
            f.write('    %r: (%d, %d, %r),\n' % (mod + '::' + name, proto, resp, ','.join(spec)))
        f.write('}\n\n')
        f.write('''def _w(w, t, v):
    if t == 'u8': w.u8(int(v))
    elif t == 'u16': w.u16(int(v))
    elif t == 'u32': w.u32(int(v))
    elif t == 'u64': w.u64(int(v))
    elif t == 'u128': w.raw(int(v).to_bytes(16, 'big'))
    elif t == 's': w.bytes(v)
    else: raise ValueError('未知参数类型 ' + t)


def build(name, *args):
    """按协议名的参数 spec 把 args 编码成包里到参数部分。"""
    proto, resp, spec = PROTOCOLS[name]
    types = spec.split(',') if spec else []
    if len(args) != len(types):
        raise ValueError('%s 需要 %d 个参数 (%r)，给了 %d 个' % (name, len(types), types, len(args)))
    w = Writer()
    for t, v in zip(types, args):
        _w(w, t, v)
    return w.build()


def call(session, name, *args, timeout=10.0):
    proto = PROTOCOLS[name][0]
    return session.request(proto, build(name, *args), timeout)


def find(keyword):
    """按关键字搜协议名（不区分大小写）。"""
    k = keyword.lower()
    return [n for n in PROTOCOLS if k in n.lower()]


def module_of(name):
    return name.split('::')[0]


def by_module():
    out = {}
    for n in PROTOCOLS:
        out.setdefault(module_of(n), []).append(n)
    return out
''')

    # ---------- docs/协议功能一览.md ----------
    os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
    with open(os.path.join(ROOT, 'docs', '协议功能一览.md'), 'w', encoding='utf-8') as f:
        f.write('# 协议功能一览（按模块，共 %d 个）\n\n' % len(rows))
        f.write('> 来自 proto/proto_map.json（libgame.so v9.9.90 静态导出）。参数类型来自 SerBuffer 写入序列。\n\n')
        mods = collections.OrderedDict()
        for mod, name, proto, resp, spec, args in rows:
            mods.setdefault(mod, []).append((name, proto, resp, spec, args))
        for mod, items in mods.items():
            f.write('## %s (%d)\n\n' % (mod, len(items)))
            f.write('| 函数 | proto | 响应 | 参数 | C++签名 |\n|---|---|---|---|---|\n')
            for name, proto, resp, spec, args in items:
                f.write('| %s | %d | %d | %s | %s |\n' % (name, proto, resp, ','.join(spec) or '-', args or '-'))
            f.write('\n')

    print('rows', len(rows))
    print('modules', len(set(r[0] for r in rows)))


if __name__ == '__main__':
    main()
