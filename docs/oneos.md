# Using the port in OneOS

## Important: OneOS 0.5.170 cannot import this port ZIP directly

The OneOS Android app (inspected build `0.5.170`) does **not** have a general
multi-partition Android ROM ZIP importer:

- Its local image picker (`OpenGz`) accepts a single `.img.gz` and `PrepareJob`
  unpacks it with `GZIPInputStream`. `ImageIdentifier` then requires the file to
  match one of OneOS's built-in catalog images by exact size and SHA-256. This
  port is neither a single system image nor a catalog entry, so OneOS will reject
  it as "Not a OneOS image" or "Damaged".
- The `.tar.zst` picker belongs to the OneiOS Apple/iOS image-set flow
  (`manifest.json` + APFS images), not Android.
- The only ZIP picker in OneOS is the guest-runtime module importer, limited to
  runtime module ZIPs (at most 512 MiB) that are not flashed as a system.

Therefore the consolidated `Complete-Bundle.zip` is for **transfer, archival,
manual flashing, or flashing tools that understand Android images/OTA ZIPs**.
It cannot be selected in OneOS and made to boot as a local image. Putting the
port in one ZIP does not change what OneOS's picker accepts. A OneOS-runnable
build would need to be a single image in a format the app supports (for example
a catalog `.img.gz` GSI) or OneOS itself would need a custom multi-partition
importer.

OneOS builds differ in how they import guest images, so this page documents the artifacts
rather than claiming a specific menu path.

## Recommended input: raw partition images

The raw images match this phone's stock S26 (`m1q`, slot `_b`) partition names and sizes.
If OneOS asks for partition images, map them as follows (strip `_b.img` for images that
are named with the slot suffix):

| Target slot | Logical / physical partition | Release file |
| --- | --- | --- |
| `_b` | `system` (logical) | `system.img` |
| `_b` | `system_ext` (logical) | `system_ext.img` |
| `_b` | `product` (logical) | `product.img` |
| `_b` | `vendor` (logical) | `vendor.img` |
| `_b` | `odm` (logical) | `odm.img` |
| `_b` | `vendor_dlkm` (logical) | `vendor_dlkm.img` |
| `_b` | `system_dlkm` (logical) | `system_dlkm.img` |
| `_b` | `boot` | `boot.img` |
| `_b` | `init_boot` | `init_boot.img` |
| `_b` | `vendor_boot` | `vendor_boot.img` (fstab-patched) |
| `_b` | `dtbo` | `dtbo.img` |
| `_b` | `vbmeta` | `vbmeta.img` |
| `_b` | `vbmeta_system` | `vbmeta_system.img` |
| `_b` | `prism` | `firmware/prism_b.img` |
| `_b` | `optics` | `firmware/optics_b.img` |
| `_b` | `apnhlos` | `firmware/apnhlos_b.img` |
| `_b` | `modem` | `firmware/modem_b.img` |
| `_b` | `dsp` | `firmware/dsp_b.img` |
| `_b` | `soccp` | `firmware/soccp_b.img` |
| `_b` | `pvmfw` | `firmware/pvmfw_b.img` |
| `_b` | `qtvm_dtbo` | `firmware/qtvm_dtbo_b.img` |

`super_empty.img` is the matching liblp skeleton for `super` (virtual A/B, 3 slots,
`qti_dynamic_partitions`); `fstab.qcom` is the patched first-stage fstab inside
`vendor_boot.img`.

## Using the OTA zip

The release asset
`EvolutionX-17.0-20261202-m1q-12.4-S26-Snapdragon-Port.zip` is a recovery/A-B OTA-style
package. It expects an S26 super layout and a recovery/updater that understands
`update_dynamic_partitions` and `block_image_update`. If OneOS accepts an Evolution X OTA
zip, use it directly after reassembling the 4 `.part-*` files. Otherwise use the raw
images above.

## What to keep from stock / what not to import

- Physical firmware (`prism`, `optics`, `apnhlos`, `modem`, `dsp`, `soccp`) is included
  for a self-contained guest. If the guest can access the phone's live stock firmware
  partitions, those copies are equivalent and can be left as-is.
- Do **not** import `efs`, `persist`, `modemst*`, or `userdata` from another device or
  from this release (they are not included). `efs`/`persist` carry IMEI/calibration and
  `userdata` carries encryption keys.
- First boot on a ported system should use clean `/data` (format data / fresh guest
  data image). Booting Evolution X over an existing One UI encrypted `/data` will fail
  to decrypt and can bootloop.
- Expect the first boot to take several minutes.

## If it fails to boot

Collect `last_kmsg` / pstore console log and `logcat` if adb comes up. The most likely
early failures are:
1. fstab/verity enforcement still active (check that `vendor_boot.img` is the patched one
   from this release, not the stock `vendor_boot_b.img`).
2. physical firmware partitions missing in an isolated guest (`apnhlos`/`modem` cause
   vendor init failures; `prism`/`optics` cause overlay/camera issues).
3. SELinux/VINTF denials in logcat from mixing Android 17 framework with the S26 vendor.
