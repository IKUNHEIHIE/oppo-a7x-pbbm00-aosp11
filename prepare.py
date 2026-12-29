# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) IKUNHEIHIE and contributors
"""离线校验 Vanilla / GApps 成品，或从原包还原 Vanilla。不会访问手机。"""
import argparse
import hashlib
from http.client import HTTPException
import lzma
import mmap
import os
from pathlib import Path
import shutil
import struct
import sys
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parent
PATCH = ROOT / "assets" / "pbbm00.delta.xz"
DATA = ROOT / "assets" / "userdata-blank.img"
OUT = ROOT / "out"
SYSTEM = OUT / "pbbm00-system.img"
NAME = "system-roar-arm64-ab-vanilla.img.xz"
URL = "https://github.com/phhusson/treble_experimentations/releases/download/v300.l/" + NAME
MIRROR = "https://github.com/IKUNHEIHIE/oppo-a7x-pbbm00-aosp11/releases/download/v1.0.1/" + NAME
ARCHIVE_ID = (487760608, "6d6b0e0202f8252ac74eadf2fc3c3bdce66ec484471b3140e2c99c69ceb197f4")
SOURCE_ID = (1569591708, "35e444e02ff8e0b84dcb1ff1974a8ddd0bad79d69afb2cd47543d7e7028581d4")
PATCH_ID = (92652, "6679d789a6cfa36921475909785576e733c201fa3fdef870c2089c1dc299e53f")
SYSTEM_ID = (2282325564, "814a89d19d40e7c28dcc1359aed5ec405a1add66ec87fc28694ac63d1cd72412")
GAPPS_ID = (3020752016, "2dc5df85a07cf50034b6d67577423ec76d77f9b0b0f8616f2253bd2d7528ec99")
DATA_ID = (541292, "5bdb124a5d05edbeaf6a70daf9198cbbb7a7468ccbd392eee1e87bb92677f0b5")


def check(path, expected):
    size, sha = expected
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        raise ValueError(f"{path.name} 文件缺失、为链接或长度不符，应为 {size} 字节")
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError(f"{path.name} SHA-256 不符，停止")
    print(f"OK  {path.name}  {sha}", flush=True)


def check_image(path, identity, blocks):
    check(path, identity)
    with path.open("rb") as f:
        header = struct.unpack("<I4H4I", f.read(28))
    if header[:7] != (0xed26ff3a, 1, 0, 28, 12, 4096, blocks) or header[7] == 0:
        raise ValueError(f"{path.name} sparse 格式或展开容量不符")


def verify():
    # Length selects a candidate only. Verify its exact digest and expanded size.
    size = SYSTEM.stat().st_size
    if size == GAPPS_ID[0]:
        edition = "GApps v1.1.0"
        check_image(SYSTEM, GAPPS_ID, 819200)
    elif size == SYSTEM_ID[0]:
        edition = "Vanilla v1.0.2"
        check_image(SYSTEM, SYSTEM_ID, 655360)
    else:
        raise ValueError("系统镜像长度不符合这两个版本，请重新解压完整成品包")
    check_image(DATA, DATA_ID, 0x1b8abfbe00 // 4096)
    print(f"已校验系统版本：{edition}", flush=True)
    return edition


def apply_delta(original, plan, output, expected_size):
    if not plan.startswith(b"A7X1"):
        raise ValueError("补丁标识不符")
    pos, written = 4, 0
    while pos < len(plan):
        if len(plan) - pos < 8:
            raise ValueError("补丁指令截断")
        start, size = struct.unpack_from("<II", plan, pos)
        pos += 8
        if not size or written + size > expected_size:
            raise ValueError("补丁超出输出范围")
        if start == 0xffffffff:
            if pos + size > len(plan):
                raise ValueError("补丁数据截断")
            output.write(plan[pos:pos + size])
            pos += size
        else:
            if start + size > len(original):
                raise ValueError("原包读取越界")
            for p in range(start, start + size, 4 << 20):
                output.write(original[p:min(p + (4 << 20), start + size)])
        written += size
    if written != expected_size:
        raise ValueError("输出长度不符")


def fetch(url, path):
    print(f"下载 PHH v300.l，约 465 MiB\n{url}", flush=True)
    with urllib.request.urlopen(url, timeout=90) as response, path.open("xb") as dst:
        if not response.geturl().startswith("https://"):
            raise ValueError("下载重定向到非 HTTPS 地址")
        total = 0
        while chunk := response.read(1 << 20):
            total += len(chunk)
            if total > ARCHIVE_ID[0]:
                raise ValueError("下载文件过大")
            dst.write(chunk)
            if total % (32 << 20) == 0:
                print(f"{total >> 20} MiB", flush=True)


def download(path, mirror_only=False):
    """Never reuse a partial or unverified file from either origin."""
    if os.path.lexists(path):
        raise FileExistsError(path)
    for url in ((MIRROR,) if mirror_only else (URL, MIRROR)):
        with tempfile.TemporaryDirectory(dir=path.parent) as stage:
            candidate = Path(stage) / NAME
            try:
                fetch(url, candidate)
                check(candidate, ARCHIVE_ID)
            except (OSError, HTTPException, ValueError) as error:
                if url == MIRROR:
                    raise OSError(f"备份下载或校验失败，请按教程使用 --source。{error}") from error
                print(f"上游下载或校验失败，丢弃本次文件并尝试仓库备份。{error}", flush=True)
                continue
            candidate.rename(path)
            return


def prepare(archive, mirror_only=False):
    check(PATCH, PATCH_ID)
    check_image(DATA, DATA_ID, 0x1b8abfbe00 // 4096)
    if SYSTEM.exists():
        if verify() != "Vanilla v1.0.2":
            raise ValueError("当前目录已有 GApps 镜像，请在独立目录制作 Vanilla 版。")
        print("已存在相同的 Vanilla 镜像，不覆盖。")
        return
    OUT.mkdir(exist_ok=True)
    if shutil.disk_usage(OUT).free < 5 * 1024**3:
        raise ValueError("请在工具目录所在磁盘至少留出 5 GiB 空间")
    with tempfile.TemporaryDirectory(dir=OUT) as work:
        work = Path(work)
        if archive is None:
            archive = work / NAME
            download(archive, mirror_only)
        else:
            check(archive, ARCHIVE_ID)
        source = work / "source.img"
        print("正在解压原包，请稍候…", flush=True)
        with lzma.open(archive) as src, source.open("xb") as dest:
            shutil.copyfileobj(src, dest, 4 << 20)
        check(source, SOURCE_ID)
        with lzma.open(PATCH) as f:
            plan = f.read(32 << 20)
            if f.read(1):
                raise ValueError("补丁过大")
        result = work / SYSTEM.name
        with source.open("rb") as src, result.open("xb") as dst:
            with mmap.mmap(src.fileno(), 0, access=mmap.ACCESS_READ) as original:
                apply_delta(original, plan, dst, SYSTEM_ID[0])
        check_image(result, SYSTEM_ID, 655360)
        if os.path.lexists(SYSTEM):
            raise FileExistsError(SYSTEM)
        result.rename(SYSTEM)
    print(f"完成，仅在电脑生成了 {SYSTEM}，未连接手机。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--download", action="store_true", help="制作 Vanilla，优先从 PHH 下载，失败时尝试本仓库备份")
    group.add_argument("--mirror", action="store_true", help="制作 Vanilla，使用本仓库 v1.0.1 原包备份")
    group.add_argument("--source", type=Path, help="制作 Vanilla，使用已下载的原版 .img.xz")
    group.add_argument("--verify", action="store_true", help="只检查已生成的两份镜像")
    args = parser.parse_args()
    try:
        if args.verify:
            verify()
        else:
            prepare(args.source, mirror_only=args.mirror)
    except (ValueError, OSError, EOFError, lzma.LZMAError) as error:
        sys.exit(f"停止。{error}")
