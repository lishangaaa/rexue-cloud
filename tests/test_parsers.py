#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""解析层单元测试（不连服务器）：result_text / is_ok / parse_bag / autodec.decode。

跑法: python3 tests/test_parsers.py
"""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core import karos_battle as kb
from core.serbuffer import Writer
from core.parsers import (result_text, is_ok, parse_bag, parse_family_list,
                          parse_bless_info, parse_bless_up, parse_mini_info, parse_box_shop_dtl,
                          parse_tower_time, parse_tower_rank_reward, parse_tower_shop, parse_fishing_match_info,
                          parse_gerbook_ger, parse_gerbook_timelimit, parse_gerbook_limit_reward,
                          parse_crystal_info, parse_intelligence_preview, parse_infinite_info, parse_infinite_preview,
                          parse_talent_info, parse_balance_trainer_info, parse_box_shop_draw, parse_special_training_info,
                          parse_dimension_info, parse_dimension_main, parse_temple_info,
                          parse_temple_slots, parse_camp_tents, parse_camp_lands,
                          parse_ancient_refresh, parse_soul_attrs,
                          parse_magic_time, parse_magic_short, parse_magic_info,
                          parse_galactica_info, parse_doublematch_roleinfo,
                          parse_fishing_info, parse_fishing_creel, parse_shop_buy_num,
                          parse_notice, parse_notice2)
from core import autodec


def main():
    ok = True

    def check(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print('FAIL', msg)
        else:
            print('ok  ', msg)

    # ---- is_ok / result_text ----
    check(is_ok(16904, 1) is True, '16904 码 1 成功')
    check(is_ok(11949, 2) is False, '11949 码 2 失败')
    check(is_ok(14801, 0) is True, '14801 码 0 成功（手工表）')
    check(is_ok(21211, 2) is True, '21211 码 2 成功（手工表）')
    check(is_ok(23907, 0) is True and is_ok(23907, 1) is False, '23907 码 0 成功（自动推断）')
    check(result_text(11949, 2) == '已签过到', '11949 码 2 文案')
    check(result_text(16904, 1) == '成功', '16904 码 1 文案')
    t = result_text(21803, 1)
    check('抛竿失败' in t and '%d' not in t and '1' in t, '21803 码 1 文案带码值: ' + repr(t))

    # ---- parse_bag ----
    def bag_bytes():
        w = bytearray()
        w += struct.pack('>H', 1) + struct.pack('>H', 1) + struct.pack('>H', 2)  # total/table/count
        for i, (iid, cnt) in enumerate([(5501, 1), (20002, 2667)]):
            w += struct.pack('>Q', 0x1122334400000000 + i)
            w += struct.pack('>H', iid) + struct.pack('>H', 0) + struct.pack('>B', 0)
            w += struct.pack('>I', cnt) + struct.pack('>I', 0) + struct.pack('>I', 0)
            w += struct.pack('>BBB', 0, 0, 0) + struct.pack('>H', 0)
            w += struct.pack('>H', 1) + struct.pack('>BBI', 0, 17, 20000)  # 1 个属性
            w += struct.pack('>H', 0)                                     # 命格 0
            w += struct.pack('>H', 0) + struct.pack('>H', 0) + struct.pack('>Q', 0)
        return bytes(w)

    d = parse_bag(bag_bytes())
    check(len(d['items']) == 2, 'parse_bag 解出 2 条')
    check(d['items'][0]['id'] == 5501 and d['items'][1]['count'] == 2667, 'parse_bag id/count')
    check(d['items'][0]['attrs'] == [(0, 17, 20000)], 'parse_bag 属性')

    # ---- autodec.decode ----
    body = struct.pack('>H', 5) + b'\x01' + struct.pack('>I', 7)
    fields, used = autodec.decode(body, ['u16', 'u8', 'u32'])
    check(fields == [('u16', 5), ('u8', 1), ('u32', 7)] and used == 7, 'autodec.decode 顺序解')
    fields2, used2 = autodec.decode(b'\x01', ['u32'])
    check(fields2 == [] and used2 == 0, 'autodec.decode 读不够时停下')

    # ---- parse_family_list ----
    def fam_bytes():
        w = bytearray(b'\x00\x00' + struct.pack('>H', 1))
        w += struct.pack('>I', 100074)
        for txt in ('记得开心1点', '幻想与现实'):
            b = txt.encode(); w += struct.pack('>H', len(b)) + b
        w += struct.pack('>H', 84) + struct.pack('>H', 8) + struct.pack('>I', 1)
        b = '公告'.encode(); w += struct.pack('>H', len(b)) + b
        w += struct.pack('>B', 1) + struct.pack('>I', 0) + struct.pack('>I', 0)
        b = '会长'.encode(); w += struct.pack('>H', len(b)) + b
        w += struct.pack('>16s', b'\x00' * 16) + struct.pack('>I', 0) + struct.pack('>I', 0) + struct.pack('>H', 0)
        return bytes(w)
    fl = parse_family_list(fam_bytes())
    check(len(fl) == 1 and fl[0]['id'] == 100074 and fl[0]['name'] == '记得开心1点'
          and fl[0]['rank'] == 1, 'parse_family_list 1 条')


    # ---- 新模块解析器（2026-12-23 真机采样，字节数刚好解完）----
    S_dim_info = bytes.fromhex(
        '026b2b2b206b2bd3df0100')
    S_dim_main = bytes.fromhex(
        '0002000007e40000001e000000000000000000000000000000000000000000000000010000000a00000000000000000300030a141e0001')
    S_camp_tents = bytes.fromhex(
        '000352dc000052dd000052de0000')
    S_camp_lands = bytes.fromhex(
        '000186a10003010000000000000000000000000000000002000000000000000000000000000000000300000000000000000000000000000000')
    S_ancient_refresh = bytes.fromhex(
        '00145bcf015be2015bd6015bda015c4a015be3015be7015bde015bd3015bdc015bd9015c38015bdd015be1015c3d015bd7015c33015c46015bd4015bd50101')
    S_temple_info = bytes.fromhex(
        '0004007800000000000000000000000000000000000000000001866b00010000010000010177000000000000000000000000000000000000000000000001520200010000140000010a8c00000000000000000000000000000000000000000000000181660001000001000001010e00000000000000000000000000000000000000000000000140ed000100000100000105dc00040000000000000000000000000000000000000000000000019c4e00010000010000010a8c000000000000000000000000000000000000000000000001a0320001000001000001021c0000000000000000000000000000000000000000000000019c4500010000010000010a8c0000000000000000000000000000000000000000000000019c5a00010000010000010a8c000006540754085409540b540c540d000201640100000000000000000000000000000000000000000000000100000001b7a27ffffd7801640200000000000000000000000000000000000000000000000100000001b86a7ffffd7800007ffffd78')
    S_temple_slots = bytes.fromhex(
        '000200040000000000000000000000000000000000000000000000010ee100010000010000010a8c0000000000000000000000000000000000000000000000019c6a00010000010000010a8c0000000000000000000000000000000000000000000000010ee900010000010000010a8c000000000000000000000000000000000000000000000001a03900010000010000010546')
    S_soul_attrs = bytes.fromhex(
        '0100000000012345670018000e0000a579000f00001a4800100000038400110000176d000600000a9f0007000003e300080000077000090000030c0004000000c8000a0000393a000b00004394000c000009af000d00000334001c00000b24003d000003840029000004380031003cbae00032003cbae000330000b57200340000b572003900000438003a00000438003b00004650003c00004650')
    di = parse_dimension_info(S_dim_info)
    check(di['start_time'] == 0x6b2b2b20 and di['select_star'] == 1, 'parse_dimension_info 11 字节')
    dm = parse_dimension_main(S_dim_main)
    check(dm['dungeon_id'] == 2 and dm['monster_id'] == 2020 and dm['reward_dungeon_id'] == 30
          and dm['fight_count'] == 3 and dm['star_list'] == [10, 20, 30]
          and dm['last_dungeon_id'] == 1 and dm['dimension_power'] == 10
          and dm['rest'] == '', 'parse_dimension_main 55 字节解完')
    ti = parse_temple_info(S_temple_info)
    check(len(ti['groups']) == 2 and len(ti['groups'][0]) == 4
          and ti['groups'][0][0]['id'] == 120 and ti['groups'][0][0]['num'] == 375
          and ti['tags'] == [21511, 21512, 21513, 21515, 21516, 21517]
          and len(ti['up_items']) == 2 and ti['rest'] == '', 'parse_temple_info 389 字节解完')
    ts = parse_temple_slots(S_temple_slots)
    check(ts['code'] == 0 and ts['group'] == 2 and len(ts['slots']) == 4
          and ts['slots'][0]['reward']['items'][0]['id'] == 3809
          and ts['slots'][0]['num'] == 2700 and ts['rest'] == '',
          'parse_temple_slots 148 字节解完')
    ct = parse_camp_tents(S_camp_tents)
    check([t['tent_id'] for t in ct] == [21212, 21213, 21214], 'parse_camp_tents 3 个帐篷')
    cl = parse_camp_lands(S_camp_lands)
    check(cl['owner'] == 100001 and len(cl['lands']) == 3 and cl['rest'] == '',
          'parse_camp_lands 57 字节解完')
    ar = parse_ancient_refresh(S_ancient_refresh)
    check(len(ar['rows']) == 20 and ar['rows'][0]['id'] == 23503 and ar['rest'] == '',
          'parse_ancient_refresh 63 字节解完')
    sa = parse_soul_attrs(S_soul_attrs, has_uid=True)
    check(sa['code'] == 1 and len(sa['attrs']) == 24 and sa['rest'] == '',
          'parse_soul_attrs 155 字节解完')

    S_magic_time = bytes.fromhex('6955b9007ffea06f7ffff1ef')
    S_magic_short = bytes.fromhex('000000000000409200000000000249f00000')
    S_magic_info = bytes.fromhex('0100000000000027100000000000000000409200000000000249f0')
    S_galactica_info = bytes.fromhex('000700020001001400030000003200000064000000c8000001f40000000000')
    S_dm_roleinfo = bytes.fromhex('0101000500000000000000140000003c6b367c00000000000000000a000000000000000001000500000000')
    S_fishing_info = bytes.fromhex('0101000000000e006b2b69506b2b69766b2b698000010014003200000000')
    S_fishing_creel = bytes.fromhex('000000000000')

    # ---- 魔法熔炉 / 卡拉狄加（2026-12-23 真机采样）----
    mt = parse_magic_time(S_magic_time)
    check(mt['start_time'] == 1767225600 and mt['end_time'] == 0x7ffea06f, 'parse_magic_time 12 字节')
    ms = parse_magic_short(S_magic_short)
    check(ms['progress_cur'] == 16530 and ms['progress_max'] == 150000
          and ms['box_count'] == 0, 'parse_magic_short 18 字节')
    mi = parse_magic_info(S_magic_info)
    check(mi['box_level'] == 1 and mi['box_max_exp'] == 10000 and mi['progress_cur'] == 16530
          and mi['progress_max'] == 150000, 'parse_magic_info 27 字节')
    gi = parse_galactica_info(S_galactica_info)
    check(gi['times'] == 7 and gi['cur_times'] == 2 and gi['buy_left'] == 1
          and gi['plane_level'] == 20 and gi['list'] == [50, 100, 200]
          and gi['win_gas'] == 500 and gi['rest'] == '', 'parse_galactica_info 31 字节')
    dm = parse_doublematch_roleinfo(S_dm_roleinfo)
    check(dm['code'] == 1 and dm['can_battle_time'] == 20 and dm['next_buy_cost'] == 60
          and dm['season_time'] == 0x6b367c00 and dm['max_time'] == 10 and dm['rest'] == '',
          'parse_doublematch_roleinfo 43 字节')
    fi = parse_fishing_info(S_fishing_info)
    check(fi['pool_id'] == 1 and fi['fish_level'] == 1 and fi['left_count'] == 14
          and fi['state'] == 0 and fi['ts_start'] == 0x6b2b6950 and fi['ts_bite'] == 0x6b2b6976
          and fi['ts_timeout'] == 0x6b2b6980 and fi['buy_consume'] == 50
          and fi['left_buy_count'] == 20 and fi['rod_levels'] == [] and fi['rest'] == '',
          'parse_fishing_info 30 字节')
    fc = parse_fishing_creel(S_fishing_creel)
    check(fc['items'] == [] and fc['exp_add'] == 0 and fc['rest'] == '', 'parse_fishing_creel 6 字节')
    t_ = '测试'.encode()
    c_ = '好'.encode()
    n2 = parse_notice2(b'\x00\x01' + b'\x00\x00\x00\x01' + len(t_).to_bytes(2, 'big') + t_
                       + len(c_).to_bytes(2, 'big') + c_)
    check(len(n2) == 1 and n2[0]['id'] == 1 and n2[0]['title'] == '测试' and n2[0]['content'] == '好',
          'parse_notice2 1 条')
    t2 = '概'.encode(); c2 = '告'.encode(); j = b'[]'
    n1 = parse_notice(b'\x00\x01' + b'\x00\x00\x00\x02' + b'\x00\x01'
                      + b'\x00\x00\x00\x01' + len(t2).to_bytes(2, 'big') + t2
                      + len(c2).to_bytes(2, 'big') + c2 + len(j).to_bytes(2, 'big') + j)
    check(n1['items'][0]['title'] == '概' and n1['items'][0]['content'] == '告'
          and n1['json_text'] == '[]' and n1['rest'] == '', 'parse_notice 1 条 + 尾部 JSON')
    shop = parse_shop_buy_num(bytes.fromhex('0002' '1000270f0075ffff01' '1a0a18f60001000100'))
    check(len(shop) == 2 and shop[0] == {'shop': 4096, 'goods': 9999, 'bought': 117,
                                         'limit': 65535, 'flag': 1}
          and shop[1]['shop'] == 6666 and shop[1]['limit'] == 1,
          'parse_shop_buy_num 2 条')


    # ---- 卡洛斯战场推送（自造包，校验字段顺序与 core/karos_battle.py 一致）----
    def _player_part(w):
        w.u16(100); w.u16(200); w.u16(110); w.u16(210)
        w.u8(1); w.u8(2); w.u8(3); w.u8(90)
        w.u32(5); w.str('示例'); w.u32(1234); w.raw(b'\x00' * 16); w.u16(20); w.u16(55)
        w.u16(1); w.u32(11); w.u32(22)
    wp = Writer(); _player_part(wp)
    body = Writer().u16(1).u32(100001).u32(1).raw(wp.build()).build()
    d = kb.parse_war_update(body)
    pl = d['players'][0]
    check(len(d['players']) == 1 and pl['role_id'] == 100001 and pl['server_id'] == 1
          and pl['blood'] == 90 and pl['level'] == 20 and pl['name'] == '示例'
          and pl['buffs'] == [(11, 22)] and d['rest'] == '', 'parse_war_update 1 名玩家')
    # 14828 已有矿：u8 矿点号 + updatePart（3×u8 + 5×u32 + 2×u16）
    wm = Writer().u8(7).u8(1).u8(0).u8(0).u32(1000).u32(500).u32(10).u32(20).u32(30).u16(3).u16(4)
    body2 = Writer().u16(0).u16(1).raw(wm.build()).build()
    d2 = kb.parse_update(body2)
    check(len(d2['players']) == 0 and d2['mines'][0]['id'] == 7 and d2['mines'][0]['owner'] == 1
          and d2['mines'][0]['gas'] == 1000 and d2['mines'][0]['pos_x'] == 3
          and d2['rest'] == '', 'parse_update 矿点（updatePart）')
    # 14828 新矿：u8 矿点号 + update（4×u8 多一个 targ）
    wnew = Writer().u8(8).u8(9).u8(1).u8(0).u8(0).u32(1000).u32(500).u32(10).u32(20).u32(30).u16(3).u16(4)
    dnew = kb.parse_update(Writer().u16(0).u16(1).raw(wnew.build()).build())
    check(dnew['mines'][0]['id'] == 8 and dnew['mines'][0]['targ'] == 9 and dnew['mines'][0]['gas'] == 1000,
          'parse_update 矿点（新矿 update）')
    # 14816 战场基础信息：u8 码 + u32 时间 + 4×u16 坐标 + 矿点 + 玩家 + 导弹
    wbase = Writer().u8(1).u32(1798012218).u16(5480).u16(1300).u16(2200).u16(12700)
    wbase.u16(1).u8(1).u8(0).u8(0).u8(0).u32(2500).u32(0).u32(0).u32(0).u32(0).u16(1550).u16(3400)
    wbase.u16(1).u32(100001).u32(1).raw(wp.build())
    wbase.u16(0)
    db = kb.parse_war_base_info(wbase.build())
    check(db['code'] == 1 and len(db['mines']) == 1 and db['mines'][0]['id'] == 1
          and db['mines'][0]['gas'] == 2500 and db['mines'][0]['pos_x'] == 1550
          and len(db['players']) == 1 and db['players'][0]['role_id'] == 100001 and db['rest'] == '',
          'parse_war_base_info 基础信息')
    kn = kb.parse_kill_notice(Writer().u32(41393).u32(2).u32(74025).u32(3).u8(1).build())
    check(kn['role_a'] == 41393 and kn['server_b'] == 3 and kn['flag'] == 1 and kn['rest'] == '',
          'parse_kill_notice 战斗播报')
    wself = Writer().u32(100001).u32(1); _player_part(wself)
    wself.u16(2); wself.u8(1).u16(9001).u32(5).u16(3); wself.u8(2).u16(9002).u32(6).u16(4)
    me = kb.parse_self(wself.build())
    check(me['role_id'] == 100001 and len(me['skills']) == 2 and me['skills'][1]['skill_id'] == 9002
          and me['rest'] == '', 'parse_self 自己+技能')
    wb = Writer().u32(1).u32(100001).u8(2).u16(50).u16(60).u32(100).u32(110).u32(2).u32(99).u8(1)
    b = kb.parse_bomb_new(wb.build())
    check(b['role_id'] == 100001 and b['target_role'] == 99 and b['owner_type'] == 1 and b['rest'] == '',
          'parse_bomb_new 导弹')
    bi = kb.parse_bomb_invalid(Writer().u16(1).u32(1).u32(100001).u8(3).build())
    check(len(bi) == 1 and bi[0]['skill_pos'] == 3, 'parse_bomb_invalid 1 枚')

    # ---- 秘闻 / 迷你伙伴 / 召唤商店（2026-12-23 真机采样）----
    d = parse_bless_info(bytes.fromhex('000400000000000000000008000000000000000000000000000000000000'))
    check(d['skill_levels'] == [0, 0, 0, 0] and d['totem_levels'] == [0] * 8 and d['cur'] == 0
          and d['rest'] == '', 'parse_bless_info 24001（4 项+8 项+1 值）')
    d = parse_bless_up(Writer().u8(0).u8(2).u16(5).build())
    check(d['code'] == 0 and d['index'] == 2 and d['value'] == 5 and d['rest'] == '',
          'parse_bless_up 24003/24005')
    d = parse_mini_info(bytes.fromhex('0000000000000000010000000000000000000100000000'))
    check(d['uid'] == 0 and d['idx'] == 1 and d['u64'] == 0 and d['u16a'] == 1
          and d['u16b'] == 0 and d['u16c'] == 0 and d['rest'] == '', 'parse_mini_info 23316')
    d = parse_box_shop_dtl(bytes.fromhex('00000000000000000000000000000000000000006b0b9a7000000000000000006b0ec512'))
    check(len(d['shops']) == 3 and d['shops'][1][2] == 0x6b0b9a70 and d['shops'][2][2] == 0x6b0ec512
          and d['shops'][0] == [0, 0, 0] and d['rest'] == '', 'parse_box_shop_dtl 12021')

    # ---- 无尽塔 236xx（2026-12-23 真机采样）----
    d = parse_tower_time(bytes.fromhex('6b2b0f006b2bf0006b2bf000'))
    check(d['start_time'] == 0x6b2b0f00 and d['end_time'] == 0x6b2bf000, 'parse_tower_time 23602')
    h = '0005000000010000000100004e2000000000000000000000012c0000000000000000000000020000000300003a980000000000000000000000c80000000000000000000000040000000a0000271000000000000000000000007800000000000000000000000b000000320000177000000000000000000000003c000000000000000000000033000000c800000bb800000000000000000000001e0000000000000000'
    d = parse_tower_rank_reward(bytes.fromhex(h))
    check(len(d['ranks']) == 5 and d['ranks'][0]['rank_lo'] == 1 and d['ranks'][0]['rank_hi'] == 1
          and d['ranks'][4]['rank_lo'] == 51 and d['ranks'][4]['rank_hi'] == 200
          and d['ranks'][0]['reward']['head'][0] == 20000, 'parse_tower_rank_reward 23610（5 档）')
    d = parse_tower_shop(bytes.fromhex('000300000001000000000000000000000000000000000000000000014e4c00010000050000000000140000001400000000000000020000000000000000000000000000000000000000000152b500010000010000000000640000000500000000000000030000000000000000000000000000003200000000000000000000012c0000000200000000'))
    check(len(d['items']) == 3 and d['items'][0]['id'] == 1 and d['items'][0]['reward']['items'][0]['id'] == 20044
          and d['items'][0]['a'] == 20 and d['items'][1]['a'] == 100 and d['items'][2]['a'] == 300
          and d['rest'] == '', 'parse_tower_shop 23621')

    # ---- 钓鱼比赛 22102（2026-12-23 真机采样）----
    d = parse_fishing_match_info(bytes.fromhex('00000000000000000000000000000000008124000a036b3071200000'))
    check(d['state'] == 0 and d['target_id'] == 33060 and d['target_num'] == 0 and d['target_total'] == 10
          and d['match_state'] == 3 and d['match_ts'] == 1798336800 and d['rank'] == 0
          and d['rest'] == '', 'parse_fishing_match_info 22102')
    check(is_ok(22103, 0) and not is_ok(22103, 1), '22103 成功码 0')

    # ---- 精灵图鉴 232xx（2026-12-23 真机采样）----
    d = parse_gerbook_ger(bytes.fromhex('010000000000000000'))
    check(d['a'] == 1 and d['b'] == 0 and d['c'] == 0 and d['list'] == [] and d['rest'] == '',
          'parse_gerbook_ger 23214')
    d = parse_gerbook_timelimit(bytes.fromhex('00000000000000000000'))
    check(d['a'] == 0 and d['b'] == 0 and d['text'] == '' and d['rest'] == '', 'parse_gerbook_timelimit 23222')
    d = parse_gerbook_limit_reward(bytes.fromhex('0000'))
    check(d['items'] == [] and d['rest'] == '', 'parse_gerbook_limit_reward 23229')

    # ---- 晶体 / 资质 / 无限进化（2026-12-23 真机采样）----
    d = parse_crystal_info(bytes.fromhex('010000000001234567020006010100010000000000000000000000000000000002010001000000000000000000000000000000000301000100000000000000000000000000000000040100010000000000000000000000000000000005010001000000000000000000000000000000000601000100000000000000000000000000000000'))
    check(d['code'] == 1 and d['uid'] == 0x1234567 and len(d['items']) == 6
          and d['items'][0]['crystal_type'] == 1 and d['items'][5]['crystal_type'] == 6
          and d['items'][0]['level'] == 1 and d['rest'] == '', 'parse_crystal_info 21307（6 条）')
    d = parse_intelligence_preview(bytes.fromhex('00000000012345670000'))
    check(d['uid'] == 0x1234567 and d['value'] == 0 and d['rest'] == '', 'parse_intelligence_preview 10499')
    # 13812 info（180B）与 13817 preview（181B）
    d = parse_infinite_info(bytes.fromhex('0000000001234567000a0200000000000000000000000000e4e1c00300000000000000000000000008f0d1800e000000000000000000000000000493e00f000000000000000000000000000493e010000000000000000000000000000493e011000000000000000000000000000493e01c000000000000000000000000000075301400000000000000000000000000e4e1c03d000000000000000000000000000027103e00000000000000000000000000002710'))
    check(d['uid'] == 0x1234567 and len(d['items']) == 10 and d['items'][0] == {'attr': 2, 'a': 0, 'value': 15000000}
          and d['items'][9]['attr'] == 62 and d['rest'] == '', 'parse_infinite_info 13812')
    d = parse_infinite_preview(bytes.fromhex('000000000123456700000a0200000000000000000000000000e4e1c00300000000000000000000000008f0d1800e000000000000000000000000000493e00f000000000000000000000000000493e010000000000000000000000000000493e011000000000000000000000000000493e01c000000000000000000000000000075301400000000000000000000000000e4e1c03d000000000000000000000000000027103e00000000000000000000000000002710'))
    check(d['uid'] == 0x1234567 and d['code'] == 0 and len(d['items']) == 10 and d['rest'] == '',
          'parse_infinite_preview 13817')

    # ---- 天赋 14601（结构自造）----
    d = parse_talent_info(Writer().u16(2).u32(12001).u32(0).u32(12002).u32(3).u16(2).u32(9).build())
    check(len(d['items']) == 2 and d['items'][0] == {'id': 12001, 'value': 0}
          and d['items'][1] == {'id': 12002, 'value': 3}
          and d['tail_u16'] == 2 and d['tail_u32'] == 9 and d['rest'] == '', 'parse_talent_info 14601')

    # ---- 协调训练 21721（自造 1 精灵 1 部位）+ 扭蛋 12004（自造 1 件）----
    w = Writer().u16(1).u32(7130).u32(0).u16(1)
    w = w.u32(2).u32(0).u32(5).u32(0).u32(80)
    w = w.u32(0).u32(0).u32(0).u32(0).u32(0).u16(0).u16(0).u8(38).u64(0)
    d = parse_balance_trainer_info(w.build())
    check(len(d['gers']) == 1 and d['gers'][0]['ger_id'] == 7130
          and d['gers'][0]['parts'][0]['part'] == 2 and d['gers'][0]['parts'][0]['max_level'] == 5
          and d['gers'][0]['parts'][0]['a'] == 38 and d['rest'] == '', 'parse_balance_trainer_info 21721')
    d = parse_box_shop_draw(Writer().u8(1).u16(2).u8(7).u32((4090 << 16) | 1).u8(7).u32((5030 << 16) | 2).build())
    check(d['code'] == 1 and len(d['items']) == 2 and d['items'][0] == {'kind': 7, 'id': 4090, 'count': 1}
          and d['items'][1]['count'] == 2 and d['rest'] == '', 'parse_box_shop_draw 12004')

    # ---- 暗金特训 23502（自造 1 房间 1 条）----
    w = Writer().u64(0x1234567).u16(1).u8(11).u16(1)
    w = w.u32(1103).u32(7130).u8(10).u16(1).u8(7).u32((4090 << 16) | 2).u16(0).u8(1)
    w = w.u16(0).u32(0).u32(1).u8(0).u32(0).u32(0).u32(0)
    d = parse_special_training_info(w.build())
    check(d['uid'] == 0x1234567 and len(d['rooms']) == 1 and d['rooms'][0]['camp'] == 11
          and d['rooms'][0]['masters'][0]['id'] == 1103 and d['rooms'][0]['masters'][0]['materials'][0] == {'type': 7, 'id': 4090, 'count': 2}
          and d['tail'] == [0, 0, 0] and d['rest'] == '', 'parse_special_training_info 23502')

    print('\nOK 全部通过' if ok else '\n有失败')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
