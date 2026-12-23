#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 app/ 的 assets + 新编译的 classes.dex 打进 APK 并重签。

用法: python3 tools/pack_app.py [--skip-sign]
- 基线 APK：/var/minis/mounts/minisapk/热血脚本助手_v4.apk（资源与 AndroidManifest 不变，只换 assets + classes.dex）
- 产物：/var/minis/mounts/minisapk/热血脚本助手_v5.apk
- keystore：app/rexue3.jks（不存在则用 keytool 生成；密码从环境变量 REXUE_KS_PASS 或 gitignore 的 app/keystore.pass 读，别名 rexue）
"""
import os
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = '/var/minis/mounts/minisapk/热血脚本助手_v4.apk'
OUT = '/var/minis/mounts/minisapk/热血脚本助手_v5.apk'
DEX = os.path.join(ROOT, 'app', 'build', 'dex', 'classes.dex')
ASSETS = os.path.join(ROOT, 'app', 'assets')
KS = os.path.join(ROOT, 'app', 'rexue3.jks')
KS_PASS_FILE = os.path.join(ROOT, 'app', 'keystore.pass')


def ks_pass():
    v = os.environ.get('REXUE_KS_PASS', '').strip()
    if not v and os.path.exists(KS_PASS_FILE):
        v = open(KS_PASS_FILE, encoding='utf-8').read().strip()
    if not v:
        print('缺 keystore 密码：export REXUE_KS_PASS=... 或写入 app/keystore.pass（已在 .gitignore）')
        sys.exit(1)
    return v
APKSIGNER = '/opt/android/android-15/apksigner'
ANDROID_JAR = '/opt/android/android-36/android.jar'

def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print('FAIL:', ' '.join(cmd)); print((r.stdout or '') + (r.stderr or '')); sys.exit(1)
    return r.stdout

def ensure_ks():
    if os.path.exists(KS):
        return
    sh(['keytool', '-genkeypair', '-keystore', KS, '-alias', 'rexue', '-keyalg', 'RSA', '-keysize', '2048',
        '-validity', '10000', '-storepass', ks_pass(), '-keypass', ks_pass(),
        '-dname', 'CN=xq, OU=xq, O=xq, L=xq, ST=xq, C=CN'])
    print('生成 keystore:', KS)

def compile_dex():
    cls = []
    cdir = os.path.join(ROOT, 'app', 'build', 'classes')
    for dp_, _, fs in os.walk(cdir):
        cls += [os.path.join(dp_, f) for f in fs if f.endswith('.class')]
    if not cls:
        print('没有 .class，先 javac'); sys.exit(1)
    outd = os.path.join(ROOT, 'app', 'build', 'dex')
    os.makedirs(outd, exist_ok=True)
    sh(['/opt/android/android-15/d8', '--min-api', '26', '--lib', ANDROID_JAR, '--output', outd] + cls)

def pack():
    if not os.path.exists(DEX):
        print('缺 classes.dex:', DEX); sys.exit(1)
    tmp = OUT + '.tmp'
    zin = zipfile.ZipFile(BASE)
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for it in zin.infolist():
            n = it.filename
            if n.startswith('META-INF/') or n == 'classes.dex' or n.startswith('assets/'):
                continue
            zout.writestr(it, zin.read(n))
        zout.write(DEX, 'classes.dex')
        for f in sorted(os.listdir(ASSETS)):
            p = os.path.join(ASSETS, f)
            if os.path.isfile(p):
                zout.write(p, 'assets/' + f)
    zin.close()
    os.replace(tmp, OUT)
    print('写入', OUT, os.path.getsize(OUT), '字节')

def sign():
    ensure_ks()
    pw = ks_pass()
    sh([APKSIGNER, 'sign', '--ks', KS, '--ks-pass', 'pass:' + pw, '--key-pass', 'pass:' + pw,
        '--ks-key-alias', 'rexue', '--v1-signing-enabled', 'false', '--v2-signing-enabled', 'true',
        '--v3-signing-enabled', 'true', '--out', OUT + '.signed', OUT])
    os.replace(OUT + '.signed', OUT)
    print('签名完成', os.path.getsize(OUT))

if __name__ == '__main__':
    if '--skip-dex' not in sys.argv:
        compile_dex()
    pack()
    if '--skip-sign' not in sys.argv:
        sign()
