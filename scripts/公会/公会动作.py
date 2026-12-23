#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公会动作 —— 申请加入 / 捐献 / 公告 / 宣言 / 踢人 / 退出。

协议（参数类型来自 proto_map）：
  13309 cs_family_request_join(u32)   申请加入公会（公会 id）
  13311 cs_family_cancel_join(u32)    取消申请
  13319 cs_family_kick(u32)           踢人（成员 id）
  13323 cs_family_leacve()            退出公会
  13325 cs_family_change_notice(str)  改公告
  13336 cs_family_do_contribute(u16)  捐献
  13368 cs_family_change_slogan(str)  改宣言

实测（2026-12-23：用本号创建了公会「测试会」 id=102551 后）：
  13336 contribute(1/2) → 码 0 成功；contribute(0/4/5/99) → 码 1（文案查 20000061+ 区间）
  13325/13368 → 码 0 成功（响应回显字符串）
  13309 request_join → 码 0 = 申请已发出（等会长批；已被别的公会入会时会走 20000021 已公会等文案）
  13317 公会信息：0=在公会，1=不在公会
返回码文案：tools/code_text.py 现在会识别「mov/movk 组合出的 2000xxxx 文案基址 + code」这模式
（家族管理类都用它，比如 13309 的 1→已有公会 …）。
用法:
    python3 "scripts/公会/公会动作.py" join <公会id>
    python3 "scripts/公会/公会动作.py" contribute <数值>
    python3 "scripts/公会/公会动作.py" notice <文本>
    python3 "scripts/公会/公会动作.py" slogan <文本>
    python3 "scripts/公会/公会动作.py" kick <成员id>
    python3 "scripts/公会/公会动作.py" leave
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core.fmt import code_line
from core.serbuffer import Writer
from core.session import Session, load_cred, default_cred_path


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    arg = sys.argv[2] if len(sys.argv) > 2 else ''
    if cmd == 'join':
        proto, args, name = 13309, Writer().u32(int(arg)).build(), '申请加入'
    elif cmd == 'cancel':
        proto, args, name = 13311, Writer().u32(int(arg)).build(), '取消申请'
    elif cmd == 'kick':
        proto, args, name = 13319, Writer().u32(int(arg)).build(), '踢人'
    elif cmd == 'leave':
        proto, args, name = 13323, b'', '退出公会'
    elif cmd == 'notice':
        proto, args, name = 13325, Writer().str(arg).build(), '改公告'
    elif cmd == 'contribute':
        proto, args, name = 13336, Writer().u16(int(arg or 0)).build(), '捐献'
    elif cmd == 'slogan':
        proto, args, name = 13368, Writer().str(arg).build(), '改宣言'
    else:
        print(__doc__)
        return 1
    s = Session(load_cred(default_cred_path()))
    s.login()
    try:
        r = s.request(proto, args, 8)
        print("%s %d: %s" % (name, proto, code_line(proto, r)))
        return r
    finally:
        s.close()


if __name__ == '__main__':
    main()
