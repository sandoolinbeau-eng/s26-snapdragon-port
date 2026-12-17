# Port notes — Evolution X 17.0 on Galaxy S26 Snapdragon

## Source and target

- **Source ROM:** `EvolutionX-17.0-20261202-dm1q-12.4-Official.zip` (Galaxy S23, `dm1q`,
  SM-S911B). Android 17 / API 37, security patch 2026-11-01, OTA format with raw
  `*.new.dat` + block transfer lists.
- **Target:** Samsung Galaxy S26 Snapdragon, `SM-S942U`, `m1q`, platform `canoe`
  (Qualcomm SM8850), stock firmware `S942USQS6BZK4`, Android 17 / API 37.

## Approach: binary base-swap (GSI-style)

The S26 stock vendor advertises GSI AVB keys and Treble VINTF level `202504`, so the
port keeps the complete stock S26 hardware layer and swaps in the Evolution X Android
framework partitions:

| Partition | Kept / replaced | Notes |
| --- | --- | --- |
| `system` | Evolution X (`dm1q`) | ext4 |
| `system_ext` | Evolution X (`dm1q`) | ext4 |
| `product` | Evolution X (`dm1q`) | ext4 |
| `vendor` | Stock S26 (`_b`) | erofs, extracted from live `super` |
| `odm` | Stock S26 (`_b`) | erofs, extracted from live `super` |
| `vendor_dlkm` | Stock S26 (`_b`) | erofs, extracted from live `super` |
| `system_dlkm` | Stock S26 (`_b`) | erofs, extracted from live `super` (Evolution X's dm1q modules were discarded) |
| `boot` | Stock S26 (`_b`) | S26 kernel + AVB footer |
| `init_boot` | Stock S26 (`_b`) | S26 first-stage init ramdisk |
| `vendor_boot` | Stock S26 (`_b`), repacked | DTB, kernel modules, vendor ramdisk; fstab patched |
| `dtbo` | Stock S26 (`_b`) | 57 entries |
| `vbmeta`, `vbmeta_system` | Stock S26 (`_b`) | signatures no longer cover modified partitions |
| `prism`, `optics`, `apnhlos`, `modem`, `dsp`, `soccp`, `pvmfw`, `qtvm_dtbo` | Stock S26 (`_b`) | not in OTA zip; attached separately under `firmware/` |

Removed from the source dm1q package: dm1q `boot.img`, `init_boot.img`, `vendor_boot.img`,
`dtbo.img`, `vbmeta*.img`, `recovery.img`, and the dm1q `vendor`, `odm`, `vendor_dlkm`,
`system_dlkm` images.

## Changes in detail

### 1. build.prop patching

Applied to the ext4 images with `debugfs` (replacing files, restoring uid/gid 0 and mode
0644, then `e2fsck -fy` + `e2fsck -fn`).

Files patched:
- `system`: `/system/build.prop`
- `product`: `/etc/build.prop`
- `system_ext`: `/etc/build.prop`

Transformations:
- `samsung/dm1qxxx/dm1q:13/TP1A.220624.014/S911BXXS8DYG5:user/release-keys`
  → `samsung/m1qsqw/m1q:17/CP2A.260605.016/S942USQS6BZK4:user/release-keys`
- `dm1qxxx-user 15 AP3A.240905.015.A2 S911BXXS8DYG5 release-keys`
  → `m1qsqw-user 17 CP2A.260605.016 S942USQS6BZK4 release-keys`
- `SM-S911B` → `SM-S942U`
- `S911BXXS8DYG5` → `S942USQS6BZK4`
- `dm1q` → `m1q` (covers `ro.product.*.device/name`, `ro.build.flavor`,
  `ro.lineage.device`, `ro.evolution.device`, Evolution X build version)

Not patched: Evolution X overlays/APKs in `product`/`system_ext` that were built for dm1q
(including auto-generated `*__evolution_dm1q__*` RROs). They may affect cosmetics or
settings but should not stop the framework from booting. Rebuilding those overlays from
source is the proper long-term fix.

### 2. vendor_boot fstab patch

Stock S26 `/vendor_boot` vendor ramdisk contains `first_stage_ramdisk/fstab.qcom`.
It was extracted, modified, and put back into the vendor ramdisk cpio, then the vendor_boot
image was repacked with `magiskboot` preserving DTB, bootconfig, and both vendor ramdisk
fragments (normal + recovery).

Fstab changes:
- Removed every `avb`, `avb=...`, and `avb_keys=...` token from **all** fstab entries so
  unsigned/rooted logical partitions and the repacked `vendor_boot` can mount.
- Added ext4 entries for `system_ext` and `product`:
  `system_ext /system_ext ext4 ro wait,slotselect,logical,first_stage_mount`
  `product /product ext4 ro wait,slotselect,logical,first_stage_mount`
  (Evolution X's images are ext4; stock S26 fstab only had erofs rows for these).
- Everything else, including physical firmware mounts and data encryption flags, is stock.

Patched file: [../patches/fstab.qcom](../patches/fstab.qcom).

Repack result: 134,217,728 bytes (same as stock); HEADER_VER 4, `RAMDISK_SZ=38372589`,
`DTB_SZ=11892481`, bootconfig 271 bytes, preserved.

### 3. Dynamic partitions / OTA metadata

The S26 uses virtual A/B with a `qti_dynamic_partitions` group. The dm1q op-list and
super_empty image were replaced:

- New `super_empty.img` generated with `lpmake`:
  `--device-size=22544384000 --metadata-size=65536 --metadata-slots=3 --virtual-ab
  --block-size=4096 --alignment=1048576
  --group=qti_dynamic_partitions:22540189696` with zero-size placeholders for the seven
  partitions.
- New `dynamic_partitions_op_list`: `remove_all_groups`, add `qti_dynamic_partitions`,
  add all seven partitions, resize to port sizes.
- Transfer lists use the same format as the original OTA (`version 4`, header total
  blocks, `new 2,start,end` chunks of up to 1024 blocks, 4096-byte blocks).
- `updater-script` rewritten: assert `m1q` / `SM-S942U`, update dynamic partitions, flash
  all seven logical partitions, then flash S26 `boot`, `dtbo`, `init_boot`, `vendor_boot`,
  `vbmeta`, `vbmeta_system`. It uses the original Evolution X `update-binary` and
  `backuptool.sh` from the source OTA.
- Zip output is split into 4 release parts because it is 6,362,667,079 bytes.

### 4. Firmware dumps

Read with `dd` from live block devices (slot `_b`) without modifying the phone:
`prism_b`, `optics_b`, `apnhlos_b`, `modem_b`, `dsp_b`, `soccp_b`, `pvmfw_b`,
`qtvm_dtbo_b`. Sizes were checked against `/sys/class/block/*/size`; EROFS/VFAT/ext4
signatures were validated (`fsck.erofs`, `blkid`).

Not dumped: `efs`, `persist`, `modemst1/2`, `userdata`, `metadata` — device-unique
IMEI/calibration/encryption state that must not be redistributed.

## Verification performed

- `e2fsck -fn` clean on patched `system`, `product`, `system_ext`.
- `fsck.erofs` clean on target `vendor`, `odm`, `vendor_dlkm`, `system_dlkm`, `prism_b`,
  `optics_b`.
- Extracted image sizes match `lpdump` partition sizes exactly.
- Repacked `vendor_boot` unpacked again and fstab checked (`system_ext` ext4 present,
  0 `avb` occurrences).
- `unzip -t` on the 6.36 GB OTA zip: no compressed-data errors.
- Original attached dm1q zip was not modified.

**Not performed:** flashing, booting, runtime testing of any kind. This port is untested
on hardware/OneOS.

## Known risks / limitations

1. **Untested boot.** Binary ports of Samsung firmware often hit SELinux, VINTF, or
   init-time service failures that only show in logcat.
2. **AVB / signatures.** `vbmeta` and `vbmeta_system` are stock S26 and were not re-signed;
   `vendor_boot` was re-signed by `magiskboot` with test keys. The OTA zip is unsigned.
   Bootloader verification must be bypassed (OneOS) or disabled.
3. **Android 16-built vendor on Android 17 framework.** VINTF target level 202504 is newer
   than the S23 vendor the Evolution X build was originally made for, so compatibility is
   expected, but not proven.
4. **dm1q leftovers.** Device-specific settings/overlays (e.g. S23 parts/RROs) remain in
   `product`/`system_ext`. Camera, fingerprint, Samsung-specific framework hooks, or
   One UI services may be missing or broken because Evolution X is AOSP-based and the
   S26 vendor expects Samsung framework components in some places.
5. **Samsung proprietary blobs.** Stock S26 images are proprietary; publishing them may
   attract takedown requests and is not license-clean.
6. **Storage / super layout.** The OTA shrinks `system`, `product`, `system_ext` versus
   stock and removes existing groups; existing data on super is logically replaced. Back
   up anything important before flashing.

## Rebuilding

Scripts in [../scripts](../scripts) are the exact scripts used, with hard-coded paths
relative to the work directory (`projects/s26-port`). Typical flow:

1. Extract the original dm1q zip into `dm1q/` (`*.new.dat`, `*.transfer.list`, `boot.img`,
   `META-INF/`, `install/`).
2. Dump S26 stock boot images and extract `vendor`/`odm`/`*_dlkm` from live `super` using
   `extract_target_parts.py` (`lpdump` + reading extents).
3. Patch properties with `patch_rom_props.py` → `work/images/{system,product,system_ext}.img`.
4. Repack `vendor_boot` with `magiskboot` and patched fstab.
5. Generate `super_empty.img` with `lpmake` (command in section 3).
6. Run `build_ota.py` then zip the staging directory; upload zip/images to the release.
