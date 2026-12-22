"""SerBuffer —— 游戏协议的二进制序列化（全部大端）。

包里所有 length 都是「大端」。
Write 系列对应游戏里 SerBuffer::WriteUINT8/16/32/64、SerBuffer::Write(ptr,len)。
SerBuffer::Write(ptr, len) 的实际编码是: uint16(len) + bytes。
字符串就是 UTF-8 的 bytes。
"""
import struct


class Writer:
    def __init__(self):
        self.buf = bytearray()

    def u8(self, v):
        self.buf += struct.pack('>B', v & 0xff)
        return self

    def u16(self, v):
        self.buf += struct.pack('>H', v & 0xffff)
        return self

    def u32(self, v):
        self.buf += struct.pack('>I', v & 0xffffffff)
        return self

    def u64(self, v):
        self.buf += struct.pack('>Q', v & 0xffffffffffffffff)
        return self

    def raw(self, b):
        self.buf += b
        return self

    def bytes(self, b):
        if isinstance(b, str):
            b = b.encode('utf-8')
        self.buf += struct.pack('>H', len(b)) + b
        return self

    str = bytes

    def build(self):
        return bytes(self.buf)


class Reader:
    def __init__(self, b):
        self.b = b
        self.i = 0

    def u8(self):
        v = self.b[self.i]
        self.i += 1
        return v

    def u16(self):
        v = struct.unpack_from('>H', self.b, self.i)[0]
        self.i += 2
        return v

    def u32(self):
        v = struct.unpack_from('>I', self.b, self.i)[0]
        self.i += 4
        return v

    def u64(self):
        v = struct.unpack_from('>Q', self.b, self.i)[0]
        self.i += 8
        return v

    def raw(self, n):
        v = self.b[self.i:self.i + n]
        self.i += n
        return v

    def bytes(self):
        n = self.u16()
        return self.raw(n)

    def str(self):
        return self.bytes().decode('utf-8', 'replace')

    def rest(self):
        v = self.b[self.i:]
        self.i = len(self.b)
        return v

    def eof(self):
        return self.i >= len(self.b)
