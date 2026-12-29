# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) IKUNHEIHIE and contributors
"""PBBM00 only. By default nothing is written. Clean install requires explicit consent."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

from prepare import DATA, SYSTEM, verify

PRODUCT = "oppo6771_18011"
BASE = "PBBM00_11_C.22_241125"
FIELDS = {"product": PRODUCT, "unlocked": "yes", "battery-soc-ok": "yes",
          "partition-size:system": 0xd4000000, "partition-size:userdata": 0x1b8abfbe00}


def read(*args):
    p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       check=True, timeout=10, encoding="utf-8", errors="replace")
    return p.stdout


def guard(fb, serial):
    if not re.fullmatch("[a-zA-Z0-9_-]{4,64}", serial):
        raise ValueError("设备序列号无效，问号不能用作序列号")
    rows = [line.split() for line in read(fb, "devices").splitlines() if line.strip()]
    if rows != [[serial, "fastboot"]]:
        raise ValueError("只连接一台手机，核实 Fastboot 状态与本机序列号")
    for key, expected in FIELDS.items():
        answer = read(fb, "-s", serial, "getvar", key)
        pattern = r"^(?:\(bootloader\)\s*)?" + re.escape(key) + r":[ \t]*([^\s]+)[ \t]*$"
        values = re.findall(pattern, answer, flags=re.MULTILINE)
        if len(values) != 1:
            raise ValueError(f"无法唯一读取 {key}，停止")
        actual = values[0]
        if isinstance(expected, int):
            if not re.fullmatch(r"(?:0[xX])?[a-fA-F0-9]{1,16}", actual) or int(actual, 16) != expected:
                raise ValueError(f"{key} 容量不匹配")
        elif actual != expected:
            raise ValueError(f"{key} 不匹配，应为 {expected}")
        print(f"OK  {key} = {actual}", flush=True)


def write(fb, serial, *args):
    print("执行 fastboot", *args[:2], flush=True)
    subprocess.run([fb, "-s", serial, *args], check=True)


def run(fb, serial, install):
    edition = verify()
    guard(fb, serial)
    if not install:
        print("只读检查完成。仍需人工核对型号与底包。")
        return
    print(f"危险：将安装 {edition} 并永久清空 userdata（含相册和内部存储）。")
    print("仅限已备份、有回退方案的 PBBM00。请确认系统版本符合预期。")
    if not sys.stdin.isatty():
        raise ValueError("安装只允许交互式终端")
    if input("请输入从原机记录的完整 ColorOS 版本号，其他输入取消：").strip() != BASE:
        raise ValueError("底包不符或已取消")
    expected = "ERASE " + serial
    if input(f"确认清空该手机请输入 {expected}，其他输入取消：").strip() != expected:
        raise ValueError("已取消")
    # Recheck the exact image bytes and target after the interactive delay.
    if verify() != edition:
        raise ValueError("确认期间系统版本发生变化，未写入手机")
    guard(fb, serial)
    write(fb, serial, "flash", "system", str(SYSTEM))
    guard(fb, serial)
    write(fb, serial, "erase", "userdata")
    write(fb, serial, "flash", "userdata", str(DATA))
    print("两分区写入成功，已停在 Fastboot。按教程单独执行 reboot。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "install-clean"])
    parser.add_argument("--serial", required=True, help="fastboot devices 显示的本机序列号")
    parser.add_argument("--fastboot", type=Path, required=True, help="官方 fastboot 可执行文件路径")
    args = parser.parse_args()
    fb = args.fastboot.resolve(strict=True)
    if fb.name.lower() not in ("fastboot", "fastboot.exe") or not fb.is_file():
        raise ValueError("请指定官方 Platform-Tools 中的 fastboot")
    run(str(fb), args.serial, args.command == "install-clean")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, EOFError, KeyboardInterrupt,
            subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        print("已停止。若写入曾开始，保留 Fastboot，核对最后一条输出，切勿直接重启或上锁。",
              file=sys.stderr)
        sys.exit(str(error) or "取消")
