#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只替换 APK 里的 assets/*（不动 dex/资源）→ 重新签名，省掉 aapt2。

用法:
    python3 tools/repack_apk.py <源.apk> <目标.apk> <assets目录> [--ks 密钥库] [--pass 密码] [--alias 别名]

说明：源 APK 的 META-INF 签名会被丢弃，必须用可用的 keystore 重新签名；
换签名后设备上旧版要卸载才能装（数据会被清）。
"""
import argparse, os, subprocess, sys, zipfile


def repack(src, dst, assets_dir, dex_path=''):
    zin = zipfile.ZipFile(src)
    names = set()
    with zipfile.ZipFile(dst, 'w') as zout:
        for info in zin.infolist():
            n = info.filename
            if n.startswith('META-INF/') or n.endswith('.SF') or n.endswith('.RSA') \
                    or n.endswith('.DSA') or n.endswith('.EC'):
                continue
            if n.startswith('assets/'):
                continue          # 旧的 assets 全部换掉
            names.add(n)
            zi = zipfile.ZipInfo(n, date_time=info.date_time)
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            data = open(dex_path, 'rb').read() if (dex_path and n == 'classes.dex') else zin.read(n)
            zout.writestr(zi, data)
        for fn in sorted(os.listdir(assets_dir)):
            p = os.path.join(assets_dir, fn)
            if not os.path.isfile(p):
                continue
            n = 'assets/' + fn
            if n in names:
                continue
            zi = zipfile.ZipInfo(n, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(zi, open(p, 'rb').read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('assets')
    ap.add_argument('--ks', default='')
    ap.add_argument('--pass', dest='pw', default='')
    ap.add_argument('--alias', default='')
    ap.add_argument('--dex', default='', help='可选：替换 classes.dex（同包结构增量）')
    a = ap.parse_args()
    tmp = a.dst + '.unsigned'
    repack(a.src, tmp, a.assets, a.dex)
    print('repacked:', tmp, os.path.getsize(tmp))
    if not a.ks:
        return
    cmd = ['/opt/android/android-15/apksigner', 'sign',
           '--ks', a.ks, '--ks-pass', 'pass:' + a.pw, '--ks-key-alias', a.alias,
           '--key-pass', 'pass:' + a.pw, '--v1-signing-enabled', 'true',
           '--v2-signing-enabled', 'true', '--out', a.dst, tmp]
    subprocess.run(cmd, check=True)
    os.remove(tmp)
    print('signed:', a.dst, os.path.getsize(a.dst))


if __name__ == '__main__':
    main()
