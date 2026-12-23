#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""协议调用 —— 1297 个协议的统一 CLI 入口。

用法:
    python3 scripts/协议调用.py modules                # 列出全部模块
    python3 scripts/协议调用.py list [关键字]           # 列出协议（按模块分组）
    python3 scripts/协议调用.py call <完整协议名> [参数...]
    python3 scripts/协议调用.py call ItemManager::cs_item_bag

例:
    python3 scripts/协议调用.py call TK_RoleData::cs_role_info
    python3 scripts/协议调用.py call TK_MailData::cs_mail_draw_reward 12345
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path
from core import protocols


def cmd_modules():
    mods = protocols.by_module()
    for m in sorted(mods, key=lambda x: (-len(mods[x]), x)):
        print('%-40s %d' % (m, len(mods[m])))


def cmd_list(kw=''):
    for name in sorted(protocols.PROTOCOLS):
        proto, resp, spec = protocols.PROTOCOLS[name]
        if kw and kw.lower() not in name.lower():
            continue
        print('%-55s %-6d %s' % (name, proto, spec or '-'))


def cmd_call(argv):
    if not argv:
        print('用法: call <协议名> [参数...]')
        return
    name = argv[0]
    if name not in protocols.PROTOCOLS:
        hits = protocols.find(name)
        if len(hits) == 1:
            name = hits[0]
        else:
            print('找不到协议 %r；匹配: %s' % (name, hits[:10]))
            return
    proto, _resp, spec = protocols.PROTOCOLS[name]
    types = spec.split(',') if spec else []
    if len(argv) - 1 < len(types):
        print('参数不够: %s 需要 %d 个 (%s)，给了 %d 个'
              % (name, len(types), spec or '-', len(argv) - 1))
        return
    args = []
    for t, v in zip(types, argv[1:]):
        args.append(v if t == 's' else int(v, 0))
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        b = protocols.call(s, name, *args)
        if not b:
            head = '空响应'
        else:
            from core.parsers import result_text
            txt = result_text(proto, b[0])
            head = ('返回码 %02x → %s' % (b[0], txt)) if not txt.startswith('返回码 ') \
                else ('首字节 %02x（没查到文案）' % b[0])
        print('%s -> %d 字节  %s' % (name, len(b), head))
        print('  hex: %s%s' % (b[:120].hex(), '...' if len(b) > 120 else ''))
        return b
    finally:
        s.close()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    if cmd == 'modules':
        cmd_modules()
    elif cmd == 'list':
        cmd_list(sys.argv[2] if len(sys.argv) > 2 else '')
    elif cmd == 'call':
        cmd_call(sys.argv[2:])
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
