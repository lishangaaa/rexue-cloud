#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重生成 docs/返回码文案表.md（数据源：proto/code_text.json + core.parsers 手工表）。

用法: python3 tools/gen_code_doc.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.parsers import RESULT_TEXT, OK_CODES  # noqa: E402


def main():
    ct = json.load(open(os.path.join(ROOT, 'proto', 'code_text.json'), encoding='utf-8'))
    pm = json.load(open(os.path.join(ROOT, 'proto', 'proto_map.json'), encoding='utf-8'))
    names = {}
    for e in pm:
        if e.get('proto') and e['name'].startswith('cs_'):
            names.setdefault(int(e['proto']), e['name'])
    for k, v in ct.items():
        names.setdefault(int(k), v.get('name', ''))

    ok_non1 = []
    for k in sorted(ct, key=int):
        v = ct[k]
        if v.get('ok') == 0:
            ok_non1.append((int(k), v.get('name', names.get(int(k), '')), '自动推断'))
    for p in sorted(OK_CODES):
        if p in ct and ct[str(p)].get('ok') == 0:
            continue
        ok_non1.append((p, names.get(p, '?'), ','.join(str(x) for x in OK_CODES[p]) + ' 手工'))
    ok_non1.sort()

    out = []
    out.append('# 返回码文案总表（返回码 → 客户端中文提示）\n')
    out.append('> 由 `tools/code_text.py` 从 `libgame.so` 各 `sc_xxx` 的 switch/分支 + '
               '`assets/language/language_zh.ini` 自动提取；\n'
               '> 手工补充在 `core/parsers.py:RESULT_TEXT` / `OK_CODES`。脚本输出用 '
               '`core.fmt.code_line` / `api.result` 直接取这里。\n')
    out.append('> 文案里带 `%d` 的（CCString::createWithFormat 格式化）显示时会把码值填进去。\n')
    out.append('> 约定：**未列出的码 = 该协议客户端不弹提示**；成功码默认 1；自动推断：'
               '码 1 是失败文案而码 0 无文案、或非 0 码走 cbnz 弹失败文案、'
               '或 mov/movk 出 2000xxxx 文案基址、或码 0 带「成功/获得/完成」文案 → 成功码 0'
               '（共 %d 个）；「成功/获得/完成」文案一律当成功。\n' % len(ok_non1))
    out.append('## 成功码不是 1 的协议\n')
    out.append('| 协议 | 成功码 | 来源 |')
    out.append('|---|---|---|')
    for p, nm, src in ok_non1:
        if src == '自动推断':
            out.append('| %d %s | 0 | 自动推断 |' % (p, nm))
        else:
            out.append('| %d %s | %s | 手工 |' % (p, nm, src.split()[0]))

    out.append('\n## 明细分协议\n')
    keys = sorted(set(ct.keys()) | set(str(p) for p in RESULT_TEXT), key=int)
    for k in keys:
        p = int(k)
        v = ct.get(k, {})
        manual = RESULT_TEXT.get(p, {})
        codes = {}
        for c, t in v.get('code', {}).items():
            codes[str(c)] = t
        for c, t in manual.items():
            codes[str(c)] = t
        nm = v.get('name') or names.get(p, '')
        out.append('### %d %s\n' % (p, nm))
        if not codes:
            out.append('（无文案）\n')
            continue
        out.append('| 返回码 | 客户端提示 |')
        out.append('|---|---|')
        for c in sorted(codes, key=lambda x: (0, int(x)) if str(x).isdigit() else (1, str(x))):
            label = c
            if str(c).isdigit():
                label = '%s (0x%02x)' % (c, int(c))
            out.append('| %s | %s |' % (label, str(codes[c]).replace('|', '\\|')))
        out.append('')

    path = os.path.join(ROOT, 'docs', '返回码文案表.md')
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('生成 %s（%d 协议，成功码非 1 共 %d 个）' % (path, len(keys), len(ok_non1)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
