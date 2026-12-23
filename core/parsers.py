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
    # 神庙副本：sc 函数都是 `if (code != 0) return;` 然后继续读数据 → 0 = 成功
    9904: (0,),         # 用珠子
    9908: (0,),         # 刷新（实测 group=1/2 → 码 0 + 4 条槽位数据）
    9912: (0,),         # 查看/领取组合槽
    9919: (0,),         # 选 tag（实测 (0,2) → 00，group 从 1 起）
    # 维度空间
    23903: (0,),        # 选星级（实测 star=1 → 00）
    # 卡拉狄加：报名(15503 码0=您加入了卡拉狄加的队列) / 退队(15547 码0=退出队列)
    15503: (0,),
    15547: (0,),
    # 征服之岛：取消报名 / 战场基础信息 / 排行（实测都回 00）
    21507: (0,),
    21510: (0,),
    21536: (0,),
    # 钓鱼比赛：sc_fishingCompetition_rod_open/rod_close 码 0 才读后续字段 → 0 = 成功
    22103: (0,),
    22105: (0,),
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

# ---------------------------------------------------------------- 通用内嵌结构
def read_reward(r):
    """PM_RewardInfo（大多数协议的奖励字段）：
    u32×5 头部 + u16 物品数×(u16 id, u16 num, u8 rank, u16) + u16 精灵数×(u16 id, u16 level, u16 quality)
    """
    head = [r.u32() for _ in range(5)]
    items = []
    for _ in range(r.u16()):
        items.append({'id': r.u16(), 'num': r.u16(), 'rank': r.u8(), 'f': r.u16()})
    gers = []
    for _ in range(r.u16()):
        gers.append({'id': r.u16(), 'level': r.u16(), 'quality': r.u16()})
    return {'head': head, 'items': items, 'gers': gers}


def read_z_attrs(r):
    """TK_ZItemAttribute 列表：u16 条数 + 每条 (u8 标记, u8 属性id, u32 数值)。"""
    out = []
    for _ in range(r.u16()):
        out.append({'flag': r.u8(), 'attr': r.u8(), 'value': r.u32()})
    return out


# ---------------------------------------------------------------- 维度空间 239xx
def parse_dimension_info(b):
    """23902 cs_DimensionSpace_info：u8 状态, u32 开始, u32 结束, u8 选择星级, u8 首次进入。"""
    r = Reader(b)
    return {'state': r.u8(), 'start_time': r.u32(), 'end_time': r.u32(),
            'select_star': r.u8(), 'first_enter': r.u8()}


def parse_dimension_main(b):
    """23906 cs_DimensionSpace_maininfo（字段名对应 PM_DimensionSpaceManager 的 getter 偏移）。
    实测 55 字节刚好解完。"""
    r = Reader(b)
    out = {
        'dungeon_id': r.u16(), 'monster_id': r.u32(), 'monster_quality': r.u16(),
        'reward_dungeon_id': r.u16(), 'reward': read_reward(r), 'select_star': r.u8(),
        'dimension_power': r.u32(), 'atk_percent': r.u32(), 'hp_percent': r.u32(),
        'fight_count': r.u8(),
    }
    out['star_list'] = [r.u8() for _ in range(r.u16())]
    out['last_dungeon_id'] = r.u16()
    out['rest'] = r.rest().hex()
    return out


# ---------------------------------------------------------------- 神庙副本 99xx
def parse_temple_info(b):
    """9902 cs_templeReplica_info（实测 389 字节刚好解完）。

    结构（按 sc_templeReplica_info 的读取顺序）：
      2 组 × [u16 条数 + 条数×(u16 id, RewardInfo, u8 isLockRaw(0=锁), u16 num)]
      u8 have_up | u16 n + n×u16 标签列表 | u16 m + m×{u8 up_id, u8 type, u8 selected, RewardInfo, u32 end}
      u8, u8, u32
    """
    r = Reader(b)
    groups = []
    for _g in range(2):
        slots = []
        for _ in range(r.u16()):
            slots.append({'id': r.u16(), 'reward': read_reward(r),
                          'locked': r.u8() == 0, 'num': r.u16()})
        groups.append(slots)
    out = {'groups': groups, 'have_up': r.u8()}
    out['tags'] = [r.u16() for _ in range(r.u16())]
    ups = []
    for _ in range(r.u16()):
        ups.append({'up_id': r.u8(), 'type': r.u8(), 'selected': r.u8(),
                    'reward': read_reward(r), 'end': r.u32()})
    out['up_items'] = ups
    out['t1'] = r.u8()
    out['t2'] = r.u8()
    out['t3'] = r.u32()
    out['rest'] = r.rest().hex()
    return out


def parse_temple_slots(b):
    """9908 cs_templeReplica_refresh 响应：code 0 时 = u8 group(1/2) + u16 条数 + 每条
    (u16 id, RewardInfo, u8 isLockRaw, u16 num)；实测 148 字节刚好解完。"""
    r = Reader(b)
    code = r.u8()
    out = {'code': code, 'group': None, 'slots': [], 'rest': ''}
    if code != 0:
        out['rest'] = r.rest().hex()
        return out
    out['group'] = r.u8()
    for _ in range(r.u16()):
        out['slots'].append({'id': r.u16(), 'reward': read_reward(r),
                             'locked': r.u8() == 0, 'num': r.u16()})
    out['rest'] = r.rest().hex()
    return out


# ---------------------------------------------------------------- 友情竞赛/营地 227xx
def parse_camp_tents(b):
    """22781 camp_tent_list：u16 条数 + 每条 (u16 帐篷id, u16 效果数, 效果×(u8, u8, u32))。"""
    r = Reader(b)
    out = []
    for _ in range(r.u16()):
        tid = r.u16()
        eff = [{'a': r.u8(), 'b': r.u8(), 'v': r.u32()} for _ in range(r.u16())]
        out.append({'tent_id': tid, 'effects': eff})
    return out


def parse_camp_lands(b):
    """22795 camp_plant_list：u32 主人 id + u16 条数 + 每条
    (u8, u16, u8, u32, u8, u32, u32)（PM_FriendshipCampPlantLand::readData 的读取顺序）。"""
    r = Reader(b)
    owner = r.u32()
    lands = []
    for _ in range(r.u16()):
        lands.append({'a': r.u8(), 'b': r.u16(), 'c': r.u8(), 'd': r.u32(),
                      'e': r.u8(), 'f': r.u32(), 'g': r.u32()})
    return {'owner': owner, 'lands': lands, 'rest': r.rest().hex()}


# ---------------------------------------------------------------- 魂装 248xx
def parse_soul_item(b):
    """24806 soulEquip_item：u64 道具uid + u16 + u16（实测 12 字节）。"""
    r = Reader(b)
    return {'uid': r.u64(), 'f1': r.u16(), 'f2': r.u16()}


def parse_soul_attrs(b, has_uid=False):
    """24810 refine（code + u16 n + n×ZItemAttribute）/ 24814 extra_z_attr（code + u64 + 同）。
    实测 24813 响应 155 字节刚好解完（24 条）。"""
    r = Reader(b)
    out = {'code': r.u8(), 'attrs': []}
    if has_uid:
        out['uid'] = r.u64()
    out['attrs'] = read_z_attrs(r)
    out['rest'] = r.rest().hex()
    return out


# ---------------------------------------------------------------- 古代神话 251xx
def parse_ancient_refresh(b):
    """25108 ancientMyth_refresh：u16 条数 + 每条 (u16, u8) + u8 尾部（实测 63 字节）。"""
    r = Reader(b)
    rows = [{'id': r.u16(), 'v': r.u8()} for _ in range(r.u16())]
    return {'rows': rows, 'tail': r.u8(), 'rest': r.rest().hex()}


# ---------------------------------------------------------------- 魔法熔炉 191xx
def parse_magic_time(b):
    """19102 cs_magicFurnace_time：u32 startTime, u32 endTime, u32 showTime（getter 偏移 0x240/0x244/0x248）。"""
    r = Reader(b)
    return {'start_time': r.u32(), 'end_time': r.u32(), 'show_time': r.u32()}


def parse_magic_short(b):
    """19109 cs_magicFurnace_short_info：u64 progressCur, u64 progressMax, u16 boxCount。"""
    r = Reader(b)
    return {'progress_cur': r.u64(), 'progress_max': r.u64(), 'box_count': r.u16()}


def parse_magic_info(b):
    """19115 cs_magicFurnace_info：u8 boxLevel, u32 boxCurExp, u32 boxMaxExp, u16 boxCount,
    u64 progressCur, u64 progressMax（实测 27 字节刚好解完）。"""
    r = Reader(b)
    return {'box_level': r.u8(), 'box_cur_exp': r.u32(), 'box_max_exp': r.u32(),
            'box_count': r.u16(), 'progress_cur': r.u64(), 'progress_max': r.u64()}


# ---------------------------------------------------------------- 卡拉狄加 155xx
def parse_galactica_info(b):
    """15502 cs_galatica_info（sc_galatiac_info，客户端拼写如此）：
    u16 times, u16 curTimes, u16 buyLeft, u16 planeLevel, u16 列表数量 + n×u32,
    u32 winGas, u8 punishState, u32 punishTime（实测 31 字节刚好解完）。"""
    r = Reader(b)
    out = {'times': r.u16(), 'cur_times': r.u16(), 'buy_left': r.u16(), 'plane_level': r.u16()}
    out['list'] = [r.u32() for _ in range(r.u16())]
    out['win_gas'] = r.u32()
    out['punish_state'] = r.u8()
    out['punish_time'] = r.u32()
    out['rest'] = r.rest().hex()
    return out


# ---------------------------------------------------------------- 双打 212xx
def parse_doublematch_roleinfo(b):
    """21218 cs_doublematch_roleinfo（43 字节刚好解完；字段名对应 PM_DoubleBattleManager getter 偏移）。

    u8 code, u8 f0, u16 f1, u32 f2, u32 canBattleTime(0x8c), u32 nextBuyCost(0x94),
    u32 seasonTime(0x98), u32 f3, u32 maxTime(0x90), u32 f4, u32 f5,
    u8 f6, u16 f7, u32 f8
    """
    r = Reader(b)
    out = {'code': r.u8(), 'f0': r.u8(), 'f1': r.u16(), 'f2': r.u32(),
           'can_battle_time': r.u32(), 'next_buy_cost': r.u32(), 'season_time': r.u32(),
           'f3': r.u32(), 'max_time': r.u32(), 'f4': r.u32(), 'f5': r.u32(),
           'f6': r.u8(), 'f7': r.u16(), 'f8': r.u32()}
    out['rest'] = r.rest().hex()
    return out


# ---------------------------------------------------------------- 钓鱼 218xx
def parse_fishing_info(b):
    """21802 cs_fishing_info（字段名对应 PM_FishManager getter 偏移；实测 30 字节刚好解完）。

    u8 poolId(0x39), u8 fishLevel(0x3a), u32 fishCurExp(0x3c), u8 leftCount(0x40),
    u8 state(0x41), u32 tsStart(0x4c), u32 tsBite(0x44), u32 tsTimeout(0x48),
    u8 creelUse(0x54), u8 creelLevel(0x55), u8 rodLevel(0x56), u8 leftBuyCount(0x57),
    u16 buyConsume(0x58), u8 alreadyBuyCount(0x5a), u8 rodSkinId(0x5b),
    u16 数量 + 数量×u8（已解锁鱼竿等级列表）
    """
    r = Reader(b)
    out = {'pool_id': r.u8(), 'fish_level': r.u8(), 'fish_exp': r.u32(), 'left_count': r.u8(),
           'state': r.u8(), 'ts_start': r.u32(), 'ts_bite': r.u32(), 'ts_timeout': r.u32(),
           'creel_use': r.u8(), 'creel_level': r.u8(), 'rod_level': r.u8(),
           'left_buy_count': r.u8(), 'buy_consume': r.u16(), 'already_buy_count': r.u8(),
           'rod_skin': r.u8()}
    out['rod_levels'] = [r.u8() for _ in range(r.u16())]
    out['rest'] = r.rest().hex()
    return out


def parse_fishing_creel(b):
    """21810 cs_fishing_creel_info：u16 条数 + 每条 (u8 鱼?, u32 数值?, u16 数量?) + u32 FishAddExp[0x70]。"""
    r = Reader(b)
    items = [{'a': r.u8(), 'b': r.u32(), 'c': r.u16()} for _ in range(r.u16())]
    return {'items': items, 'exp_add': r.u32(), 'rest': r.rest().hex()}


# ---------------------------------------------------------------- 商店 10701
def parse_shop_buy_num(b):
    """10702 cs_shop_buy_num：u16 条数 + 每条 (u16 商店id, u16 商品id, u16 已购次数, u16 上限, u8 可用标记)。
    实测 5186 字节 / 576 条刚好解完。"""
    r = Reader(b)
    out = []
    for _ in range(r.u16()):
        out.append({'shop': r.u16(), 'goods': r.u16(), 'bought': r.u16(),
                    'limit': r.u16(), 'flag': r.u8()})
    return out


# ---------------------------------------------------------------- 公告 103xx
def parse_notice(b):
    """10303 cs_message_notice：u16 版本, u32 x, u16 条数, 条数×(u32 id, str 标题, str 内容),
    str 尾部 JSON（多个 JSON 对象拼接，字段 title/desc/content/startTime/endTime）。"""
    r = Reader(b)
    ver, x, n = r.u16(), r.u32(), r.u16()
    items = [{'id': r.u32(), 'title': r.str(), 'content': r.str()} for _ in range(n)]
    tail = r.str() if not r.eof() else ''
    return {'ver': ver, 'x': x, 'items': items, 'json_text': tail, 'rest': r.rest().hex()}


def parse_notice2(b):
    """10333 cs_message_notice2：u16 条数, 条数×(u32 id, str 标题, str 内容)。"""
    r = Reader(b)
    return [{'id': r.u32(), 'title': r.str(), 'content': r.str()} for _ in range(r.u16())]


# ---------------------------------------------------------------- 秘闻（祝福）240xx
def parse_bless_info(b):
    """24001 sc_gerBless_info：u16 n1 + n1×u16 + u16 n2 + n2×u16 + u16。

    反汇编：第一组写 PM_BlessManager+0x1a（getSkillLevel / ifElfMax / 24003 up_ger 读改同一张表），
    第二组写 +0x24（24005 up_totem 改的表），最后一个 u16 写 +0x34。
    实测 30 字节：4 项 + 8 项 + 1 个值。
    """
    r = Reader(b)
    n1 = r.u16()
    skills = [r.u16() for _ in range(n1)]
    n2 = r.u16()
    totems = [r.u16() for _ in range(n2)]
    cur = r.u16() if not r.eof() else 0
    return {'skill_levels': skills, 'totem_levels': totems, 'cur': cur, 'rest': r.rest().hex()}


def parse_bless_up(b):
    """24003 / 24005 sc_gerBless_up_ger / sc_gerBless_up_totem：u8 返回码, u8 下标, u16 新等级。
    返回码 1=已达最高星级，2=碎片不足 / 材料不足（文案见 code_text）。"""
    r = Reader(b)
    out = {'code': r.u8()}
    if not r.eof():
        out['index'] = r.u8()
    if not r.eof():
        out['value'] = r.u16()
    out['rest'] = r.rest().hex()
    return out


# ---------------------------------------------------------------- 迷你伙伴 233xx
def parse_mini_info(b):
    """23316 sc_item2_mini_info：u64 请求uid, u8 请求下标, u64 等级相关, u16, u16, u16（23 字节）。

    反汇编：读进 PM_MiniEquipManeger+0x148(u64) / +0x150(u8) / +0x158(u64) / +0x160,+0x162,+0x164(u16)，
    然后 setRankUpUItemUID() 算出能用来进阶的道具。
    """
    r = Reader(b)
    return {'uid': r.u64(), 'idx': r.u8(), 'u64': r.u64(),
            'u16a': r.u16(), 'u16b': r.u16(), 'u16c': r.u16(), 'rest': r.rest().hex()}


# ---------------------------------------------------------------- 召唤商店（扭蛋）120xx
def parse_box_shop_dtl(b):
    """12021 sc_box_shopboxdtl：3 个商店 × 3 个 u32 刷新时间（9×u32 = 36 字节恰好解完）。

    反汇编：双重循环 3×3，读 u32 → PM_CallShopTemple::setShopRefreshTime(shopIndex, j, value)。
    """
    r = Reader(b)
    shops = []
    for i in range(3):
        shops.append([r.u32(), r.u32(), r.u32()])
    return {'shops': shops, 'rest': r.rest().hex()}


# ---------------------------------------------------------------- 无尽塔 236xx
def parse_tower_time(b):
    """23602 sc_rushTower_time：u32 开始, u32 结束, u32 展示（12 字节；getter 0x18/0x1c/0x20）。"""
    r = Reader(b)
    return {'start_time': r.u32(), 'end_time': r.u32(), 'show_time': r.u32()}


def parse_tower_rank_reward(b):
    """23610 sc_rushTower_rankReward：u16 条数 + 每条 (u32 排名起, u32 排名止, PM_RewardInfo)。

    实测 5 条：1-1 / 2-3 / 4-10 / 11-50 / 51-200（162 字节恰好解完）。
    """
    r = Reader(b)
    out = []
    for _ in range(r.u16()):
        lo, hi = r.u32(), r.u32()
        out.append({'rank_lo': lo, 'rank_hi': hi, 'reward': read_reward(r)})
    return {'ranks': out, 'rest': r.rest().hex()}


def parse_tower_shop(b):
    """23621 sc_rushTower_shop：u16 条数 + 每条 (u32 兑换id, PM_RewardInfo, u32 a, u32 b, u32 c)。

    ShopItem::Read 反汇编：ReadUINT32 → PM_RewardInfo::create → ReadUINT32×3。
    实测 3 条 / 136 字节恰好解完：a/b 像是价格与限购（(20,20)/(100,5)/(300,2)）。
    """
    r = Reader(b)
    out = []
    for _ in range(r.u16()):
        it = {'id': r.u32(), 'reward': read_reward(r), 'a': r.u32(), 'b': r.u32(), 'c': r.u32()}
        out.append(it)
    return {'items': out, 'rest': r.rest().hex()}


# ---------------------------------------------------------------- 钓鱼比赛 221xx
def parse_fishing_match_info(b):
    """22102 sc_fishingCompetition_info：28 字节，字段偏移来自 PM_FishingMatchManager getter。

    u8 state(0x28), u32 ts_start(0x2c), u32 ts_bite(0x30), u32 ts_timeout(0x34),
    u8 rod_level(0x3c), u8 rod_skin(0x3d), u32 target_id(0x40),
    u8 target_num(0x44), u8 target_total(0x45), u8 match_state(0x46),
    u32 match_ts(0x48), u16 rank(0x4c)
    """
    r = Reader(b)
    return {'state': r.u8(), 'ts_start': r.u32(), 'ts_bite': r.u32(), 'ts_timeout': r.u32(),
            'rod_level': r.u8(), 'rod_skin': r.u8(), 'target_id': r.u32(),
            'target_num': r.u8(), 'target_total': r.u8(), 'match_state': r.u8(),
            'match_ts': r.u32(), 'rank': r.u16(), 'rest': r.rest().hex()}


# ---------------------------------------------------------------- 精灵图鉴 232xx
def parse_gerbook_ger(b):
    """23214 sc_gerbook_ger：u8 + u32 + u16（头部 3 个字段，反汇编是 Skip 跳过的）+ u16 条数 + 条数×u8。"""
    r = Reader(b)
    out = {'a': r.u8(), 'b': r.u32(), 'c': r.u16()}
    out['list'] = [r.u8() for _ in range(r.u16())]
    out['rest'] = r.rest().hex()
    return out


def parse_gerbook_timelimit(b):
    """23222 sc_gerBook_timeLimitInfo：u32 + u32 + str（实测 10B：0 / 0 / 空串）。"""
    r = Reader(b)
    return {'a': r.u32(), 'b': r.u32(), 'text': r.str(), 'rest': r.rest().hex()}


def parse_gerbook_limit_reward(b):
    """23229 sc_gerBook_limitRankReward：u16 条数 + 条数×(u16, u16, PM_RewardInfo)。实测 2B = 0 条。"""
    r = Reader(b)
    out = []
    for _ in range(r.u16()):
        out.append({'a': r.u16(), 'b': r.u16(), 'reward': read_reward(r)})
    return {'items': out, 'rest': r.rest().hex()}


# ---------------------------------------------------------------- 晶体 213xx
def parse_crystal_info(b):
    """21306 cs_crystal_info 响应：u8 返回码, u64 精灵uid, u8 ?, u16 条数, 每条：
    u8 crystaltype(+24) / u8 crystalrank(+25) / u16 level(+26) / u64 level_exp(+32) / u64 rank_exp(+40)
    （偏移来自 PM_CrystalUnitData 的 getter；实测 132 字节 = 6 条 × 20B 刚好解完）。"""
    r = Reader(b)
    out = {'code': r.u8(), 'uid': r.u64(), 'flag': r.u8()}
    n = r.u16()
    items = []
    for _ in range(n):
        items.append({'crystal_type': r.u8(), 'rank': r.u8(), 'level': r.u16(),
                      'level_exp': r.u64(), 'rank_exp': r.u64()})
    out['items'] = items
    out['rest'] = r.rest().hex()
    return out


# ---------------------------------------------------------------- 资质 104xx（intelligence）
def parse_intelligence_preview(b):
    """10498 cs_ger_intelligence_up_preview 响应：u64 精灵uid + u16 数值（实测 10B）。"""
    r = Reader(b)
    return {'uid': r.u64(), 'value': r.u16(), 'rest': r.rest().hex()}


# ---------------------------------------------------------------- 无限进化 138xx
def _read_infinite_items(r):
    n = r.u16()
    items = []
    for _ in range(n):
        items.append({'attr': r.u8(), 'a': r.u64(), 'value': r.u64()})
    return items

def parse_infinite_info(b):
    """13812 sc_ger_infinite_info 响应：u64 精灵uid + u16 条数 + 每条 (u8 属性id, u64, u64 数值)。

    实测 180 字节 = 8 + 2 + 10×17：属性 2/3/14/15/16/16/12/20/61/62，数值 15000000/150000000/...。
    """
    r = Reader(b)
    uid = r.u64()
    items = _read_infinite_items(r)
    return {'uid': uid, 'items': items, 'rest': r.rest().hex()}

def parse_infinite_preview(b):
    """13816/13817 sc_ger_infinite_rankup_preview 响应：u64 精灵uid + u8 code + u16 条数 + 同 info 的条目。
    实测 181 字节（比 info 多 1 个 code 字节）。"""
    r = Reader(b)
    uid = r.u64()
    code = r.u8()
    items = _read_infinite_items(r)
    return {'uid': uid, 'code': code, 'items': items, 'rest': r.rest().hex()}


# ---------------------------------------------------------------- 天赋 146xx
def parse_talent_info(b):
    """14601 cs_talent_get_info 响应：u16 条数 + 条数×(u32 天赋id, u32 数值) + u16 + u32。

    实测 880B：109 条（id 12001 起连续），每条第二字段 0；尾部 u16=109 + u32=0。
    """
    r = Reader(b)
    n = r.u16()
    items = [{'id': r.u32(), 'value': r.u32()} for _ in range(n)]
    out = {'items': items}
    if not r.eof():
        out['tail_u16'] = r.u16()
    if not r.eof():
        out['tail_u32'] = r.u32()
    out['rest'] = r.rest().hex()
    return out


# ---------------------------------------------------------------- 协调训练 217xx（BalanceTrainer）
def _bt_reward_info(r):
    head = [r.u32() for _ in range(5)]
    n = r.u16()
    items = [{'a': r.u16(), 'b': r.u16(), 'c': r.u8(), 'd': r.u16()} for _ in range(n)]
    m = r.u16()
    gers = [(r.u16(), r.u16(), r.u16()) for _ in range(m)]
    return {'head': head, 'items': items, 'gers': gers}

def _bt_body_part(r):
    part = r.u32(); level = r.u32(); max_level = r.u32(); exp = r.u32(); value = r.u32()
    reward = _bt_reward_info(r)
    a = r.u8()
    b = r.u64()
    return {'part': part, 'level': level, 'max_level': max_level, 'exp': exp,
            'value': value, 'a': a, 'b': b, 'reward': reward}

def parse_balance_trainer_info(b):
    """21721 cs_balancetrainer_info 响应（协调训练）：u16 条数 + 条数 × PM_BT_BalanceGer::Read。

    BalanceGer::Read = u32 精灵id + u32 + u16 部位数 + 部位数 × PM_BT_BodyPart::Read
    BodyPart::Read  = 5×u32(部位/等级/上限/经验/数值) + PM_RewardInfo::Read + u8 + u64
    RewardInfo::Read = 5×u32 + u16 n + n×(u16,u16,u8,u16 TK_ItemView::Read) + u16 m + m×(u16,u16,u16 TK_GerView::Read)
    实测 15677 字节完全解完：57 个精灵 × 5 个部位。
    """
    r = Reader(b)
    n = r.u16()
    gers = []
    for _ in range(n):
        gid = r.u32(); flag = r.u32(); m = r.u16()
        gers.append({'ger_id': gid, 'flag': flag, 'parts': [_bt_body_part(r) for _ in range(m)]})
    return {'gers': gers, 'rest': r.rest().hex()}


def parse_box_shop_draw(b):
    """12003 cs_box_shop(商店id, draw_type) → 12004：u8 返回码 + [成功时] u16 条数 + 条数×(u8 类型, u32)。

    u32 = (物品id << 16) | 数量（TK_ShopManager::sc_box_shop：high16 存 u16 物品id、low16 存数量）。
    实测：商店 24001（精灵池）draw_type=2（钻石十连）→ 53B：码 1 + 10 × (07, 4090<<16|1) 等。
    """
    r = Reader(b)
    code = r.u8()
    out = {'code': code, 'items': []}
    if len(b) > 1:
        n = r.u16()
        for _ in range(n):
            kind = r.u8()
            v = r.u32()
            out['items'].append({'kind': kind, 'id': v >> 16, 'count': v & 0xffff})
    out['rest'] = r.rest().hex()
    return out


# ---------------------------------------------------------------- 暗金特训 235xx（SpecialTraining）
def _st_rtv(r):
    t = r.u8()
    v = r.u32()
    return {'type': t, 'id': v >> 16, 'count': v & 0xffff}

def parse_special_training_info(b):
    """23502 cs_special_training_info 响应（暗金特训）：u64 精灵uid + u16 房间数 + 房间列表 + 3×u32。

    房间（PM_SpecialTrainingRoom::Read）= u8 训练营(11/12/21/31/32/41/42) + u16 条数 +
      条数 × PM_SpecialTrainingMaster::Read + u16 buff数 + buff数 × (u32, u32) + u32 + u32 + u8
    Master::Read = u32 + u32 + u8 + u16 n1 + n1×(u8 type + u32 物品id<<16|数量) + u16 n2 + n2×同 + u8
    实测 708B 完全解完：7 个训练营（11,12,21,31,32,41,42）× 6 条 Master，tail=[0, 0, 0x6b2bad90]。
    """
    r = Reader(b)
    uid = r.u64()
    n = r.u16()
    rooms = []
    for _ in range(n):
        camp = r.u8()
        nm = r.u16()
        masters = []
        for _ in range(nm):
            a = r.u32(); gid = r.u32(); c = r.u8()
            n1 = r.u16()
            l1 = [_st_rtv(r) for _ in range(n1)]
            n2 = r.u16()
            l2 = [_st_rtv(r) for _ in range(n2)]
            d = r.u8()
            masters.append({'id': a, 'ger_id': gid, 'level': c,
                            'materials': l1, 'rewards': l2, 'flag': d})
        nb = r.u16()
        buffs = [(r.u32(), r.u32()) for _ in range(nb)]
        x = r.u32(); y = r.u32(); z = r.u8()
        rooms.append({'camp': camp, 'masters': masters, 'buffs': buffs, 'x': x, 'y': y, 'z': z})
    tail = [r.u32(), r.u32(), r.u32()]
    return {'uid': uid, 'rooms': rooms, 'tail': tail, 'rest': r.rest().hex()}
