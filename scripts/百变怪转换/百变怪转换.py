#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""百变怪转换（ger2_exchange / 精灵转换）—— 18407。

来源（libgame.so 反汇编，2026-12-23）：
  文案 `已上阵百变怪不可进行转换` 的引用在 TK_NodeGerUnit::onGerExChangeClick →
  PM_LayerGerExchangeMain（精灵转换窗口）→ 点「转换」时 onSendProto 尾调用
  `TK_GerManager::cs_ger2_exchange(u64 精灵uid, u32 目标精灵id)`，协议号 **18407**。
  18408 响应：u8 返回码（==1 才走成功分支），否则弹提示。

协议参考：18407 cs_ger2_exchange TK_GerManager (u64, u32)
  实测：u64=0x1234567,u32=7001 → 1 字节 00（条件不满足，不是百变怪或已上阵）

用法:
    python3 "scripts/百变怪转换/百变怪转换.py" convert <精灵uid> <目标精灵id>
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path

def main():
    if len(sys.argv) < 4 or sys.argv[1] != 'convert':
        print(__doc__)
        return 1
    uid = int(sys.argv[2], 0)
    target = int(sys.argv[3], 0)
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        r = s.request(18407, Writer().u64(uid).u32(target).build(), 8)
        code = r[0] if r else -1
        print('百变怪转换: 精灵 uid=%d → 目标精灵 %d | 返回码 %d%s'
              % (uid, target, code, '（成功）' if code == 1 else '（失败）'))
    finally:
        s.close()
    return 0

if __name__ == '__main__':
    sys.exit(main())
