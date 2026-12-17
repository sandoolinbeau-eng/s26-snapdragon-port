# Evolution X 17.0 — Galaxy S26 Snapdragon Port (`m1q` / SM-S942U)

Binary port of **Evolution X 17.0 (EvolutionX-17.0-20261202-dm1q-12.4-Official)** from the
Galaxy S23 (`dm1q`, SM-S911B) to the **Samsung Galaxy S26 Snapdragon** (`m1q`, SM-S942U,
Qualcomm `canoe` / SM8850).

> Status: **built, not boot-tested**. Intended to be used inside OneOS, where bootloader /
> AVB enforcement is bypassed. See [docs/port-notes.md](docs/port-notes.md).

## Download

GitHub cannot hold files over 100 MB in normal git history, so the ROM and raw images are
attached as **split release assets** (each part is under GitHub's 2 GiB asset limit).

Release page: **https://github.com/sandoolinbeau-eng/s26-snapdragon-port/releases/tag/v1.0**

### Quick reassembly

```sh
# Flashable OTA zip (6.36 GB, 4 parts)
cat EvolutionX-17.0-20261202-m1q-12.4-S26-Snapdragon-Port.zip.part-* \
  > EvolutionX-17.0-20261202-m1q-12.4-S26-Snapdragon-Port.zip

# Large raw images (2 parts each)
cat vendor.img.part-*  > vendor.img
cat product.img.part-* > product.img
```

Then verify with [docs/checksums.txt](docs/checksums.txt):

```sh
sha256sum -c checksums.txt
```

Some files are available both as raw images and inside the OTA zip; the zip contains the
boot chain plus all seven logical partitions (`system`, `system_ext`, `product`, `vendor`,
`odm`, `vendor_dlkm`, `system_dlkm`). Physical stock firmware partitions are attached
separately under `firmware/` because the OTA zip does not overwrite them.

## Repository layout

| Path | Contents |
| --- | --- |
| [docs/hardware.md](docs/hardware.md) | Galaxy S26 Snapdragon hardware, firmware, partition layout |
| [docs/port-notes.md](docs/port-notes.md) | What was changed, how the port works, limitations |
| [docs/oneos.md](docs/oneos.md) | Notes on consuming the images in OneOS |
| [docs/partition-layout.txt](docs/partition-layout.txt) | Live `super` metadata dump from the device |
| [docs/device-props.txt](docs/device-props.txt) | Selected property values from the target |
| [docs/checksums.txt](docs/checksums.txt) | SHA-256 of every release artifact |
| [patches/fstab.qcom](patches/fstab.qcom) | Patched S26 vendor_boot first-stage fstab |
| [scripts/](scripts/) | Extraction, build.prop patching, and OTA packaging scripts |

## Port summary

| Component | Source |
| --- | --- |
| `system`, `system_ext`, `product` | Evolution X 17.0 (`dm1q`) ext4 images, build.prop patched to `m1q` / `SM-S942U` |
| `vendor`, `odm`, `vendor_dlkm`, `system_dlkm` | Stock Galaxy S26 SM-S942U (slot `_b`) |
| `boot`, `init_boot`, `dtbo`, `vbmeta`, `vbmeta_system` | Stock Galaxy S26 SM-S942U (slot `_b`) |
| `vendor_boot` | Stock Galaxy S26 SM-S942U (slot `_b`), repacked with patched fstab |
| `prism`, `optics`, `apnhlos`, `modem`, `dsp`, `soccp`, `pvmfw`, `qtvm_dtbo` | Left stock on device; raw dumps attached for OneOS/self-contained use |

`vendor_boot` fstab changes:
- removed every `avb`, `avb=...` and `avb_keys=...` flag;
- added `ext4` entries for `system_ext` and `product` (Evolution X uses ext4; stock S26
  fstab only listed erofs for those);
- retained the stock S26 kernel, DTB, first-stage init, vendor modules and firmware mounts.

The OTA package uses an op-list and `super_empty.img` built for the S26 `qti_dynamic_partitions`
super (virtual A/B, 3 metadata slots, 22,544,384,000-byte super).

## Caveats

- Not flashed or boot-tested on the phone; no guarantee it boots in its current state.
- Unsigned; stock `vbmeta` does not cover the modified `vendor_boot` or Evolution X logical
  partitions. Expect AVB/verity failures unless verification is bypassed (OneOS) or disabled.
- Built from proprietary Samsung firmware and Evolution X files. No license is granted;
  use only with hardware you own and in compliance with applicable law.
- `efs`, `persist`, `modemst*`, and `userdata` are intentionally **not** dumped — they carry
  device-unique IMEI/calibration/encryption data.

## Credits

- Evolution X team and `dm1q` maintainers for the source ROM.
- Topjohnwu / Magisk for `magiskboot`.
- AOSP `liblp` tools (`lpmake`), `e2fsprogs`, `erofs-utils`.
