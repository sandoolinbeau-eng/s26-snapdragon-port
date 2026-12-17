# Evolution X 17.0 — Galaxy S26 Snapdragon port (v1.0)

Binary port of Evolution X 17.0 `dm1q` (Galaxy S23) to **SM-S942U / m1q / canoe**
(Galaxy S26 Snapdragon, Qualcomm SM8850).

**Status:** built, not flashed/boot-tested. For OneOS / verification-bypassed use.

## Assets

- `EvolutionX-17.0-20261202-m1q-12.4-S26-Snapdragon-Port.zip.part-00..03` — flashable
  OTA-style zip, split into 4 parts (<2 GiB each). Reassemble:
  `cat EvolutionX-17.0-20261202-m1q-12.4-S26-Snapdragon-Port.zip.part-* > EvolutionX-17.0-20261202-m1q-12.4-S26-Snapdragon-Port.zip`
- Raw partition images (slot `_b`): `system.img`, `system_ext.img`, `product.img.part-00/01`,
  `vendor.img.part-00/01`, `odm.img`, `vendor_dlkm.img`, `system_dlkm.img`, `boot.img`,
  `init_boot.img`, `vendor_boot.img` (fstab-patched), `dtbo.img`, `vbmeta.img`,
  `vbmeta_system.img`
- Stock physical firmware dumps (`_b`): `prism_b.img`, `optics_b.img`, `apnhlos_b.img`,
  `modem_b.img`, `dsp_b.img`, `soccp_b.img`, `pvmfw_b.img`, `qtvm_dtbo_b.img`
- `super_empty.img` (target liblp metadata), `fstab.qcom` (patched vendor_boot fstab)

Reassemble split images with:

```sh
cat product.img.part-* > product.img
cat vendor.img.part-*  > vendor.img
```

Verify with `docs/checksums.txt` from the repository (`sha256sum -c`).

See the repository README and `docs/` for hardware info, port notes, limitations and
OneOS usage.
