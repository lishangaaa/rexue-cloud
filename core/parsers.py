"""响应解析小工具（字段按 sc_role_info 的读取顺序解出来，语义未完全确认的用 fN 命名）。"""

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
    13317: (0,),        # 公会信息：0=在公会，1=不在公会
    13325: (0,),        # 改公告成功（cbz code==0 → 读 u8+str 回显）
    13368: (0,),        # 改宣言成功
}

# 13323 退会：code 2/6 走专用文案（分支里 mov w2,#0x2d39 / #0x2dd3），不是 base+code 的通用表
RESULT_TEXT.setdefault(13323, {}).update({2: '会长不能离开公会', 6: '已报名公会战，不能退出公会'})

_AUTO_TEXT = None
_AUTO_OK = {}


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
                if v.get('ok') in (0, 1):
                    _AUTO_OK[int(k)] = int(v['ok'])
        except Exception:
            _AUTO_TEXT = {}
    return _AUTO_TEXT


def is_ok(proto, code):
    """该返回码是否表示成功（手工表 > 自动推断的 ok 码 > 默认 1）。"""
    if proto in OK_CODES:
        return code in OK_CODES[proto]
    auto_text()  # 触发加载
    if proto in _AUTO_OK:
        return code == _AUTO_OK[proto]
    return code == 1


def _fmt_text(t, code):
    """文案里带 %d/%s 的（CCString::createWithFormat 格式化串）把码值填进去。"""
    if isinstance(t, str) and ('%d' in t or '%s' in t):
        return t.replace('%d', str(code)).replace('%s', str(code))
    return t


def result_text(proto, code):
    """把返回码翻译成客户端显示的中文文案（手工表 > 自动提取表 > 成功/返回码）。"""
    m = RESULT_TEXT.get(proto, {})
    if code in m:
        return m[code]
    if is_ok(proto, code):
        return '成功'
    am = auto_text().get(proto, {})
    if code in am:
        return _fmt_text(am[code], code)
    if 'other' in am:
        return _fmt_text(am['other'], code)
    return '返回码 %d' % code

def parse_bag(b):
    """解析 10601（cs_item_bag 响应）→ {'total': u16, 'items': [...]}。

    结构（实测 + 反汇编 sc_item_bag / sc_item_new / ItemData::ReadFromItemSteam 确认，
    整包 1728 字节刚好解完 27 条）：
        u16 total | u16 1(表类型) | u16 条数
        每条: u64 uid |
              u16 id(ItemData+40) | u16 f42 | u8 f44 | u32 count(+48) | u32 f76 | u32 f92 |
              u8 f96 | u8 f97 | u8 f98 | u16 f100 |
              u16 属性数 n → n×(u8,u8,u32) |
              u16 命格数 m → m×(u16,u64) |
              u16 f106 | u16 f108 | u64 f112
    """
    r = Reader(b)
    out = {'total': 0, 'items': []}
    try:
        out['total'] = r.u16()
        out['table'] = r.u16()
        n = r.u16()
    except Exception:
        return out
    for _ in range(n):
        try:
            uid = r.u64()
            it = {'uid': uid, 'id': r.u16(), 'f42': r.u16(), 'f44': r.u8(),
                  'count': r.u32(), 'f76': r.u32(), 'f92': r.u32(),
                  'f96': r.u8(), 'f97': r.u8(), 'f98': r.u8(), 'f100': r.u16()}
            na = r.u16()
            it['attrs'] = []
            for _a in range(na):
                it['attrs'].append((r.u8(), r.u8(), r.u32()))
            nd = r.u16()
            it['destiny'] = []
            for _d in range(nd):
                it['destiny'].append((r.u16(), r.u64()))
            it['f106'] = r.u16()
            it['f108'] = r.u16()
            it['f112'] = r.u64()
        except Exception:
            out['truncated'] = True
            break
        out['items'].append(it)
    return out

# ---- 公会（PM_FamilySummary::create 的读取顺序）----
_FAMILY_SEQ = ['u32', 's', 's', 'u16', 'u16', 'u32', 's', 'u8', 'u32', 'u32', 's', 'u128',
               'u32', 'u32', 'u16']


def _fam_read(b, i, t):
    if t == 'u8':
        return b[i], i + 1
    if t == 'u16':
        return int.from_bytes(b[i:i + 2], 'big'), i + 2
    if t == 'u32':
        return int.from_bytes(b[i:i + 4], 'big'), i + 4
    if t == 'u128':
        return int.from_bytes(b[i:i + 16], 'big'), i + 16
    n = int.from_bytes(b[i:i + 2], 'big')
    return b[i + 2:i + 2 + n].decode('utf-8', 'replace'), i + 2 + n


def parse_family_list(b):
    """解析 13305（公会列表）响应：u8 u8 | u16 条数 | 若干条 FamilySummary。

    FamilySummary 15 个字段（按读取顺序，语义按常见值推断）：
      [0] u32 公会id  [1] str 名称  [2] str 宣言  [3] u16 等级?  [4] u16 人数?
      [5] u32 排名  [6] str 公告  [7] u8  [8] u32  [9] u32  [10] str 会长名?
      [11] u128  [12] u32  [13] u32  [14] u16
    实测 1123 字节 / 10 条刚好解完。
    """
    out = []
    if len(b) < 4:
        return out
    n = int.from_bytes(b[2:4], 'big')
    i = 4
    for _ in range(n):
        try:
            vals = []
            for t in _FAMILY_SEQ:
                v, i = _fam_read(b, i, t)
                vals.append(v)
        except Exception:
            break
        out.append({'id': vals[0], 'name': vals[1], 'notice': vals[2], 'f3': vals[3],
                    'f4': vals[4], 'rank': vals[5], 'f6': vals[6]})
    return out


def parse_family_search(b):
    """解析 13339（按名搜公会）响应：u8 code(1 成功) | u16 条数 | 若干条 FamilySummary。"""
    out = []
    if len(b) < 4:
        return out
    n = int.from_bytes(b[1:3], 'big')
    i = 3
    for _ in range(n):
        try:
            vals = []
            for t in _FAMILY_SEQ:
                v, i = _fam_read(b, i, t)
                vals.append(v)
        except Exception:
            break
        out.append({'id': vals[0], 'name': vals[1], 'notice': vals[2], 'f3': vals[3],
                    'f4': vals[4], 'rank': vals[5], 'f6': vals[6]})
    return out
