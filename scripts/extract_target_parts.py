#!/usr/bin/env python3
"""Read logical partitions out of the live super block device using lpdump metadata."""
import re, subprocess, sys, os

TARGET_DIR = os.path.dirname(os.path.abspath(__file__))
SECTOR = 512

def parse_layout(text):
    parts = {}
    cur = None
    for line in text.splitlines():
        m = re.match(r"\s+Name: (\S+)", line)
        if m:
            cur = m.group(1)
            parts[cur] = []
            continue
        m = re.search(r"(\d+) \.\. (\d+) linear super (\d+)", line)
        if m and cur:
            a, b, off = map(int, m.groups())
            parts[cur].append((a, b, off))
    return parts

def main(names):
    text = subprocess.check_output(["lpdump", "/dev/block/by-name/super"], text=True, stderr=subprocess.DEVNULL)
    parts = parse_layout(text)
    with open("/dev/block/by-name/super", "rb", buffering=0) as dev:
        for name in names:
            key = name + "_b" if name + "_b" in parts else name
            if key not in parts:
                print("missing", key, file=sys.stderr)
                continue
            extents = parts[key]
            out = os.path.join(TARGET_DIR, name + ".img")
            total = sum(b - a + 1 for a, b, _ in extents) * SECTOR
            print(f"{name}: {len(extents)} extents, {total/1e9:.3f} GB -> {out}", flush=True)
            with open(out, "wb") as f:
                for a, b, off in extents:
                    # virtual blocks a..b inclusive map to super blocks off..off+(b-a)
                    n = b - a + 1
                    dev.seek(off * SECTOR)
                    left = n * SECTOR
                    while left:
                        chunk = dev.read(min(left, 16 * 1024 * 1024))
                        if not chunk:
                            raise RuntimeError("short read")
                        f.write(chunk)
                        left -= len(chunk)
            print("done", name, flush=True)

if __name__ == "__main__":
    main(sys.argv[1:] or ["vendor", "odm", "vendor_dlkm", "system_dlkm", "system_ext", "product", "system"])
