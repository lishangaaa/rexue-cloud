#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GameSocket 帧读取回归测试：半帧 + 超时不能把流弄脱同步。

跑法: python3 tests/test_game_socket.py
"""
import os, socket, struct, sys, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from core.game_socket import GameSocket


def frame(proto, args=b''):
    d = struct.pack('>H', proto) + args
    z = zlib.compress(d)
    return struct.pack('>I', 4 + 1 + 4 + len(z)) + b'\x01' + struct.pack('>I', len(d)) + z


class FakeSock:
    def __init__(self, chunks):
        self.chunks = list(chunks)

    def recv(self, n):
        if not self.chunks:
            raise socket.timeout('timed out')
        c = self.chunks.pop(0)
        if isinstance(c, Exception):
            raise c
        return c


def make_sock(chunks):
    s = object.__new__(GameSocket)
    s.host, s.port = 'x', 0
    s.sock = FakeSock(chunks)
    s.buf = b''
    return s


def main():
    f1 = frame(11421, b'\x00\x05')
    f2 = frame(16905, b'\x01')
    ok = True

    # 场景 1：第一帧被拆成两段，中间超时
    s = make_sock([f1[:6], socket.timeout('t'), f1[6:] + f2])
    try:
        s.recv_frame()
        print('FAIL 场景1：应超时却返回帧')
        ok = False
    except socket.timeout:
        pass
    p1, a1 = s.recv_frame()
    p2, a2 = s.recv_frame()
    if (p1, a1) != (11421, b'\x00\x05'):
        print('FAIL 场景1：第一帧错 %r %r' % (p1, a1))
        ok = False
    if (p2, a2) != (16905, b'\x01'):
        print('FAIL 场景1：第二帧错 %r %r（脱同步）' % (p2, a2))
        ok = False

    # 场景 2：帧头分两次到
    s = make_sock([f2[:2], socket.timeout('t'), f2[2:]])
    try:
        s.recv_frame()
        print('FAIL 场景2：应超时')
        ok = False
    except socket.timeout:
        pass
    p, a = s.recv_frame()
    if (p, a) != (16905, b'\x01'):
        print('FAIL 场景2：帧错 %r %r' % (p, a))
        ok = False

    # 场景 3：一次收到多帧
    s = make_sock([f1 + f2])
    if s.recv_frame()[0] != 11421 or s.recv_frame()[0] != 16905:
        print('FAIL 场景3：多帧顺序错')
        ok = False

    print('OK 全部通过' if ok else '有失败')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
