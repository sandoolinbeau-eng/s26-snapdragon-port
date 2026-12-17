# Galaxy S26 Snapdragon (`SM-S942U` / `m1q` / `canoe`) hardware notes

All values below were read from the target phone on **2026-12-17** unless noted.

## Device identity

| Property / source | Value |
| --- | --- |
| Model | `SM-S942U` (US carrier model, CSC `CCT` / USA) |
| Product name | `m1qsqw` |
| Device codename | `m1q` |
| Platform / board | `canoe` |
| SoC | Qualcomm `SM8850` (Snapdragon 8 Elite Gen 5) |
| SoC manufacturer | QTI |
| Hardware | `qcom` |
| Bootloader | `S942USQS6BZK4` |
| Active slot | `_b` |
| Stock fingerprint | `samsung/m1qsqw/m1q:17/CP2A.260605.016/S942USQS6BZK4_OYN6BZK4:user/release-keys` |
| Android | 17 (API level 37) |
| Build ID | `CP2A.260605.016` |
| Security patch | `2026-11-05` |
| Stock kernel | `6.12.69-android16-6-p342046c-abogkiS942USQS6BZK4-4k` aarch64 |
| Kernel build | `#1 SMP PREEMPT Fri Nov 6 06:25:04 UTC 2026` |
| Vendor API level | `202504` (`ro.vendor.api_level`, `ro.board.api_level`) |
| First API level | 36 |
| Observed boot state | slot `_b`, `ro.boot.flash.locked=1`, `verifiedbootstate=green`, `warranty_bit=0` (stock state before any modification) |

The stock vendor image advertises GSI support via its first-stage fstab
(`avb_keys=/avb/v-gsi.avbpubkey:/avb/b-gsi.avbpubkey`), which is why a GSI-style base swap
with the stock S26 vendor/kernel is viable.

## CPU / GPU / memory

| Component | Value |
| --- | --- |
| CPU | 8 cores, ARMv8.7-A aarch64, Qualcomm Oryon (CPU implementer `0x51`, part `0x002`) |
| Max CPU frequencies seen in sysfs | 3,628,800 kHz and 4,742,400 kHz |
| Instruction set features | SVE/SVE2, SME, AES/SHA, BF16/FP16, PAC/BTI, etc. |
| GPU | `Adreno840v2` (KGSL `gpu_model`) |
| API graphics | Vulkan/EGL `adreno` |
| RAM | 12 GB nominal; `MemTotal: 11351104 kB` (≈ 11.35 GB usable) |
| Storage | 256 GB class; `userdata` block device = 230,343,798,784 bytes (≈ 214.5 GiB) |

## Display and battery

| Component | Value |
| --- | --- |
| Panel | `M1_S6E3FAE_AMS627LW01` (from kernel cmdline) |
| Resolution | 1080 × 2340 |
| Density | 480 (≈ 409.4 dpi) |
| Refresh | up to 120 Hz (`renderFrameRate 120.00002`) |
| Supported refresh rates | 120, 80, 60, 48, 40, 34.29, 30, 26.67, 24, 21.82, 20 Hz |
| HDR | HDR types 2, 3, 4; max luminance 1275 nits |
| Corners | Rounded, radius 84 px; centered top cutout |
| Battery design capacity | 4,300,000 µAh (4300 mAh) |

## Android build / vendor details

- System: Android 17 (API 37), security patch `2026-11-05`, build `CP2A.260605.016`.
- Vendor: `ro.vendor.build.fingerprint=samsung/m1qsqw/m1q:16/BP2A.250605.031.A3/S942USQS6BZK4:user/release-keys`
  (vendor built from the Android 16 QPR branch, API level `202504`).
- `ro.product.first_api_level=36`, `ro.board.first_api_level=202504`.
- Firmware/baseband package: `S942USQS6BZK4`.
- Root observed: KernelSU (`u:r:ksu:s0`), used only to read partitions.

## Partition layout

### Dynamic partitions (inside `super`)

`super` block device: **22,544,384,000 bytes** (physical block size 4096, alignment 1,048,576).
Metadata: version 10.2, 3 copy slots, max 65,536 bytes each, `virtual_ab_device` flag.
Group `qti_dynamic_partitions` max size: **22,540,189,696 bytes**.

| Partition | Stock size (bytes) | Stock filesystem |
| --- | ---: | --- |
| `system` | 9,023,598,592 | ext4 |
| `vendor` | 3,705,483,264 | erofs |
| `product` | 1,586,860,032 | erofs |
| `system_ext` | 194,457,600 | erofs |
| `odm` | 245,985,280 | erofs |
| `vendor_dlkm` | 41,615,360 | erofs |
| `system_dlkm` | 8,343,552 | erofs (super metadata reported ext4; image validates as erofs) |

Also present: default group `dyndata`, virtual-A/B snapshot `*-cow` partitions on slot `_b`.

The port changes the first three ext4 partitions to Evolution X images, so the resized sizes
in the port are: `system` 911,187,968; `system_ext` 1,207,586,816; `product` 2,861,871,104.
All other dynamic partitions keep stock sizes (total port ≈ 8.98 GB, fits in the 22.5 GB super).

Live dump: [partition-layout.txt](partition-layout.txt).

### Physical boot chain and firmware partitions (slot `_b`)

| Partition | Size (sectors) | Size (bytes) | Notes |
| --- | ---: | ---: | --- |
| `boot_b` | 197,504 | 101,122,048 | Android boot v4, S26 kernel (43,305,472 bytes) |
| `init_boot_b` | 16,384 | 8,388,608 | Android boot v4, generic ramdisk + init |
| `vendor_boot_b` | 262,144 | 134,217,728 | vendor boot v4, DTB + vendor ramdisk + recovery fragment |
| `dtbo_b` | 40,960 | 20,971,520 | 57 DTBO entries |
| `vbmeta_b` | 256 | 131,072 | stock AVB metadata |
| `vbmeta_system_b` | 128 | 65,536 | stock AVB metadata |
| `prism_b` | 819,200 | 419,430,400 | EROFS overlays / Samsung product data |
| `optics_b` | 40,960 | 20,971,520 | EROFS camera configuration |
| `apnhlos_b` | 305,896 | 156,618,752 | VFAT, modem firmware mount |
| `modem_b` | 409,600 | 209,715,200 | VFAT, modem image |
| `dsp_b` | 151,552 | 77,594,624 | ext4, DSP firmware |
| `soccp_b` | 16,392 | 8,392,704 | VFAT, SoC co-processor firmware |
| `pvmfw_b` | 2,048 | 1,048,576 | Android boot image v3, protected VM firmware |
| `qtvm_dtbo_b` | 10,240 | 5,242,880 | DTBO, 27 entries |
| `userdata` | 449,890,232 | 230,343,798,784 | f2fs, encrypted |
| `metadata` | 131,072 | 67,108,864 | f2fs |
| `cache` | 81,920 | 41,943,040 | ext4 |

There are 153 by-name entries in total. `efs`, `persist`, `modemst*`, and `userdata` are
device-unique and are intentionally not dumped or included in the release.

## Stock mount layout (from vendor fstab)

| Mount | Dev | Type | Flags |
| --- | --- | --- | --- |
| `/system` | logical `system` | erofs / f2fs / ext4 | `wait,slotselect,logical,first_stage_mount` |
| `/system_ext` | logical `system_ext` | erofs | `wait,slotselect,logical,first_stage_mount` |
| `/product` | logical `product` | erofs | `wait,slotselect,logical,first_stage_mount` |
| `/vendor` | logical `vendor` | erofs | `wait,slotselect,logical,first_stage_mount` |
| `/vendor_dlkm` | logical `vendor_dlkm` | erofs | `wait,slotselect,logical,first_stage_mount` |
| `/system_dlkm` | logical `system_dlkm` | erofs / f2fs / ext4 | `wait,slotselect,logical,first_stage_mount` |
| `/odm` | logical `odm` | erofs | `wait,slotselect,logical,first_stage_mount` |
| `/prism` | `prism` | erofs | `nofail,slotselect,overlay=on` |
| `/optics` | `optics` | erofs | `nofail,slotselect,overlay=on` |
| `/vendor/firmware_mnt` | `apnhlos` | vfat | `wait,slotselect` |
| `/vendor/firmware-modem` | `modem` | vfat | `wait,slotselect` |
| `/vendor/soccp_firmware` | `soccp` | vfat | `wait,slotselect` |
| `/vendor/dsp` | `dsp` | ext4 | `wait,slotselect,overlay=on` |
| `/mnt/vendor/vm-persist` | `vm-persist` | ext4 | `nofail,check` |

Stock flags also carry `avb` / `avb_keys` on most entries; the ported `vendor_boot`
removes them.
