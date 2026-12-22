#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""邮件领取 —— 拉取邮件列表，解析 mailId，逐封领取附件（协议 11406 → 11407，u64 mailId）。

已实测：逐封返回 01（成功），领取后邮件从列表消失。
用法: python3 "scripts/邮件/邮件领取.py"
"""
import os, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path


def try_record(b, i):
    """尝试从位置 i 解析一条邮件：u64 id | u8 | u32 | u16 len + 标题 | u16 len + 正文 | ..."""
    if i + 15 > len(b):
        return None
    mid = struct.unpack_from('>Q', b, i)[0]
    if mid == 0 or mid > 2 ** 40:
        return None
    tl = struct.unpack_from('>H', b, i + 13)[0]
    if not (1 <= tl <= 200) or i + 15 + tl + 2 > len(b):
        return None
    try:
        b[i + 15:i + 15 + tl].decode('utf-8')
    except Exception:
        return None
    cl = struct.unpack_from('>H', b, i + 15 + tl)[0]
    if not (1 <= cl <= 2000) or i + 15 + tl + 2 + cl > len(b):
        return None
    try:
        b[i + 15 + tl + 2:i + 15 + tl + 2 + cl].decode('utf-8')
    except Exception:
        return None
    return mid, i + 15 + tl + 2 + cl


def parse_mails(b):
    """返回 [(mailId, ...)]；响应头 3 字节，接着 u16 数量。"""
    out = []
    cnt = struct.unpack_from('>H', b, 3)[0]
    i = 5
    for _ in range(cnt):
        r = try_record(b, i)
        if not r:
            break
        mid, end = r
        out.append(mid)
        j = end
        nxt = None
        while j < end + 200 and j < len(b):
            if try_record(b, j):
                nxt = j
                break
            j += 1
        if nxt is None:
            break
        i = nxt
    return out


def main():
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        b = s.request(11401, bytes([0]) + struct.pack('>Q', 0))
        ids = parse_mails(b)
        print("邮件数: %d -> %s" % (len(ids), [hex(x) for x in ids]))
        ok = 0
        for mid in ids:
            r = s.request(11406, struct.pack('>Q', mid))
            ok += (len(r) >= 1 and r[0] == 1)
            print("  领取 %s -> %s" % (hex(mid), r.hex()))
        print("成功 %d / %d" % (ok, len(ids)))
        left = parse_mails(s.request(11401, bytes([0]) + struct.pack('>Q', 0)))
        print("剩余邮件: %d" % len(left))
        return ok
    finally:
        s.close()


if __name__ == '__main__':
    main()
