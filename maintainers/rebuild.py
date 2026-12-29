# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) IKUNHEIHIE and contributors
"""Offline ext4 edits for the pinned PHH release. Linux only, no device access."""
import hashlib
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

UPSTREAM = "35e444e02ff8e0b84dcb1ff1974a8ddd0bad79d69afb2cd47543d7e7028581d4"
RAW = "29ed3672b359651c32b2c62dbf5aee11f545a09ee649e5a1448650ae3d8e6cba"
IMAGE = "system.raw"
PROPS = ("/system/etc/prop.default", "/system/build.prop", "/system/system_ext/build.prop")
INIT = "/system/etc/init/hw/init.rc"
REMOVED = ("/system/xbin/su", "/system/bin/phh-su", "/system/bin/phh-remotectl.sh",
           "/system/app/me.phh.superuser/me.phh.superuser.apk")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def debug(cmd, write=False):
    args = ["debugfs"] + (["-w"] if write else []) + ["-R", cmd, IMAGE]
    result = subprocess.run(args, check=True, capture_output=True)
    errors = result.stderr.strip().splitlines()
    require(len(errors) == 1 and errors[0].startswith(b"debugfs "), (cmd, errors))
    return result.stdout


def read(path):
    return debug("cat " + path)


def attrs(path):
    stat = debug("stat " + path).decode()
    require("Type: regular" in stat and "Links: 1 " in stat, path)
    mode = int(re.search(r"Mode:\s+([0-7]+)", stat)[1], 8)
    uid, gid = re.search(r"User:\s+(\d+)\s+Group:\s+(\d+)", stat).groups()
    ctx = re.search(r'security.selinux .*?"(u:object_r:[^"\\]+)', stat)[1]
    return mode, uid, gid, ctx


def replace_file(path, content):
    """Preserve the release's uid/gid, mode and SELinux context."""
    mode, uid, gid, ctx = old = attrs(path)
    Path("content").write_bytes(content)
    Path("context").write_bytes(ctx.encode() + b"\0")
    debug("rm " + path, True)
    debug("write content " + path, True)
    for key, value in (("mode", f"0{0o100000 | mode:o}"), ("uid", uid), ("gid", gid)):
        debug(f"sif {path} {key} {value}", True)
    debug(f"ea_set -f context {path} security.selinux", True)
    require(read(path) == content and attrs(path) == old, path)


def single(data, old, new):
    require(data.count(old) == 1, old)
    return data.replace(old, new)


def edit():
    require(b'Fast link dest: "/vendor/odm/etc"' in debug("stat /odm/etc"), "odm link")
    require(b"u:object_r:vendor_file:s0" in debug("stat /odm"), "odm label")
    for path in PROPS:
        data = single(read(path), b"ro.adb.secure=0\n", b"ro.adb.secure=1\n")
        data = data.replace(b"# GSI always disables adb authentication\n", b"")
        if path == PROPS[0]:
            data = single(data, b"persist.sys.usb.config=adb\n", b"persist.sys.usb.config=none\n")
        if path == PROPS[1]:
            require(b"ro.hardware.egl=" not in data, "EGL already set")
            data += b"\nro.hardware.egl=mali\n"
        replace_file(path, data)

    for path in ("/system/etc/init/su.rc", "/system/etc/init/phh-remotectl.rc"):
        replace_file(path, b"# Service removed in the PBBM00 community build.\n")
    for path in REMOVED:
        attrs(path)
        debug("rm " + path, True)

    path = "/system/bin/rw-system.sh"
    replace_file(path, single(read(path), b"\nfixSPL\n", b"\n# Preserve actual patch levels.\n"))
    replace_file(INIT, single(read(INIT), b"on early-init\n", b"on early-init\n    umount /odm\n"))


def audit():
    for path in PROPS:
        require(b"ro.adb.secure=1\n" in read(path), path)
    require(b"ro.adb.secure=0" not in read("/system/product/build.prop"), "product")
    require(b"ro.secure=1\n" in read(PROPS[0]), "secure")
    require(b"ro.build.version.security_patch=2021-01-05\n" in read(PROPS[1]), "SPL")
    require(b"ro.hardware.egl=mali\n" in read(PROPS[1]), "EGL")
    require(b"\n    umount /odm\n" in read(INIT), "odm")
    require(b"a7x_log_adbd" not in read(INIT), "diagnostic service")
    for path in (*REMOVED, "/adb_keys", "/system/etc/adb_keys", "/system/bin/adbd"):
        folder, name = path.rsplit("/", 1)
        require(("/" + name + "/").encode() not in debug("ls -p " + (folder or "/")), path)
    subprocess.run(["e2fsck", "-fn", IMAGE], check=True)


def normalize_times():
    """e2fsck 1.47 uses the wall clock in the main and five backup superblocks.

    This applies only to this exact geometry without metadata_csum. Validate
    every copy before updating s_wtime and s_lastcheck for repeatable builds.
    """
    with open(IMAGE, "r+b") as fs:
        for group in (0, 1, 3, 5, 7, 9):
            base = group * 32768 * 4096 if group else 1024
            fs.seek(base)
            sb = fs.read(1024)
            require(sb[56:58] == b"\x53\xef" and struct.unpack_from("<H", sb, 90)[0] == group,
                    "unexpected superblock")
            require(struct.unpack_from("<I", sb, 100)[0] == 123, "unexpected ext4 features")
            for offset in (48, 64):
                fs.seek(base + offset)
                fs.write(struct.pack("<I", int(os.environ["E2FSPROGS_FAKE_TIME"])))


def rebuild(src, output):
    require(not output.exists() and sha(src) == UPSTREAM, "wrong source or output already exists")
    subprocess.run(["simg2img", src, IMAGE], check=True)
    require(sha(IMAGE) == RAW, "unexpected raw image")
    with open(IMAGE, "r+b") as fs:
        fs.seek(1024)
        sb = fs.read(1024)
        blocks = struct.unpack_from("<I", sb, 4)[0]
        require(blocks == 385314 and struct.unpack_from("<I", sb, 24)[0] == 2, "unexpected ext4")
        fs.truncate(blocks * 4096)  # Only resize the ext4 portion of the upstream file.
    subprocess.run(["e2fsck", "-fn", IMAGE], check=True)
    subprocess.run(["resize2fs", IMAGE, "2560M"], check=True)
    result = subprocess.run(["e2fsck", "-fy", "-E", "unshare_blocks", IMAGE])
    require(result.returncode in (0, 1), "unshare failed")
    subprocess.run(["e2fsck", "-fn", IMAGE], check=True)
    edit()
    normalize_times()
    audit()
    subprocess.run(["img2simg", IMAGE, output], check=True)
    subprocess.run(["simg2img", output, "roundtrip.raw"], check=True)
    require(sha("roundtrip.raw") == sha(IMAGE), "sparse round trip failed")
    print(sha(output), output.name)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("python3 rebuild.py upstream.img new-output.img")
    source, target = (Path(s).resolve() for s in sys.argv[1:])
    os.environ.update(LC_ALL="C", TZ="UTC", E2FSPROGS_FAKE_TIME="1735689600")
    with tempfile.TemporaryDirectory() as work:
        os.chdir(work)
        rebuild(source, target)
