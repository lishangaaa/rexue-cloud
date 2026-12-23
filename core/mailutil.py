"""邮件列表（11401 响应）的解析工具。

响应结构（实测）：
    3 字节头 (01 01 01) + u16 数量
    每条：u64 mailId | u8 | u32 | u16 标题长 + 标题 | u16 正文长 + 正文 | ……（后面字段不定）
→ 正文之后到下一条之间字段长度不固定，所以“找下一条”用试探：从当前位置往后找第一个
   能按 (u64 id, u8, u32, u16 len + utf8 标题, u16 len + utf8 正文) 解析成功的位置。
"""
import struct


def try_record(b, i):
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
    """返回邮件 id 列表。"""
    out = []
    if len(b) < 5:
        return out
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

def parse_mail_entries(b):
    """解析邮件列表为 [{id, title, body}]（结构同 parse_mails，额外取标题/正文）。"""
    out = []
    if len(b) < 5:
        return out
    cnt = struct.unpack_from('>H', b, 3)[0]
    i = 5
    for _ in range(cnt):
        r = try_record(b, i)
        if not r:
            break
        mid, end = r
        tl = struct.unpack_from('>H', b, i + 13)[0]
        title = b[i + 15:i + 15 + tl].decode('utf-8', 'replace')
        cl = struct.unpack_from('>H', b, i + 15 + tl)[0]
        body = b[i + 17 + tl:i + 17 + tl + cl].decode('utf-8', 'replace')
        out.append({'id': mid, 'title': title, 'body': body})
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
