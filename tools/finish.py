#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一键收尾：静态检查 → 单测 → 重生成文档 → git 提交 → push。

以前一轮要手动敲 5~6 条命令，其中 gen_todo_doc.py 因为 autodec.find_sc 每次全量扫符号表要 4 分钟（已修，现在 ~3s）。
现在一条命令搞定，全部步骤合计 ~8 秒：

    python3 tools/finish.py "feat(xxx): ..."          # 全部跑完并提交推送
    python3 tools/finish.py "msg" --no-push          # 只提交不推送
    python3 tools/finish.py --check-only             # 只校验（不提交）

参数：
  --no-push     不 push
  --check-only  只跑检查，不重生成文档、不提交
  --no-docs     不重生成文档（跳过 gen_*）
"""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run(cmd, quiet=False):
    t = time.time()
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    dt = time.time() - t
    if r.returncode != 0:
        print('[FAIL] %s (%.1fs)' % (' '.join(cmd), dt))
        out = (r.stdout or '') + (r.stderr or '')
        print(out[-2000:])
        sys.exit(1)
    if not quiet:
        print('[ok] %-46s %.1fs' % (' '.join(cmd)[:46], dt))
    return r.stdout

def main():
    args = sys.argv[1:]
    msg = ''
    no_push = '--no-push' in args
    check_only = '--check-only' in args
    no_docs = '--no-docs' in args
    for a in args:
        if not a.startswith('--'):
            msg = a
    t0 = time.time()
    # 1) 静态检查 + 单测
    run(['python3', '-m', 'pyflakes', 'core', 'tools', 'scripts', 'tests', 'bot.py'])
    run(['python3', 'tests/test_parsers.py'], quiet=True)
    run(['python3', 'tests/test_game_socket.py'], quiet=True)
    run(['node', 'tools/test_webscripts.js'], quiet=True)
    print('[ok] 单测全部通过')
    if check_only:
        print('check-only 完成 %.1fs' % (time.time() - t0))
        return 0
    # 2) 重生成文档
    if not no_docs:
        run(['python3', 'tools/gen_feature_list.py'])
        run(['python3', 'tools/gen_todo_doc.py'])
        run(['python3', 'tools/gen_code_doc.py'])
    # 3) 提交
    st = subprocess.run(['git', 'status', '--porcelain'], cwd=ROOT, capture_output=True, text=True).stdout
    if not st.strip():
        print('没有改动，无需提交（%.1fs）' % (time.time() - t0))
        return 0
    if not msg:
        print('有改动但没给 commit message；用法: python3 tools/finish.py "msg"')
        return 1
    run(['git', 'add', '-A'], quiet=True)
    run(['git', '-c', 'user.name=xiaoqing', '-c', 'user.email=xq@local', 'commit', '-q', '-m', msg], quiet=True)
    print('[ok] commit: %s' % msg)
    if not no_push:
        tok = os.environ.get('GITHUB_TOKEN', '')
        if not tok:
            print('[warn] GITHUB_TOKEN 未设置，跳过 push')
        else:
            helper = '!f() { echo username=x-access-token; echo "password=$GITHUB_TOKEN"; }; f'
            run(['git', '-c', 'credential.helper=' + helper, 'push', 'origin', 'main'], quiet=True)
            print('[ok] push origin main')
    print('finish 完成 %.1fs' % (time.time() - t0))
    return 0

if __name__ == '__main__':
    sys.exit(main())
