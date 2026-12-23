#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由 probe_results/merged.json + scripts/ 生成 docs/可用协议功能清单.md（能做什么、缺什么）。"""
import collections, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from core.parsers import is_ok, result_text
from core import protocols


def script_cover():
    """proto -> [脚本路径...]；扫 scripts/**/*.py、core/daily.py、webscripts/*.js"""
    cov = collections.defaultdict(list)
    files = glob.glob(os.path.join(ROOT, 'scripts', '**', '*.py'), recursive=True)
    files += [os.path.join(ROOT, 'core', 'daily.py')]
    files += glob.glob(os.path.join(ROOT, 'webscripts', '*.js'))
    for p in files:
        s = open(p, encoding='utf-8').read()
        rel = os.path.relpath(p, ROOT)
        proto_set = {v[0] for v in protocols.PROTOCOLS.values()}
        for num in set(re.findall(r'\b(\d{4,5})\b', s)):
            if int(num) in proto_set:
                cov[int(num)].append(rel)
        for nm in set(re.findall(r"['\"]([A-Za-z0-9_]+::cs_[A-Za-z0-9_]+)['\"]", s)):
            if nm in protocols.PROTOCOLS:
                cov[protocols.PROTOCOLS[nm][0]].append(rel)
    return cov


def script_table():
    """(脚本路径, 说明, protos) 列表"""
    out = []
    proto_set = {v[0] for v in protocols.PROTOCOLS.values()}
    for p in sorted(glob.glob(os.path.join(ROOT, 'scripts', '**', '*.py'), recursive=True)):
        s = open(p, encoding='utf-8').read()
        desc = ''
        for line in s.splitlines():
            if line.startswith('"""'):
                desc = line[3:].strip()
                break
        rel = os.path.relpath(p, ROOT)
        nums = sorted({int(x) for x in re.findall(r'\b(\d{4,5})\b', s) if int(x) in proto_set})
        out.append((rel, desc, nums))
    return out


SUGGEST = [
    ('PM_DimensionSpaceManager', '维度空间：信息/选择/挑战/加属性/抽取（23901~23919）', '成功码=0，已有 msg 文案；缺脚本'),
    ('PM_TempleReplicaManager', '神庙副本：用球/锁定/刷新/选 tag（9904/9906/9908/9912/9919）', '成功但缺脚本，参数为 item 索引'),
    ('TK_UnionManager', '公会：申请/踢人/退会/公告/捐献/搜索/弹劾/捐献榜（13309~13390）', '11 个成功，缺脚本'),
    ('PM_FriendshipCompetitionManager / Camp', '友情竞赛/营地：种植/养动物/偷取/邀请/答题/悬赏', '7+7 个成功'),
    ('PM_PuzzleManager', '拼图秘境：进入/挑战/移动/战斗/停（23007~23024）', '6 个成功'),
    ('Proto_soulEquip', '魂装：融合/洗练/提炼/符文（24801~24815）', '6 个成功，需物品 uid 参数'),
    ('PM_DragonManager', '巨龙遗迹：报名/信息（14861/14863）', '14861 成功；注意 VIP/战力门槛文案'),
    ('PM_KarosManager', '卡洛斯：赛季信息/取消报名/购买（14847/14852/14861）', '多个成功，部分有条件'),
    ('PM_FishManager', '钓鱼：信息/开竿/收竿/换池/升级/皮肤（21801~21819）', '已做 钓鱼信息.py / 钓鱼动作.py'),
    ('PM_GalacticaManager', '卡拉狄加：信息/报名/移动/技能（15501~15551）', '报名/移动成功'),
    ('PM_TwinsManager', '双子岛：信息/报名/购买（15401~15416）', '条件未满足为主'),
]


def main():
    d = json.load(open(os.path.join(ROOT, 'probe_results', 'merged.json'), encoding='utf-8'))
    res = d['results']
    ok = [r for r in res if r['result'] == 'ok']
    to = [r for r in res if r['result'] == 'timeout']
    cov = script_cover()

    def code_of(r):
        hx = r.get('hex') or r.get('head') or ''
        return int(hx[:2], 16) if hx else -1

    succ = [r for r in ok if code_of(r) >= 0 and is_ok(r['proto'], code_of(r))]
    fail = [r for r in ok if code_of(r) >= 0 and not is_ok(r['proto'], code_of(r))]

    def mod_of(r):
        return r['names'][0].split('::')[0]

    by = collections.defaultdict(list)
    for r in succ:
        by[mod_of(r)].append(r)

    L = []
    A = L.append
    A('# 可用协议功能清单（老号实测，2026-12-23）\n')
    A('> 数据：`probe_results/merged.json`（全量探测，1285 单元）。「成功」= 返回码是成功码（`core.parsers.is_ok`，'
      '含自动推断的 ok=0 协议）。')
    A('> 脚本覆盖：扫 `scripts/**/*.py` 里用到的 proto。\n')
    A('- 收到响应 **%d** / 超时无响应 **%d**' % (len(ok), len(to)))
    A('- **成功可做**：**%d** 个协议（%d 个模块）；有响应但条件不满足/失败：%d 个\n'
      % (len(succ), len(by), len(fail)))
    A('## 表 1  已做脚本（对照）\n')
    A('| 脚本 | 用途（docstring 首行） | 用到的 proto |')
    A('|---|---|---|')
    for rel, desc, nums in script_table():
        A('| %s | %s | %s |' % (rel, desc, ', '.join(str(x) for x in nums) or '-'))
    A('')
    A('## 表 2  已成功、尚未做脚本的协议（按模块）\n')
    A('| 模块 | 协议 | proto | 参数 | 响应字节 | 备注 |')
    A('|---|---|---|---|---|---|')
    n = 0
    for m in sorted(by, key=lambda x: (-len(by[x]), x)):
        for r in sorted(by[m], key=lambda x: x['proto']):
            if r['proto'] in cov:
                continue
            nm = r['names'][0].split('::')[-1]
            note = ''
            if r['spec']:
                note = '需传参'
            A('| %s | %s | %d | %s | %d | %s |' % (m, nm, r['proto'], r['spec'] or '-', r.get('len', 0), note))
            n += 1
    A('')
    A('共 %d 个（成功但未写脚本）。\n' % n)

    A('## 表 3  已有脚本用到的协议（%d 个）\n' % len(cov))
    A('| proto | 协议 | 脚本 |')
    A('|---|---|---|')
    pm = {e['proto']: e['name'] for e in json.load(open(os.path.join(ROOT, 'proto', 'proto_map.json'), encoding='utf-8'))
          if e.get('proto')}
    for p in sorted(cov):
        A('| %d | %s | %s |' % (p, pm.get(p, '-'), '、'.join(sorted(set(cov[p])))))
    A('')

    failby = collections.Counter(mod_of(r) for r in fail)
    A('## 表 4  有响应但当前失败/条件不满足（按模块 top 20）\n')
    A('| 模块 | 数量 | 例子（码 → 文案） |')
    A('|---|---|---|')
    for m, c in failby.most_common(20):
        ex = [r for r in fail if mod_of(r) == m][:2]
        def _fmt(r):
            c = code_of(r)
            t = result_text(r['proto'], c)
            if t.startswith('返回码 '):
                t = '首字节 %02x（无文案，可能不是返回码）' % c
            return '%d %s → %s' % (r['proto'], r['names'][0].split('::')[-1], t)
        exs = '；'.join(_fmt(r) for r in ex)
        A('| %s | %d | %s |' % (m, c, exs))
    A('')

    tobymod = collections.Counter(mod_of(r) for r in to)
    A('## 表 5  超时无响应（做不了）按模块 top 15\n')
    A('| 模块 | 数量 |')
    A('|---|---|')
    for m, c in tobymod.most_common(15):
        A('| %s | %d |' % (m, c))
    A('')
    A('## 表 6  建议优先做的（人工梳理）\n')
    A('| 模块 | 可做点 | 现状 |')
    A('|---|---|---|')
    for row in SUGGEST:
        A('| %s | %s | %s |' % row)
    A('')
    out = os.path.join(ROOT, 'docs', '可用协议功能清单.md')
    open(out, 'w', encoding='utf-8').write('\n'.join(L))
    print('wrote', out, len(L), 'lines;', 'succ', len(succ), 'covered', len(cov))


if __name__ == '__main__':
    main()
