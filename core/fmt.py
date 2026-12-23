"""脚本输出用的格式化小工具：把响应返回码翻译成客户端提示文案（人话）。"""
from .parsers import result_text, is_ok
from . import autodec


def code_of(body):
    """多数协议响应第 1 字节是返回码；空响应返回 -1。"""
    return body[0] if body else -1


def code_line(proto, body):
    """'返回码 01 → 成功' 这样的一行；数据型协议（没有返回码）给出字节数提示。"""
    if body is None or len(body) == 0:
        return '空响应'
    if autodec.is_data_proto(proto):
        return '数据协议（无返回码，%d 字节）' % len(body)
    c = code_of(body)
    return '返回码 %02x → %s' % (c, result_text(proto, c))


def ok_of(proto, body):
    return is_ok(proto, code_of(body))


def code_dict(proto):
    """该协议已知的全部 返回码 → 文案（供脚本 docstring / 文档使用）。"""
    from .parsers import RESULT_TEXT, auto_text
    out = {}
    out.update(auto_text().get(proto, {}))
    out.update(RESULT_TEXT.get(proto, {}))
    return out
