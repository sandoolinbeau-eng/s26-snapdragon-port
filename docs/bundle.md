# Consolidated complete bundle

`EvolutionX-17.0-20261202-m1q-12.4-S26-Snapdragon-Port-Complete-Bundle.zip`
collects the whole release in one archive (a top-level
`EvolutionX-S26-Port-Bundle/` folder):

- `EvolutionX-17.0-20261202-m1q-12.4-S26-Snapdragon-Port.zip` — flashable
  A/B OTA-style ROM zip (logical partitions + boot chain).
- `images/` — raw ext4/Android partition images for the S26 target (`system`,
  `system_ext`, `product`, `vendor`, `odm`, `vendor_dlkm`, `system_dlkm`,
  `boot`, `init_boot`, `vendor_boot`, `dtbo`, `vbmeta`, `vbmeta_system`).
- `images/firmware/` — stock active-slot (`_b`) physical firmware dumps
  (`prism_b`, `optics_b`, `apnhlos_b`, `modem_b`, `dsp_b`, `soccp_b`,
  `pvmfw_b`, `qtvm_dtbo_b`).
- `fstab.qcom`, `super_empty.img`, `README.md`, `docs/`, `patches/`,
  `scripts/`, and `docs/checksums.txt`.

The bundled OTA zip and raw images overlap intentionally: the ZIP is the
flashable package, while the raw images are for tools that flash partitions
individually or need an explicit image mapping. Only the OTA zip needs to be
flashed if using an OTA/recovery updater; raw images are alternatives.

OneOS 0.5.170 cannot process this multi-partition archive as a local image; see
`docs/oneos.md`. Extract it on a computer or use a tool that can handle Android
images/OTA packages. Verify files with `sha256sum -c docs/checksums.txt` from
inside `EvolutionX-S26-Port-Bundle/`.
