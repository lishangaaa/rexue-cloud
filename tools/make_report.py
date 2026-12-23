#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 probe_results/merged.json（两次探测的合并）整理成 docs/全量探测结果.md。"""
import collections, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from core.parsers import result_text, is_ok


def main():
    d = json.load(open(os.path.join(HERE, 'probe_results', 'merged.json'), encoding='utf-8'))
    res = d['results']
    ok = [r for r in res if r['result'] == 'ok']
    to = [r for r in res if r['result'] == 'timeout']
    bymod = collections.defaultdict(list)
    for r in ok:
        bymod[r['names'][0].split('::')[0]].append(r)

    lines = []
    A = lines.append
    A('# 全量协议探测结果（2026-12-23，老号）\n')
    A('> 由 `tools/probe_all.py --all --timeout 1.2` 对 `proto/proto_map.json` 全部请求单元跑出。')
    A('> 每条：默认参数（数字 0 / 字符串空）发一次；结果 `ok` = 收到响应（**不代表业务成功**），'
      '`timeout` = 服务端不回复。响应首字节多数是返回码，文案由 `tools/code_text.py` 从 libgame.so 提取。\n')
    A('- 请求单元：**%d**（去重后）' % len(res))
    A('- 收到响应 ok：**%d**（其中首字节=01 的成功类 **%d**）' % (
        len(ok), sum(1 for r in ok if r.get('hex','').startswith('01'))))
    A('- 超时无响应：**%d**' % len(to))
    A('- 无 proto 号未测：21 条（见 `docs/未解协议.md`）\n')
    A('## 按模块（ok / 首字节 01）\n')
    A('| 模块 | ok | 成功码01 |')
    A('|---|---|---|')
    for m in sorted(bymod, key=lambda x: (-len(bymod[x]), x)):
        rs = bymod[m]
        c1 = sum(1 for r in rs if r.get('hex', '').startswith('01'))
        A('| %s | %d | %d |' % (m, len(rs), c1))
    A('')
    A('## 各模块 ok 明细（码=返回码，文案=客户端提示）\n')
    for m in sorted(bymod, key=lambda x: (-len(bymod[x]), x)):
        A('### %s (%d)\n' % (m, len(bymod[m])))
        A('| 协议 | proto | 参数 | 长度 | 首字节 | 文案 |')
        A('|---|---|---|---|---|---|')
        for r in sorted(bymod[m], key=lambda x: x['proto']):
            hx = r.get('hex') or r.get('head') or ''
            code = int(hx[:2], 16) if hx else -1
            nm = r['names'][0].split('::')[1]
            txt = result_text(r['proto'], code) if code >= 0 else '-'
            A('| %s | %d | %s | %d | %s | %s |' % (nm, r['proto'], r['spec'] or '-', r['len'],
                                                 ('%02x' % code) if code >= 0 else '-', txt))
        A('')
    out = os.path.join(HERE, 'docs', '全量探测结果.md')
    open(out, 'w', encoding='utf-8').write('\n'.join(lines))
    print('wrote', out, len(lines), 'lines')


if __name__ == '__main__':
    main()
