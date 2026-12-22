#!/usr/bin/env python3
"""从 proto/proto_map.json 生成 proto/protocol_table.md（可读版协议总表）。"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "proto" / "proto_map.json"
OUT = ROOT / "proto" / "protocol_table.md"


def main():
    data = json.loads(MAP.read_text(encoding="utf-8"))
    have = [e for e in data if e.get("proto")]
    have.sort(key=lambda e: (e["proto"], e["module"], e["name"]))

    lines = [
        "# 协议总表（libgame.so v9.9.90 静态导出）",
        "",
        f"共 {len(data)} 个 cs_ 函数，其中 {len(have)} 个解析出 proto 号；响应号 = 请求号 + 1。",
        "",
        "| proto | 响应 | 模块 | 函数 | C++ 参数 | SerBuffer 写入序列 |",
        "|---|---|---|---|---|---|",
    ]
    for e in have:
        w = list(e.get("writes") or [])
        if w and w[0] == "WriteBegin":
            w = w[1:]
        if len(w) >= 2 and w[0] == "WriteUINT8" and w[1] == "WriteUINT16":
            w = w[2:]  # 帧头 proto 号（u8/u16），不是业务参数
        if "WriteEnd" in w:  # 截到第一个 WriteEnd 为止（反汇编尾部杂项丢弃）
            w = w[: w.index("WriteEnd")]
        writes = w
        args = e.get("args") or ""
        lines.append(
            f"| {e['proto']} | {e['resp']} | {e['module']} | {e['name']} | {args} | {','.join(writes)} |"
        )
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(have)} rows)")


if __name__ == "__main__":
    main()
