#!/usr/bin/env python3
"""Create target m1q-patched copies of the Evolution X ext4 images."""
import os, re, shutil, subprocess, tempfile, sys

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "dm1q")
OUT = os.path.join(BASE, "work", "images")
os.makedirs(OUT, exist_ok=True)

FP_OLD = "samsung/dm1qxxx/dm1q:13/TP1A.220624.014/S911BXXS8DYG5:user/release-keys"
FP_NEW = "samsung/m1qsqw/m1q:17/CP2A.260605.016/S942USQS6BZK4:user/release-keys"
DESC_OLD = "dm1qxxx-user 15 AP3A.240905.015.A2 S911BXXS8DYG5 release-keys"
DESC_NEW = "m1qsqw-user 17 CP2A.260605.016 S942USQS6BZK4 release-keys"

def transform(text):
    text = text.replace(FP_OLD, FP_NEW)
    text = text.replace(DESC_OLD, DESC_NEW)
    text = text.replace("SM-S911B", "SM-S942U")
    text = text.replace("S911BXXS8DYG5", "S942USQS6BZK4")
    text = text.replace("dm1q", "m1q")
    return text

TARGETS = {
    "system": ["/system/build.prop"],
    "product": ["/etc/build.prop"],
    "system_ext": ["/etc/build.prop"],
}

def run(cmd, **kw):
    return subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)

for part in ["system", "product", "system_ext"]:
    src = os.path.join(SRC, part + ".new.dat")
    dst = os.path.join(OUT, part + ".img")
    if not os.path.exists(dst):
        print("copying", part, flush=True)
        shutil.copyfile(src, dst)
    for path in TARGETS[part]:
        raw = run(["debugfs", "-R", "cat " + path, dst]).stdout.decode("utf-8", "replace")
        if not raw.strip():
            print("WARN empty/missing", part, path, flush=True)
            continue
        new = transform(raw)
        with tempfile.NamedTemporaryFile("w", delete=False) as tf:
            tf.write(new)
            tmp = tf.name
        os.chmod(tmp, 0o644)
        run(["debugfs", "-w", "-R", "rm " + path, dst])
        run(["debugfs", "-w", "-R", "write %s %s" % (tmp, path), dst])
        for field, val in [("uid", "0"), ("gid", "0"), ("mode", "0100644")]:
            run(["debugfs", "-w", "-R", "set_inode_field %s %s %s" % (path, field, val), dst])
        os.unlink(tmp)
        chk = run(["debugfs", "-R", "cat " + path, dst]).stdout.decode("utf-8", "replace")
        print(part, path, "patched; m1q count:", chk.count("m1q"), "dm1q count:", chk.count("dm1q"), flush=True)
    # clear orphan inodes & verify
    run(["e2fsck", "-fy", dst])
    run(["e2fsck", "-fn", dst])
    print("done", part, os.path.getsize(dst), flush=True)
