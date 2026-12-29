# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) IKUNHEIHIE and contributors
"""Index 4 KiB blocks in PHH's Android sparse file and emit a compact copy plan."""
import lzma
import mmap
from pathlib import Path
import re
import struct
import sys

LITERAL = 0xffffffff
BLOCK = 4096


def text_index(src):
    # Offsets in *this sparse file*, obtained by mapping the ext4 blocks for
    # prop.default, build.prop, system_ext/build.prop, init.rc, rw-system.sh.
    table = {}
    for base, count in ((428998768, 1), (425656432, 1), (1432633636, 1),
                        (427974768, 11), (415285360, 9)):
        for p in range(base, base + count * BLOCK - 11):
            table.setdefault(src[p:p+12], p)
    return table


def text_edits(src, data, table):
    # Reuse upstream text even if a one-line change shifts subsequent blocks.
    start = pos = 0
    while pos < len(data):
        hit = table.get(data[pos:pos+12])
        if hit is None:
            pos += 1
            continue
        if pos > start:
            yield LITERAL, pos-start, data[start:pos]
        length = 12
        while pos+length < len(data) and src[hit+length] == data[pos+length]:
            length += 1
        yield hit, length, b""
        pos += length
        start = pos
    if pos > start:
        yield LITERAL, pos-start, data[start:pos]


def records(image):
    magic, major, minor, header, chunk, block, total, count, crc = struct.unpack_from("<I4H4I", image)
    if (magic, major, minor, header, chunk, block) != (0xed26ff3a, 1, 0, 28, 12, BLOCK):
        raise ValueError("not a supported Android sparse image")
    yield 0, header, False
    pos = header
    blocks = 0
    for _ in range(count):
        kind, _, n, length = struct.unpack_from("<2H2I", image, pos)
        expected = {0xcac1: n * BLOCK, 0xcac2: 4, 0xcac3: 0, 0xcac4: 4}[kind]
        if length != chunk + expected or pos + length > len(image):
            raise ValueError("invalid chunk")
        raw = kind == 0xcac1
        yield pos, chunk if raw else length, False
        if raw:
            for p in range(pos + chunk, pos + length, BLOCK):
                yield p, BLOCK, True
        pos += length
        blocks += n
    if blocks != total or pos != len(image):
        raise ValueError("invalid total")


def build(src, dst):
    # A hash only selects a candidate. Every copied byte is checked against the target.
    index = {}
    table = text_index(src)
    for p, size, raw in records(src):
        if raw:
            index.setdefault(hash(src[p:p+size]), p)
    delta = bytearray(b"A7X1")
    literal = 0
    copied = 0
    prev = None
    for p, size, raw in records(dst):
        data = dst[p:p+size]
        hit = index.get(hash(data)) if raw else None
        if hit is not None and src[hit:hit+size] == data:
            if prev is not None and prev[0] + prev[1] == hit:
                prev[1] += size
                struct.pack_into("<I", delta, len(delta)-4, prev[1])
            else:
                prev = [hit, size]
                delta += struct.pack("<II", *prev)
            copied += size
        elif raw and re.search(rb"[\x09\x0a\x0d\x20-\x7e]{100,}", data):
            prev = None
            for off, n, tail in text_edits(src, data, table):
                delta += struct.pack("<II", off, n) + tail
                literal += len(tail)
                copied += n - len(tail)
        else:
            prev = None
            delta += struct.pack("<II", LITERAL, size)
            delta += data
            literal += size
    print(f"{copied} source bytes, {literal} literal bytes including sparse headers")
    return lzma.compress(delta, preset=6)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("python3 make_delta.py upstream.img public.img new-patch.xz")
    a, b, c = map(Path, sys.argv[1:])
    with a.open("rb") as fin, b.open("rb") as fout:
        with mmap.mmap(fin.fileno(), 0, access=mmap.ACCESS_READ) as original, \
             mmap.mmap(fout.fileno(), 0, access=mmap.ACCESS_READ) as result:
            payload = build(original, result)
    with c.open("xb") as out:
        out.write(payload)
