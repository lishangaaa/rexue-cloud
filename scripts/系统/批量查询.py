#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量查询 —— 一次登录连发多条只读协议，逐条打印「自动解码」结果。

适合把还没写专用脚本的查询类协议（尤其 数据型：响应没有返回码）快速看一遍。
字段是按 libgame.so 里 sc_xxx(SerBuffer*) 的 Read* 顺序自动解的；循环结构只解第一层。

用法:
    python3 "scripts/系统/批量查询.py" <proto> <proto> ...          # 按 proto 号
    python3 "scripts/系统/批量查询.py" <协议名> ...                   # 按协议名（模糊）
    python3 "scripts/系统/批量查询.py" --module <模块关键字>          # 整个模块的无参协议
    python3 "scripts/系统/批量查询.py" --module <模块> --max 12
    python3 "scripts/系统/批量查询.py" <proto> --raw                  # 只看 hex
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core import autodec, protocols
from core.session import Session, load_cred, default_cred_path


def resolve(target):
    """proto 号 / 协议名（模糊）→ (proto, name)；找不到返回 (None, None)。"""
    if target.isdigit():
        p = int(target)
        names = [n for n, v in protocols.PROTOCOLS.items() if v[0] == p]
        return p, (names[0] if names else 'proto_%d' % p)
    hits = [n for n in protocols.PROTOCOLS if n.endswith('::' + target) or target in n]
    if not hits:
        return None, None
    hits.sort(key=lambda n: (not n.endswith('::' + target), len(n)))
    return protocols.PROTOCOLS[hits[0]][0], hits[0]


def main():
    argv = sys.argv[1:]
    if not argv:
        print(__doc__)
        return 1
    raw = '--raw' in argv
    argv = [a for a in argv if a != '--raw']
    max_fields = 12
    if '--max' in argv:
        i = argv.index('--max')
        max_fields = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    units = []
    if '--module' in argv:
        i = argv.index('--module')
        kw = argv[i + 1].lower()
        for name, (proto, _resp, spec) in protocols.PROTOCOLS.items():
            if spec:
                continue
            if '::' in name and name.split('::')[1].lower().startswith('cs_'):
                if kw in name.split('::')[0].lower() or kw in name.lower():
                    units.append((proto, name))
    for t in argv:
        if t.startswith('--'):
            continue
        p, nm = resolve(t)
        if p is None:
            print('!! 找不到协议: %s' % t)
            continue
        units.append((p, nm))
    # 去重（同 proto 同名只发一次）
    seen = set()
    uniq = []
    for p, nm in units:
        if (p, nm) in seen:
            continue
        seen.add((p, nm))
        uniq.append((p, nm))

    s = Session(load_cred(default_cred_path()))
    s.login()
    ok = 0
    try:
        for p, nm in uniq:
            try:
                body = s.request(p, b'', 3)
            except Exception as e:
                print('=== %d %s  ✗ %s' % (p, nm, e))
                continue
            ok += 1
            kind = '数据' if autodec.is_data_proto(p) else '返回码'
            print('=== %d %s  [%s] %d 字节' % (p, nm, kind, len(body)))
            if raw:
                print('    %s' % body[:400].hex())
                continue
            txt = autodec.describe(p, body, max_fields=max_fields)
            for line in txt.splitlines():
                print('  ' + line)
    finally:
        s.close()
    print('完成 %d/%d' % (ok, len(uniq)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
