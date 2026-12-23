#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全量协议测试 —— 把 proto_map.json 里的**所有**协议都发一遍（默认含写操作）。

覆盖范围（以 proto/proto_map.json 为准，共 1358 条 cs_ 函数）：
  * 1339 条有 proto 号 → 按 (proto, 参数规格) 去重成实际请求单元（约 1260+ 个），
    同一个请求的多个别名合并在一个单元里
  * 19 条没解出 proto 号 → 记 no_proto（列在结果文件里，见 docs/未解协议.md）

用法:
    python3 tools/probe_all.py                 # 全部（含写操作，用测试号）
    python3 tools/probe_all.py --safe          # 跳过写操作（名字关键词过滤）
    python3 tools/probe_all.py --only mail     # 只测名字含 mail 的
    python3 tools/probe_all.py --timeout 1.2   # 每条等响应的秒数（默认 1.5）
    python3 tools/probe_all.py --resume probe_results/probe_xxx.json   # 跳过上次 ok 的
    python3 tools/probe_all.py --variants      # 有参协议再补测一次「全 1」参数

输出: probe_results/probe_<时间>.json
  results[]: proto / spec / names[] / result(ok|timeout|error) / len / head / hex(≤20000B) / ms
  no_proto[]: name / addr（没 proto 号的 19 条）
  summary: ok / timeout / error / no_proto / units

超时不会弄乱连接（GameSocket 有持久缓冲）；其它错误会自动 relogin 再继续。
"""
import argparse, json, os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from core.session import Session, load_cred, default_cred_path
from core.serbuffer import Writer

WRITE_WORDS = ['delete', 'sell', 'quit', 'leave', 'kick', 'dismiss', 'dissolve', 'unbind',
               'discard', 'drop', 'buy', 'pay', 'recharge', 'exchange', 'activate', 'use',
               'eat', 'draw', 'open', 'upgrade', 'up_', 'reinforce', 'compose', 'unlock',
               'choose', 'select', 'set_', 'reset', 'clear', 'cancel', 'give', 'send',
               'create', 'sign', 'claim', 'gift', 'trade', 'invite', 'join', 'accept']

TYPE_MAP = {'WriteUINT8': 'u8', 'WriteUINT16': 'u16', 'WriteUINT32': 'u32',
            'WriteUINT64': 'u64', 'WriteUINT128': 'u128', 'Write': 's'}


def is_write(name):
    n = name.lower()
    return any(w in n for w in WRITE_WORDS)


def spec_of(writes):
    """从静态导出的 Write 序列推出参数类型（同 gen_protocol_api.py 的规则）。

    序列形如 WriteBegin, WriteUINT8(包类型), WriteUINT16(proto 号), 参数..., WriteEnd。
    多个 WriteBegin 块 = 多条重载，只取第一块；含非 Write 操作（如 Read*，静态归属打错的）返回 None 表示跳过。
    """
    w = list(writes or [])
    if 'WriteBegin' in w:
        w = w[w.index('WriteBegin') + 1:]
    for stop in ('WriteEnd', 'WriteBegin'):
        if stop in w:
            w = w[:w.index(stop)]
    # 去掉包头：WriteUINT8 + WriteUINT16
    if len(w) >= 2 and w[0] == 'WriteUINT8' and w[1] == 'WriteUINT16':
        w = w[2:]
    out = []
    for x in w:
        if x not in TYPE_MAP:
            return None
        out.append(TYPE_MAP[x])
    return ','.join(out)


def build_args(spec, val=0):
    types = spec.split(',') if spec else []
    w = Writer()
    for t in types:
        if t == 'u8':
            w.u8(val)
        elif t == 'u16':
            w.u16(val)
        elif t == 'u32':
            w.u32(val)
        elif t == 'u64':
            w.u64(val)
        elif t == 'u128':
            w.raw(int(val).to_bytes(16, 'big'))
        elif t == 's':
            w.bytes('' if val == 0 else 'a')
        else:
            raise ValueError('未知参数类型 ' + t)
    return w.build()


def load_units(only='', safe=False):
    pm = json.load(open(os.path.join(ROOT, 'proto', 'proto_map.json'), encoding='utf-8'))
    units = {}
    no_proto = []
    for e in pm:
        mod = e.get('module') or ''
        full = (mod + '::' + e['name']) if mod else e['name']
        if not e.get('proto'):
            if not only or only.lower() in full.lower():
                no_proto.append({'name': full, 'addr': e.get('addr', '')})
            continue
        spec = spec_of(e.get('writes') or [])
        if spec is None:
            if not only or only.lower() in full.lower():
                no_proto.append({'name': full, 'addr': e.get('addr', ''), 'why': '参数序列无法推断'})
            continue
        key = (e['proto'], spec)
        if key not in units:
            units[key] = {'proto': e['proto'], 'spec': spec, 'names': []}
        units[key]['names'].append(full)
    out = []
    for key in sorted(units, key=lambda k: (k[0], k[1])):
        u = units[key]
        if only and not any(only.lower() in n.lower() for n in u['names']):
            continue
        if safe and any(is_write(n) for n in u['names']):
            continue
        out.append(u)
    return out, no_proto, len(pm)


def call_one(s, proto, spec, timeout, val=0):
    args = build_args(spec, val)
    t0 = time.time()
    try:
        b = s.request(proto, args, timeout)
        rec = {'result': 'ok', 'len': len(b), 'head': b[:64].hex(),
               'ms': int((time.time() - t0) * 1000)}
        if len(b) <= 20000:
            rec['hex'] = b.hex()
        return rec
    except Exception as e:
        msg = str(e)
        res = 'timeout' if ('timed out' in msg.lower() or '超时' in msg) else 'error'
        return {'result': res, 'err': msg[:160], 'ms': int((time.time() - t0) * 1000)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--all', action='store_true', help='（默认就是全部，保留兼容）')
    ap.add_argument('--safe', action='store_true', help='跳过写操作')
    ap.add_argument('--only', default='', help='只测名字含该关键字的')
    ap.add_argument('--timeout', type=float, default=1.5)
    ap.add_argument('--resume', default='', help='读上次结果，跳过其中 ok 的')
    ap.add_argument('--variants', action='store_true', help='有参协议再补测一次全 1 参数')
    a = ap.parse_args()

    units, no_proto, total_entries = load_units(a.only, a.safe)
    skip = set()
    if a.resume:
        try:
            old = json.load(open(a.resume, encoding='utf-8'))
            for r in old.get('results', []):
                if r.get('result') == 'ok':
                    skip.add((r.get('proto'), r.get('spec')))
            units = [u for u in units if (u['proto'], u['spec']) not in skip]
            print('resume: 跳过 %d 个已 ok 的单元，剩 %d 个' % (len(skip), len(units)))
        except Exception as e:
            print('resume 读取失败（忽略）:', e)

    print('待测单元 %d 个（proto_map 共 %d 条，无 proto 号 %d 条）'
          % (len(units), total_entries, len(no_proto)), flush=True)

    cred = load_cred(default_cred_path())
    s = Session(cred, log=lambda *x: None)
    s.login()
    results = []
    t0 = time.time()
    out_dir = os.path.join(ROOT, 'probe_results')
    os.makedirs(out_dir, exist_ok=True)
    fn = os.path.join(out_dir, 'probe_%s.json' % time.strftime('%Y%m%d-%H%M%S'))

    def save():
        ok = sum(1 for r in results if r['result'] == 'ok')
        to = sum(1 for r in results if r['result'] == 'timeout')
        er = sum(1 for r in results if r['result'] == 'error')
        json.dump({'time': time.strftime('%Y-%m-%d %H:%M:%S'),
                   'total_entries': total_entries, 'with_proto': total_entries - len(no_proto),
                   'units': len(units), 'tested': len(results),
                   'summary': {'ok': ok, 'timeout': to, 'error': er, 'no_proto': len(no_proto)},
                   'results': results, 'no_proto': no_proto},
                  open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    for i, u in enumerate(units):
        rec = {'proto': u['proto'], 'spec': u['spec'], 'names': u['names']}
        rec.update(call_one(s, u['proto'], u['spec'], a.timeout, 0))
        if a.variants and u['spec'] and rec['result'] != 'ok':
            rec2 = call_one(s, u['proto'], u['spec'], a.timeout, 1)
            if rec2['result'] == 'ok':
                rec2['variant'] = 1
                rec = dict(rec, **rec2)
        if rec['result'] == 'error':
            try:
                s.relogin()
            except Exception:
                pass
        results.append(rec)
        if (i + 1) % 20 == 0:
            save()
        if (i + 1) % 50 == 0:
            ok = sum(1 for r in results if r['result'] == 'ok')
            print('... %d/%d  ok %d  (%.0fs)' % (i + 1, len(units), ok, time.time() - t0), flush=True)
    s.close()
    save()

    ok = sum(1 for r in results if r['result'] == 'ok')
    to = sum(1 for r in results if r['result'] == 'timeout')
    er = sum(1 for r in results if r['result'] == 'error')
    print('done: 单元 %d | ok %d | timeout %d | error %d | 无 proto %d | 用时 %.0fs'
          % (len(results), ok, to, er, len(no_proto), time.time() - t0))
    if no_proto:
        print('无 proto 号未测: ' + ', '.join(x['name'].split('::')[-1] for x in no_proto))
    print('结果文件:', fn)


if __name__ == '__main__':
    main()
