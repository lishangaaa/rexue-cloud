#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""背包列表 —— 拉取背包物品列表（协议 10601 → 10602）并按物品聚合输出。

结构由 sc_item_bag / sc_item_new / ItemData::ReadFromItemSteam 反汇编确认（见 core/parsers.parse_bag）。
输出：总条数 + 每种物品（id × 总数）+ 每条的属性列（属性 id:值）。
用法: python3 "scripts/背包/背包列表.py"           # 汇总
      python3 "scripts/背包/背包列表.py" -d        # 展开每一条
"""
import collections, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.parsers import parse_bag
from core.session import Session, load_cred, default_cred_path


def main():
    detail = '-d' in sys.argv
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        body = s.request(10601, b'', 10)
        d = parse_bag(body)
        items = d['items']
        print("背包: %d 字节，%d 条物品（total=%d）" % (len(body), len(items), d['total']))
        if d.get('truncated'):
            print("  ⚠ 有截断，结构可能和当前版本不符")
        group = collections.OrderedDict()
        for it in items:
            g = group.setdefault(it['id'], {'n': 0, 'cnt': 0})
            g['n'] += 1
            g['cnt'] += it['count']
        print("种类 %d:" % len(group))
        for iid, g in sorted(group.items()):
            print("  物品 %-6d ×%-6d (%d 条)" % (iid, g['cnt'], g['n']))
        if detail:
            for it in items:
                attrs = ' '.join('%d:%d' % (a[1], a[2]) for a in it['attrs'])
                print("  %-14s id=%-6d count=%-6d 属性[%s]" % (hex(it['uid']), it['id'],
                                                           it['count'], attrs or '-'))
        return d
    finally:
        s.close()


if __name__ == '__main__':
    main()
