# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) IKUNHEIHIE and contributors
"""Offline review of the PBBM00 GApps build. Requires the exact PHH sparse image and signed store APK."""
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zipfile

import rebuild as base
from rebuild import debug, read, replace_file, require, sha, single

SOURCE = "f3201eb54804804f4e40ef53ffce885c91b85ff467aa3cb252593064cb375eb7"
RAW = "8bb59064950027e5bee2c2443cba7ec60027a672d829768d7ddb2206f458dcc4"
STORE = "2d4f714099b1e74b26246aec794e51a3c09181e6a9a315261774cf13c4e7ccdd"
TARGET = "2dc5df85a07cf50034b6d67577423ec76d77f9b0b0f8616f2253bd2d7528ec99"
DIR = "/system/product/priv-app/Phonesky"
PERMISSIONS = "/system/product/etc/permissions/privapp-permissions-google-product.xml"


def update_store(apk):
    # Keep the APK signed. Install its compressed 32-bit ARM libraries alongside it.
    replace_file(DIR + "/Phonesky.apk", apk.read_bytes())
    marker = b'<privapp-permissions package="com.android.vending">'
    addition = b'\n        <permission name="android.permission.SET_PREFERRED_APPLICATIONS"/>'
    replace_file(PERMISSIONS, single(read(PERMISSIONS), marker, marker + addition))
    Path("libctx").write_bytes(b"u:object_r:system_file:s0\0")
    for folder in (DIR + "/lib", DIR + "/lib/arm"):
        debug("mkdir " + folder, True)
        debug(f"sif {folder} mode 040755", True)
        debug(f"ea_set -f libctx {folder} security.selinux", True)
        require(b"u:object_r:system_file:s0" in debug("stat " + folder), folder)
    with zipfile.ZipFile(apk) as z:
        names = [n for n in z.namelist() if n.startswith("lib/armeabi-v7a/") and n.endswith(".so")]
        require(len(names) == 6, "unexpected library count")
        for name in names:
            path = DIR + "/lib/arm/" + Path(name).name
            data = z.read(name)
            require(data[:5] == b"\x7fELF\x01" and data[18:20] == b"\x28\x00", name)
            Path("libdata").write_bytes(data)
            debug("write libdata " + path, True)
            debug(f"sif {path} mode 0100644", True)
            debug(f"ea_set -f libctx {path} security.selinux", True)
            require(base.attrs(path) == (0o644, "0", "0", "u:object_r:system_file:s0"), path)
            require(read(path) == data, path)
    for ext in ("odex", "vdex"):
        path = DIR + "/oat/arm/Phonesky." + ext
        base.attrs(path)
        debug("rm " + path, True)
    require(b"Phonesky." not in debug("ls -p " + DIR + "/oat/arm"), "old store cache")


def restore_times():
    # Preserve the original build's exact ext4 bookkeeping fields. Only this
    # geometry, without metadata_csum, has the six copies at these offsets.
    with open(base.IMAGE, "r+b") as fs:
        for group in (0, 1, 3, 5, 7, 9):
            start = group * 32768 * 4096 if group else 1024
            fs.seek(start)
            sb = fs.read(1024)
            require(sb[56:58] == b"\x53\xef" and struct.unpack_from("<H", sb, 90)[0] == group,
                    "unexpected superblock")
            require(struct.unpack_from("<I", sb, 100)[0] == 123, "unexpected features")
            for off, val in ((48, 1735689600), (64, 1798550195)):
                fs.seek(start + off)
                fs.write(struct.pack("<I", 1798550174 if group else val))


def build(source, apk, target):
    require(not os.path.lexists(target), "output already exists")
    require(sha(source) == SOURCE and sha(apk) == STORE, "input digest mismatch")
    image = base.IMAGE
    subprocess.run(["simg2img", source, image], check=True)
    require(sha(image) == RAW, "raw image mismatch")
    with open(image, "r+b") as fs:
        fs.truncate(562070 * 4096)
    subprocess.run(["e2fsck", "-fn", image], check=True)
    subprocess.run(["resize2fs", image, "3200M"], check=True)
    for opts in (["-E", "unshare_blocks"], []):
        rc = subprocess.run(["e2fsck", "-fy", *opts, image], stdout=subprocess.DEVNULL).returncode
        require(rc in (0, 1), "ext4 preparation failed")
    subprocess.run(["e2fsck", "-fn", image], check=True)
    require(b"ro.build.flavor=treble_arm64_bgS-userdebug\n" in read(base.PROPS[1]), "not GApps")
    base.edit()
    update_store(apk)
    restore_times()
    base.audit()
    subprocess.run(["img2simg", image, "result.img"], check=True)
    digest = sha("result.img")
    print(digest, "result.img")
    require(digest == TARGET, "build differs from the tested image; inspect the toolchain")
    # Work inside the target's filesystem so publication cannot replace a pre-existing path.
    os.link("result.img", target)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("python3 rebuild_gapps.py upstream.img Phonesky.apk new-output.img")
    src, store, out = (Path(s).resolve() for s in sys.argv[1:])
    os.environ.update(LC_ALL="C", TZ="UTC", E2FSPROGS_FAKE_TIME="1735689600")
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        os.chdir(tmp)
        build(src, store, out)
