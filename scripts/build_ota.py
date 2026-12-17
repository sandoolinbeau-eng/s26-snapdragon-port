#!/usr/bin/env python3
"""Build the m1q (Galaxy S26 SD) OTA package from the ported images."""
import os, shutil, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, "work", "images")
STAGE = os.path.join(BASE, "work", "ota-stage")
OUT = os.path.join(BASE, "out")
os.makedirs(OUT, exist_ok=True)

BLOCK = 4096
CHUNK = 1024  # blocks per 'new' command (same style as the original OTA)

parts = ["system", "vendor", "product", "odm", "system_ext", "vendor_dlkm", "system_dlkm"]
sizes = {p: os.path.getsize(os.path.join(IMG, p + ".img")) for p in parts}
for p, s in sizes.items():
    assert s % BLOCK == 0, (p, s)

if os.path.exists(STAGE):
    shutil.rmtree(STAGE)
os.makedirs(STAGE)

def write_transfer(name, blocks):
    lines = ["4", str(blocks), "0", "0"]
    start = 0
    while start < blocks:
        end = min(start + CHUNK, blocks)
        lines.append(f"new 2,{start},{end}")
        start = end
    with open(os.path.join(STAGE, name + ".transfer.list"), "w") as f:
        f.write("\n".join(lines) + "\n")

for p in parts:
    # hardlink raw image as new.dat (no duplicate storage)
    src = os.path.join(IMG, p + ".img")
    dst = os.path.join(STAGE, p + ".new.dat")
    subprocess.run(["ln", src, dst], check=True)
    write_transfer(p, sizes[p] // BLOCK)
    # empty patch file
    open(os.path.join(STAGE, p + ".patch.dat"), "wb").close()

for name in ["boot.img", "init_boot.img", "vendor_boot.img", "dtbo.img", "vbmeta.img", "vbmeta_system.img"]:
    subprocess.run(["ln", os.path.join(IMG, name), os.path.join(STAGE, name)], check=True)

# Target super_empty for update_dynamic_partitions
subprocess.run(["ln", os.path.join(BASE, "work", "super_empty.img"), os.path.join(STAGE, "unsparse_super_empty.img")], check=True)

# dynamic partitions op list for the S26 (qti, virtual A/B) super layout
group_max = 22540189696
lines = [
    "# Remove all existing dynamic partitions and groups before applying full OTA",
    "remove_all_groups",
    f"# Add group qti_dynamic_partitions with maximum size {group_max}",
    f"add_group qti_dynamic_partitions {group_max}",
]
for p in parts:
    lines.append(f"add {p} qti_dynamic_partitions")
for p in parts:
    lines.append(f"# Grow partition {p} from 0 to {sizes[p]}")
    lines.append(f"resize {p} {sizes[p]}")
with open(os.path.join(STAGE, "dynamic_partitions_op_list"), "w") as f:
    f.write("\n".join(lines) + "\n")

# META-INF from original source OTA (update-binary, install/backuptool, cert)
orig_meta = os.path.join(BASE, "dm1q", "META-INF")
meta_dst = os.path.join(STAGE, "META-INF")
shutil.copytree(orig_meta, meta_dst)
for junk in ["com/android/metadata.pb", "com/google/android/updater-script", "com/android/metadata"]:
    p = os.path.join(meta_dst, junk)
    if os.path.exists(p):
        os.unlink(p)

updater = r'''ui_print("==================================================");
ui_print(" Evolution X 17.0 - Galaxy S26 (Snapdragon) Port");
ui_print(" Device: SM-S942U (m1q / canoe)");
ui_print("==================================================");
assert(getprop("ro.product.device") == "m1q" || getprop("ro.build.product") == "m1q" || getprop("ro.product.model") == "SM-S942U" || abort("E3004: This package is for m1q (SM-S942U); this is " + getprop("ro.product.device") + "."););
ui_print("Target: samsung/m1qsqw/m1q:17/CP2A.260605.016/S942USQS6BZK4:user/release-keys");

package_extract_dir("install", "/tmp/install");
set_metadata_recursive("/tmp/install", "uid", 0, "gid", 0, "dmode", 0755, "fmode", 0644);
set_metadata_recursive("/tmp/install/bin", "uid", 0, "gid", 0, "dmode", 0755, "fmode", 0755);

map_partition("vendor");
map_partition("product");
map_partition("system_ext");
run_program("/tmp/install/bin/backuptool.sh", "backup", map_partition("system"), "ext4");

# --- Rebuild logical partition metadata for the S26 qti super ---
ui_print("Updating dynamic partition metadata...");
assert(update_dynamic_partitions(package_extract_file("dynamic_partitions_op_list"), package_extract_file("unsparse_super_empty.img")));

'''

def patch_block(p, fs_hint):
    return f'''ui_print("Patching {p} image...");
show_progress(0.100000, 0);
block_image_update(map_partition("{p}"), package_extract_file("{p}.transfer.list"), "{p}.new.dat", "{p}.patch.dat") || abort("E2001: Failed to update {p} image.");
delete_recursive("/data/cache");
delete_recursive("/data/dalvik-cache");
delete_recursive("/data/resource-cache");
delete_recursive("/data/system/package_cache");

'''

for p in parts:
    updater += patch_block(p, "erofs")

updater += r'''show_progress(0.020000, 10);
map_partition("vendor");
map_partition("product");
map_partition("system_ext");
run_program("/tmp/install/bin/backuptool.sh", "restore", map_partition("system"), "ext4");

ui_print("Flashing S26 boot images (stock S26 kernel/DTB + patched vendor_boot)...");
package_extract_file("boot.img", "/dev/block/bootdevice/by-name/boot");
package_extract_file("dtbo.img", "/dev/block/bootdevice/by-name/dtbo");
package_extract_file("init_boot.img", "/dev/block/bootdevice/by-name/init_boot");
package_extract_file("vendor_boot.img", "/dev/block/bootdevice/by-name/vendor_boot");
package_extract_file("vbmeta.img", "/dev/block/bootdevice/by-name/vbmeta");
package_extract_file("vbmeta_system.img", "/dev/block/bootdevice/by-name/vbmeta_system");
set_progress(1.000000);
ui_print("Done. First boot may take several minutes.");
'''
with open(os.path.join(meta_dst, "com/google/android/updater-script"), "w") as f:
    f.write(updater)

metadata = f'''ota-property-files=metadata:{0}:{0}
ota-required-cache=0
ota-type=BLOCK
post-build=samsung/m1qsqw/m1q:17/CP2A.260605.016/S942USQS6BZK4:user/release-keys
post-build-incremental=S942USQS6BZK4
post-sdk-level=37
post-security-patch-level=2026-11-05
pre-device=m1q
'''
with open(os.path.join(meta_dst, "com/android/metadata"), "w") as f:
    f.write(metadata)

print("staged; sizes:")
for p in parts:
    print(f"  {p}: {sizes[p]} bytes ({sizes[p]//BLOCK} blocks)")
print("stage:", STAGE)
