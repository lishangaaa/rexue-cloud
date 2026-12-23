"""卡洛斯（megawar）战场推送解析 —— 14817 / 14828 / 14821 / 14858 / 14859 等。

字段来自 libgame.so 反汇编（2026-12-23）：
  PM_Carlos_Player（getter 偏移）：RoleID 128 / ServerID 132 / StartPosX/Y 136/138 / EndPosX/Y 140/142 /
    Fly 144 / Type 145 / TargetID 146 / Blood 147 / BulletBlood 148 / RebornSec 152 / StartSec 156 /
    Level 160 / Power 168(u128) / Speed 184(float)
    updatePart：u16×4(坐标×10), u8×4(fly,type,target,blood), u32 rebornSec, str 名字, u32 startSec,
                u128 power, u16 level, u16 speed, u16 n + n×(u32,u32)
  PM_Carlos_Mine：TargID 24 / Owner 25 / AttackerNum 26 / DefenderNum 27 / Gas 28 / NowGas 32 /
    AGas 36 / DGas 40 / OwnSec 44 / PosX 48 / PosY 50
    update：4×u8(targ,owner,attacker,defender) + u32×5(gas,nowgas,agas,dgas,ownsec) + u16×2(pos)
    updatePart：3×u8(owner,attacker,defender) + 同样 u32×5 + u16×2
  PM_Carlos_Bomb：OwnerType 32 / RoleID 36 / ServerID 40 / BombSkillPos 44 / StartPosX/Y 46/48 /
    StartSec 52 / EndSec 56 / TargetRoleID 60 / TargetServerID 64 / Speed 72
    update：u32 serverID, u32 roleID, u8 skillPos, u16 startX, u16 startY, u32 startSec, u32 endSec,
            u32 targetServerID, u32 targetRoleID, u8 ownerType
  PM_Carlos_BaseSkill：UseTime 24 / SkillID 28 / SkillPos 30 / SkillCDTime 32
    update：u8 pos, u16 id, u32 useTime, u16 cd
  14817 war_update：u16 n + n×(u32 roleID, u32 serverID, Player::updatePart)
  14828 update   ：u16 n + n×(u32 roleID, u32 serverID, Player::updatePart) + u16 m + m×(u8 mineId, Mine…)
  14821 self     ：Player::update（u32 roleID,u32 serverID + updatePart）+ u16 n + n×BaseSkill
  14858 bomb_invalid：u16 n + n×(u32 serverID, u32 roleID, u8 skillPos)
  14859 bomb_new ：Bomb::update
"""
from .serbuffer import Reader


def _u128(r):
    return int.from_bytes(r.raw(16), 'big')


def read_player_part(r):
    """PM_Carlos_Player::updatePart（不含 roleID/serverID）。坐标与速度都是 ×10 的整数。"""
    p = {'start_x': r.u16(), 'start_y': r.u16(), 'end_x': r.u16(), 'end_y': r.u16(),
         'fly': r.u8(), 'type': r.u8(), 'target': r.u8(), 'blood': r.u8(),
         'reborn_sec': r.u32(), 'name': r.str(), 'start_sec': r.u32(),
         'power': _u128(r), 'level': r.u16(), 'speed': r.u16()}
    n = r.u16()
    p['buffs'] = [(r.u32(), r.u32()) for _ in range(n)]
    return p


def read_player_full(r):
    """PM_Carlos_Player::update：u32 roleID, u32 serverID + updatePart。"""
    p = {'role_id': r.u32(), 'server_id': r.u32()}
    p.update(read_player_part(r))
    return p


def read_mine_part(r):
    """Mine::updatePart：3×u8(上阵人数) + 5×u32(资源) + 2×u16(坐标)。"""
    m = {'owner': r.u8(), 'attacker': r.u8(), 'defender': r.u8(),
         'gas': r.u32(), 'now_gas': r.u32(), 'a_gas': r.u32(), 'd_gas': r.u32(),
         'own_sec': r.u32(), 'pos_x': r.u16(), 'pos_y': r.u16()}
    return m


def read_mine_full(r):
    """Mine::update：4×u8(targ, owner, attacker, defender) + 5×u32 + 2×u16。"""
    targ = r.u8()
    m = read_mine_part(r)
    m['targ'] = targ
    return m


def read_bomb(r):
    """PM_Carlos_Bomb::update。"""
    b = {'server_id': r.u32(), 'role_id': r.u32(), 'skill_pos': r.u8(),
         'start_x': r.u16(), 'start_y': r.u16(), 'start_sec': r.u32(), 'end_sec': r.u32(),
         'target_server': r.u32(), 'target_role': r.u32(), 'owner_type': r.u8()}
    return b


def read_skill(r):
    """PM_Carlos_BaseSkill::update。"""
    return {'pos': r.u8(), 'skill_id': r.u16(), 'use_time': r.u32(), 'cd': r.u16()}


def parse_war_update(body):
    """14817 sc_carlos_war_update → 玩家列表（每人带 role_id/server_id）。"""
    r = Reader(body)
    n = r.u16()
    players = []
    for _ in range(n):
        p = {'role_id': r.u32(), 'server_id': r.u32()}
        p.update(read_player_part(r))
        players.append(p)
    return {'players': players, 'rest': r.rest().hex()}


def _parse_mine_list(r, m):
    """14828 的矿点列表：u8 矿点号 + 已有矿 updatePart(27B) / 新矿 update(28B，多 1 个 targ)。

    服务端 sc_carlos_update 里：getMineByEa(矿点号) 命中 → updatePart，否则 create → update。
    从字节数反推有几个是新矿：L = 28*m + k（k 个 new）。
    """
    import itertools
    total = len(r.b) - r.i
    k = total - 28 * m
    if k < 0 or k > m:
        raise ValueError('矿点数量 %d 与剩余 %d 字节对不上' % (m, total))
    for upd in itertools.combinations(range(m), k):
        r2 = Reader(r.b[r.i:])
        out = []
        ok = True
        for i in range(m):
            try:
                mid = r2.u8()
                targ = r2.u8() if i in upd else None
                mm = {'id': mid, 'targ': targ, 'owner': r2.u8(), 'attacker': r2.u8(),
                      'defender': r2.u8(), 'gas': r2.u32(), 'now_gas': r2.u32(),
                      'a_gas': r2.u32(), 'd_gas': r2.u32(), 'own_sec': r2.u32(),
                      'pos_x': r2.u16(), 'pos_y': r2.u16()}
            except Exception:
                ok = False
                break
            # 合理性检查：人数/归属都是小整数
            if mm['owner'] > 50 or mm['attacker'] > 50 or mm['defender'] > 50:
                ok = False
                break
            out.append(mm)
        if ok and r2.eof():
            r.i += total
            return out
    raise ValueError('矿点列表无法解析（m=%d, 剩余 %d 字节）' % (m, total))

def parse_update(body):
    """14828 sc_carlos_update → 玩家列表 + 矿点更新（矿点：已有矿 updatePart、新矿 update）。"""
    r = Reader(body)
    n = r.u16()
    players = []
    for _ in range(n):
        p = {'role_id': r.u32(), 'server_id': r.u32()}
        p.update(read_player_part(r))
        players.append(p)
    mines = []
    m = r.u16()
    if m:
        mines = _parse_mine_list(r, m)
    return {'players': players, 'mines': mines, 'rest': r.rest().hex()}

def parse_war_base_info(body):
    """14816 sc_carlos_war_base_info → 战场基础状态（进场/重进时服务端发的全量）。

    反汇编 PM_KarosManager::sc_carlos_war_base_info：u8 返回码, u32 时间, u16×4 坐标,
    u16 m + m×Mine::update(无矿点号，首个 u8 是 targ = 矿点号), u16 n + n×Player::update,
    u16 b + b×Bomb::update。
    """
    r = Reader(body)
    code = r.u8()
    out = {'code': code, 'mines': [], 'players': [], 'bombs': [], 'rest': ''}
    if code != 0 and code != 1:
        out['rest'] = r.rest().hex()
        return out
    try:
        out['time'] = r.u32()
        out['coords'] = [r.u16() for _ in range(4)]
        m = r.u16()
        for _ in range(m):
            mine = read_mine_full(r)   # 4×u8 + 5×u32 + 2×u16，第一个 u8 就是矿点号(targ)
            mine['id'] = mine['targ']
            out['mines'].append(mine)
        n = r.u16()
        for _ in range(n):
            out['players'].append(read_player_full(r))
        b = r.u16()
        for _ in range(b):
            out['bombs'].append(read_bomb(r))
    except Exception:
        pass
    out['rest'] = r.rest().hex()
    return out

def parse_kill_notice(body):
    """14810 推送（17B）：u32 roleA, u32 serverA, u32 roleB, u32 serverB, u8 结果。

    文案表 14801 里有一组「%s向%s发起了进攻，获胜了/但失败了」「%s被%s偷袭了…」，应该是这条播报。
    """
    r = Reader(body)
    out = {'role_a': r.u32(), 'server_a': r.u32(), 'role_b': r.u32(), 'server_b': r.u32()}
    out['flag'] = r.u8() if not r.eof() else 0
    out['rest'] = r.rest().hex()
    return out


def parse_self(body):
    """14821 sc_carlos_self → 下面自己（Player::update）+ 技能列表。"""
    r = Reader(body)
    me = read_player_full(r)
    n = r.u16()
    me['skills'] = [read_skill(r) for _ in range(n)]
    me['rest'] = r.rest().hex()
    return me


def parse_bomb_new(body):
    """14859 sc_carlos_bomb_new → 一枚导弹（分两段看：前面是 Bomb，后面是速度等）。"""
    r = Reader(body)
    b = read_bomb(r)
    b['rest'] = r.rest().hex()
    return b


def parse_bomb_invalid(body):
    """14858 sc_carlos_bomb_invalid → 失效导弹列表 (server_id, role_id, skill_pos)。"""
    r = Reader(body)
    n = r.u16()
    out = []
    for _ in range(n):
        out.append({'server_id': r.u32(), 'role_id': r.u32(), 'skill_pos': r.u8()})
    return out


def parse_move(body):
    """14823 sc_carlos_move → u8 返回码（0 成功）。"""
    if not body:
        return {'code': None}
    return {'code': body[0]}
