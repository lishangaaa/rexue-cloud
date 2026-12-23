#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""区服列表 —— 列出账号可选的区服（loginquick 的 server_list），并标出当前配置用的是哪个。

说明：私服这 10 个「测试服」全部指向同一 host:port（110.42.5.38:9001），实测选 1 区和 10 区
拉到的角色数据完全一样（role_id 100001 / 示例角色）—— 区服号只是 /select 的一个参数。

切换区服：改 config/account.json 的 server_id，或命令行加 `--server N`（任意脚本都认），
或环境变量 REXUE_SERVER=N。

用法: python3 "scripts/账号/区服列表.py"
      python3 "scripts/账号/区服列表.py" --server 1
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path


def main():
    cred = load_cred(default_cred_path())
    s = Session(cred)
    s.refresh_access_code()
    s.fetch_ticket()
    cur = int(cred.get('server_id', 1))
    print('账号 %s 可选区服 %d 个（当前 server_id=%d）:' % (cred.get('uid'), len(s.servers), cur))
    print('  %-4s %-10s %-6s %-20s %s' % ('id', '名称', '状态', '地址', '当前'))
    for x in s.servers:
        mark = '← 当前' if x['id'] == cur else ''
        print('  %-4d %-10s %-6d %-20s %s' % (x['id'], x['name'], x['status'],
                                             '%s:%d' % (x['host'], x['port']), mark))
    if not any(x['id'] == cur for x in s.servers):
        print('  ⚠ 当前 server_id=%d 不在列表里' % cur)
    return s.servers


if __name__ == '__main__':
    main()
