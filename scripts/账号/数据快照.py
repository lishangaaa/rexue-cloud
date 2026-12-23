#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""数据快照 —— 把当前账号的关键状态抓一份存成 JSON（snapshots/ 目录）。

包含：角色信息(解析) + 邮件数 + 每日可领状态 + 签到信息 + 背包字节数。
用法: python3 "scripts/账号/数据快照.py"
"""
import json, os, struct, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path
from core import autodec
from core.parsers import parse_role_info
from core.mailutil import parse_mails


def fields_of(proto, body):
    f, used, rest = autodec.decode_proto(proto, body)
    return {'fields': [v for _t, v in f], 'rest_bytes': len(rest) // 2}


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    snap = {'time': time.strftime('%Y-%m-%d %H:%M:%S')}
    try:
        snap['role'] = parse_role_info(s.request(10101))
        snap['mail_count'] = len(parse_mails(s.request(11401, bytes([0]) + struct.pack('>Q', 0))))
        snap['daily_list'] = fields_of(11001, s.request(11001))
        snap['sign_info'] = fields_of(16902, s.request(16902))
        snap['bag_len'] = len(s.request(10601))
        os.makedirs(os.path.join(ROOT, 'snapshots'), exist_ok=True)
        fn = os.path.join(ROOT, 'snapshots', time.strftime('%Y%m%d-%H%M%S') + '.json')
        json.dump(snap, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('已写入', fn)
        print(json.dumps({k: v for k, v in snap.items() if k != 'role'}, ensure_ascii=False))
        return snap
    finally:
        s.close()


if __name__ == '__main__':
    main()
