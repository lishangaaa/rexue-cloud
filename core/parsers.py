"""响应解析小工具（字段按 sc_role_info 的读取顺序解出来，语义未完全确认的用 fN 命名）。"""
import struct

from .serbuffer import Reader


def parse_role_info(b):
    """解析 10102（cs_role_info 响应）。已知：role_id、name；其余按读取顺序给出。"""
    r = Reader(b)
    out = {}
    out['role_id'] = r.u32()          # 75605 —— 也是 Cocos2dxPrefsFile 里的 UserName
    out['name'] = r.str()             # 角色名
    out['f_u8'] = r.u8()
    out['f_str'] = r.str()
    out['f_u32_1'] = r.u32()
    out['f_u16_1'] = r.u16()
    out['f_u64_1'] = r.u64()
    out['f_u64_2'] = r.u64()
    out['f_u64_3'] = r.u64()
    out['f_u32_2'] = r.u32()
    out['f_u32_3'] = r.u32()
    out['f_u32_4'] = r.u32()
    out['f_u8_2'] = r.u8()
    out['f_u32_5'] = r.u32()
    out['f_u16_2'] = r.u16()
    out['f_u16_3'] = r.u16()
    out['f_u32_6'] = r.u32()
    out['f_u16_4'] = r.u16()
    out['f_u32_7'] = r.u32()
    out['f_u16_5'] = r.u16()
    out['rest_hex'] = b[r.i:].hex()
    return out
