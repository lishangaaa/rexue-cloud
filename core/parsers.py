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


# ---------------------------------------------------------------- 返回码文案
# 来源：libgame.so 各 sc_ 处理函数的 switch 分支（TK_Message::showMessage 的文案键）
#      + APK assets/language/language_zh.ini 对应文本
# 说明：一般 1 = 成功；这里列出非 1 的码。未列出 = 客户端默认分支（不提示/原样）
RESULT_TEXT = {
    11949: {2: '已签过到', 3: '未达到签到条件', 4: '未知错误'},
    11947: {2: '已领取过了', 3: '未达到领取条件', 4: '未知错误'},
    14801: {0: '已加入卡洛斯的队列（报名成功）',
            5: '队伍中有人次数不够', 6: '队伍中有人正在战场', 7: '队伍中有人等级不够',
            8: '10秒内只能进行1次匹配', 9: '10秒内只能进行1次匹配',
            0x15: '您处于挂机惩罚中', 0x16: '队伍中有成员处于挂机惩罚中'},
    21211: {2: '已报名（同一次登录内重复报名）', 3: '没有报名权限',
            4: '排位赛训练师您或者您的队友报名次数不够了', 5: '排位赛您的队伍段位差距过大',
            6: '排位赛您的队伍未能转换为排位赛队形', 7: '排位赛您的队伍等级不足',
            8: '您的队伍人数不满足排位赛要求'},
    16217: {0: '未执行（一键挑战失败；客户端前置要求 VIP≥9 且宝箱已领）'},
}


# 各协议「成功」的返回码（未列 = [1]；0 有时也是成功，见 14801）
OK_CODES = {
    14801: (0,),        # 0 = 报名成功（加入卡洛斯队列）
    21211: (1, 2),      # 2 = 同一次登录内重复报名（已报名）
}

_AUTO_TEXT = None


def auto_text():
    """加载 tools/code_text.py 自动从 libgame.so 提取的 全协议 返回码文案（proto/code_text.json）。"""
    global _AUTO_TEXT
    if _AUTO_TEXT is None:
        import json, os
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            'proto', 'code_text.json')
        try:
            raw = json.load(open(path, encoding='utf-8'))
            _AUTO_TEXT = {}
            for k, v in raw.items():
                m = {}
                for c, t in v.get('code', {}).items():
                    m[int(c) if str(c).isdigit() else c] = t
                _AUTO_TEXT[int(k)] = m
        except Exception:
            _AUTO_TEXT = {}
    return _AUTO_TEXT


def is_ok(proto, code):
    """该返回码是否表示成功。"""
    return code in OK_CODES.get(proto, (1,))


def result_text(proto, code):
    """把返回码翻译成客户端显示的中文文案（手工表 > 自动提取表 > 成功/返回码）。"""
    m = RESULT_TEXT.get(proto, {})
    if code in m:
        return m[code]
    if is_ok(proto, code):
        return '成功'
    am = auto_text().get(proto, {})
    if code in am:
        return am[code]
    if 'other' in am:
        return am['other']
    return '返回码 %d' % code
