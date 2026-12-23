#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""服务器公告 —— 拉取两种公告列表（10302 公告 / 10332 公告2）并中文展示。

结构（反汇编核对，2026-12-23）：
  10302 cs_message_notice：u16 版本, u32 x, u16 条数, 条数×(u32 id, str 标题, str 内容), str 尾部 JSON
  10332 cs_message_notice2：u16 条数, 条数×(u32 id, str 标题, str 内容)
  10334 cs_message_notice2_info：u32 公告版本号

用法:
    python3 "scripts/账号/服务器公告.py"        # 公告列表摘要（标题 + 内容前几行）
    python3 "scripts/账号/服务器公告.py" -v     # 显示全文
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.parsers import parse_notice, parse_notice2
from core.session import Session, load_cred, default_cred_path


def short(text, verbose, n=160):
    t = (text or '').replace('\r\n', '\n').strip()
    if verbose:
        return t
    t = t.replace('\n', ' / ')
    return t if len(t) <= n else t[:n] + '…'


def show(title, items, verbose):
    print('%s: 共 %d 条' % (title, len(items)))
    for i, it in enumerate(items):
        print('  [%d] id=%d 标题：%s' % (i + 1, it['id'], it['title']))
        print('      内容：%s' % short(it['content'], verbose))


def main():
    verbose = '-v' in sys.argv
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        show('公告2（10332）', parse_notice2(s.request(10332, b'', 8)), verbose)
        n1 = parse_notice(s.request(10302, bytes(4), 8))
        show('公告（10302）', n1['items'], verbose)
        if n1.get('json_text'):
            print('  （10302 尾部附带一段 JSON 公告文本 %d 字节）' % len(n1['json_text']))
        ver = s.request(10334, b'', 8)
        if ver:
            print('公告版本号（10334）: %d' % int.from_bytes(ver[:4], 'big'))
    finally:
        s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
