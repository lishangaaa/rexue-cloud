#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 docs/待做协议清单.md —— 按「还能做什么」分档列出未覆盖的协议。

分档：
  A 数据类（无返回码）  sc_ 首个 Read 不是 u8 → 首字节不是返回码，is_ok 会误判为失败；
                       这些是可读的查询数据（例如 19801 cs_medal_info / 15501 cs_galatica_info）
  B 成功但未做脚本      返回码是成功码，但 scripts/ 还没用到（docs/可用协议功能清单.md 表2）
  C 有响应但非成功码    条件/前置不满足（表4），可按文案判断条件后做
  D 超时无响应          服务端不回（做不了）

用法: python3 tools/gen_todo_doc.py
"""
import collections
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.parsers import is_ok, result_text  # noqa: E402
from core import autodec, protocols  # noqa: E402


def script_cover():
    cov = collections.defaultdict(list)
    files = glob.glob(os.path.join(ROOT, 'scripts', '**', '*.py'), recursive=True)
    files += [os.path.join(ROOT, 'core', 'daily.py')]
    files += glob.glob(os.path.join(ROOT, 'webscripts', '*.js'))
    all_protos = {v[0] for v in protocols.PROTOCOLS.values()}
    for p in files:
        s = open(p, encoding='utf-8').read()
        rel = os.path.relpath(p, ROOT)
        for num in set(re.findall(r'\b(\d{4,5})\b', s)):
            if int(num) in all_protos:
                cov[int(num)].append(rel)
    return cov


def main():
    d = json.load(open(os.path.join(ROOT, 'probe_results', 'merged.json'), encoding='utf-8'))
    res = d['results']
    cov = script_cover()

    uniq = {}
    for r in res:
        key = (r['proto'], r['names'][0])
        if key not in uniq:
            uniq[key] = r
    rows = list(uniq.values())

    data_only, succ, fail, timeout = [], [], [], []
    for r in rows:
        if r['result'] == 'timeout':
            timeout.append(r)
            continue
        if r['result'] != 'ok' or not r.get('hex'):
            continue
        code = int(r['hex'][:2], 16)
        rd = autodec.reads(r['proto'])
        if rd and rd[0] != 'u8':
            r['_first'] = rd[0]
            data_only.append(r)
        elif is_ok(r['proto'], code):
            succ.append(r)
        else:
            fail.append(r)

    def mod(r):
        return r['names'][0].split('::')[0]

    def nm(r):
        return r['names'][0].split('::')[-1]

    L = []
    A = L.append
    A('# 待做协议清单（还能做什么）\n')
    A('> 自动生成：`python3 tools/gen_todo_doc.py`（数据源 `probe_results/merged.json` + '
      '`core.autodec.reads` + `scripts/` 覆盖扫描）\n')

    unc_data = [r for r in data_only if r['proto'] not in cov]
    unc_succ = [r for r in succ if r['proto'] not in cov]
    A('- **A 数据类（无返回码）未覆盖**：%d 个（总 %d）' % (len(unc_data), len(data_only)))
    A('- **B 成功但未做脚本**：%d 个（总 %d）' % (len(unc_succ), len(succ)))
    A('- C 有响应但非成功码：%d 个；D 超时无响应：%d 个\n' % (len(fail), len(timeout)))

    A('## A. 数据类协议（无返回码，首字段是数据）\n')
    A('判定：`sc_xxx(SerBuffer*)` 的第一个 `Read*` 不是 `u8`（`core.autodec.reads`）→ 响应没有返回码，'
      '`is_ok()` 会按返回码判成失败。这些是**可读查询数据**，直接解析即可（`autodec.describe` 已可自动解一层）。\n')
    by = collections.defaultdict(list)
    for r in unc_data:
        by[mod(r)].append(r)
    A('| 模块 | 数量 | 协议（proto 名称 参数 响应字节 首字段） |')
    A('|---|---|---|')
    for m in sorted(by, key=lambda x: (-len(by[x]), x)):
        items = ['%d %s [%s %dB %s]' % (r['proto'], nm(r), r.get('spec') or '-', r.get('len', 0), r['_first'])
                 for r in sorted(by[m], key=lambda x: x['proto'])]
        A('| %s | %d | %s |' % (m, len(by[m]), '；'.join(items)))
    A('')

    A('## B. 成功码正确但还没写脚本的协议\n')
    A('| 模块 | 协议 | proto | 参数 | 响应字节 |')
    A('|---|---|---|---|---|')
    for r in sorted(unc_succ, key=lambda x: (mod(x), x['proto'])):
        A('| %s | %s | %d | %s | %d |' % (mod(r), nm(r), r['proto'], r.get('spec') or '-', r.get('len', 0)))
    A('')
    A('共 %d 个。\n' % len(unc_succ))

    A('## C. 有响应但不是成功码（条件/前置未满足）按模块 top 20\n')
    A('| 模块 | 数量 | 例子 |')
    A('|---|---|---|')
    byf = collections.defaultdict(list)
    for r in fail:
        byf[mod(r)].append(r)
    for m in sorted(byf, key=lambda x: -len(byf[x]))[:20]:
        ex = byf[m][0]
        code = int(ex['hex'][:2], 16)
        A('| %s | %d | %d %s → %d「%s」 |' % (m, len(byf[m]), ex['proto'], nm(ex), code, result_text(ex['proto'], code)))
    A('')

    A('## D. 超时无响应（做不了）按模块 top 15\n')
    A('| 模块 | 数量 |')
    A('|---|---|')
    byt = collections.defaultdict(int)
    for r in timeout:
        byt[mod(r)] += 1
    for m in sorted(byt, key=lambda x: -byt[x])[:15]:
        A('| %s | %d |' % (m, byt[m]))
    A('')

    path = os.path.join(ROOT, 'docs', '待做协议清单.md')
    open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('wrote %s; data-only未覆盖 %d / 成功未覆盖 %d / fail %d / timeout %d'
          % (path, len(unc_data), len(unc_succ), len(fail), len(timeout)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
