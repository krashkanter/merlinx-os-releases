# lineage-24.0-20261117-server-r2: USB Ethernet and Wi-Fi-only variant

**Untested on a device.** Both images were built and statically verified on a PC on 2026-11-23. They have never been flashed or booted. Use [lineage-24.0-20261117-server](https://github.com/krashkanter/merlinx-os-releases/releases/tag/lineage-24.0-20261117-server) unless you need one of the changes below, and keep its images at hand for rollback.

Redmi Note 9 (`merlinx`, product `merlin`, MT6768). Base: **`lineage-24.0-20261117-nightly-merlinx-signed.zip`**, Android 17; flash only over that exact nightly.

## Changes from lineage-24.0-20261117-server

| Image | Change |
| --- | --- |
| `server-boot.img` | Kernel rebuilt with `CONFIG_USB_RTL8152=y` (Realtek RTL8152/8153 USB Ethernet). That is the only configuration difference. Official ramdisk, DTB and boot header unchanged. |
| `system_ext-services.img` | Adds `/etc/permissions/merlinx-no-telephony.xml`, which declares the device has no telephony features. **Intended to disable calls, SMS and mobile data.** All 3637 existing entries are unchanged. |

The images are independent; either can be flashed alone. The driver alone does not guarantee that a given dock works, and USB host mode may need separate handling.

## Requirements, flashing and rollback

Everything in the [main instructions](../README.md) applies: unlocked bootloader, vbmeta flag `1`, unsigned AVB footers, and the pre-provisioned services. Flash `boot` in bootloader fastboot and `system_ext` only in fastbootd with `is-userspace: yes`. To roll back, flash the matching image from `lineage-24.0-20261117-server`.

```sh
sha256sum -c SHA256SUMS
gzip -dk server-boot.img.gz system_ext-services.img.gz
sha256sum -c SHA256SUMS.images
```

## Source

The kernel source asset is the same archive as in `lineage-24.0-20261117-server` (upstream `6fbdf4e6800ab732f8f132cd3eca05b26e357255` plus `merlin-server.config`). Add [merlin-usb.config](source/merlin-usb.config) to `arch/arm64/configs/vendor/` and build with [build-server-kernel-usb.sh](source/build-server-kernel-usb.sh); the resolved configuration is [merlinx-server-usb-kernel.config](source/merlinx-server-usb-kernel.config), identical to the one embedded in the kernel. [build-images.py](source/build-images.py) records the packaging, with machine-specific paths replaced by `WORKSPACE`. The script copies an existing `kernel-clang` build directory and expects the Lineage layout described in the main README.

Records: [PROVENANCE.json](PROVENANCE.json), [validation.json](validation.json), [credits](../CREDITS.md).
