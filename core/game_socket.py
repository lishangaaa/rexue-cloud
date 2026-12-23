"""游戏服务器 TCP 连接。

包格式（实测 2026-12-23，v9.9.90）：

发送（明文）：
    uint16  总长度（含这 2 字节 + 1 字节 0 + 2 字节 proto + 参数）
    uint8   0
    uint16  proto id（请求号）
    参数...  SerBuffer 编码（见 serbuffer.py）

接收（zlib 压缩）：
    uint32  总长度（含这 4 字节）
    uint8   1
    uint32  解压后长度
    zlib 压缩数据 → 解压后: uint16 proto id（响应号）+ SerBuffer 参数
"""
import socket
import struct
import zlib


class GameSocket:
    def __init__(self, host, port, timeout=15.0):
        self.host = host
        self.port = port
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self.buf = b''

    # ---------- 发送 ----------
    def send_raw(self, proto, args=b''):
        body = b'\x00' + struct.pack('>H', proto) + args
        frame = struct.pack('>H', len(body) + 2) + body
        self.sock.sendall(frame)

    # ---------- 接收（按帧读） ----------
    def _fill(self):
        c = self.sock.recv(65536)
        if not c:
            raise EOFError('连接已断开')
        self.buf += c

    def _read_exact(self, n):
        """从持久缓冲取 n 字节（不预消费）。超时不丢已收到的数据。"""
        while len(self.buf) < n:
            self._fill()
        return self.buf[:n]

    def recv_frame(self):
        # 注意：必须「凑齐整帧再从缓冲里摘掉」——先把 4 字节头读走、再等 payload 的话，
        # payload 超时会把半帧留在缓冲里，下一帧的头就对不上（脱同步）。实测踩过。
        while len(self.buf) < 4:
            self._fill()
        total = struct.unpack('>I', self.buf[:4])[0]
        if total < 6 or total > 4 * 1024 * 1024:
            raise ValueError('异常帧长度 %d' % total)
        while len(self.buf) < total:
            self._fill()
        payload = self.buf[4:total]
        self.buf = self.buf[total:]
        if payload[0] != 1:
            raise ValueError('未知压缩标志 %d' % payload[0])
        ulen = struct.unpack('>I', payload[1:5])[0]
        data = zlib.decompress(payload[5:])
        if len(data) < 2:
            raise ValueError('空响应')
        if ulen != len(data):
            raise ValueError('解压长度不符 %d/%d（疑似脱同步）' % (ulen, len(data)))
        proto = struct.unpack('>H', data[:2])[0]
        return proto, data[2:]

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass
