# Qin 2 Pro TWRP device tree overlay

This directory is a text-only reconstruction of the TWRP device tree that
matches the booted Qin 2 Pro TWRP recovery image.  The matching public tree is
https://github.com/depesh1977/Xiaomi-Qin-2, directory `Qin/qin2pro`, commit
`5365714a2194757ef29e0d7323f73803dab2deec` (2021-01-25).

The public repository contains proprietary prebuilt binaries (`prebuilt/zImage`,
`prebuilt/dtbo`, `recovery/root/sbin/sprd_vibrator.ko`, and the keymaster
blobs under `recovery/root/vendor/lib64/`).  Those binaries are intentionally
kept out of this repository.  To assemble a buildable device tree, start from a
private copy of the upstream tree and overlay the files here:

```sh
cp -a /path/to/Xiaomi-Qin-2/Qin/qin2pro /path/to/twrp/device/Qin/qin2pro
cp -a qin2pro-kernel/device/twrp/Qin/qin2pro/. /path/to/twrp/device/Qin/qin2pro/
```

The overlay replaces only the broken USB init (`recovery/root/init.recovery.usb.rc`)
and changes `system.prop`'s default `sys.usb.config` from `mtp` to `adb`.
The rest of the text configuration matches the upstream commit.  TWRP's
`recovery/root` overlay is copied into the recovery ramdisk by the recovery
build (verified against the current ramdisk, which contains
`ueventd.rc`, `vendor/manifest.xml`, and `sbin/load_modules.sh`).

## Matching evidence

- Upstream `prebuilt/zImage` SHA-256:
  `d33c86fad5cb1f025fdbd3a120adc5abf1227aac5779666c068f6d8542b761d4`
  (byte-identical to the kernel extracted from the current Qin 2 Pro recovery).
- Upstream `prebuilt/dtbo` SHA-256:
  `67523e7baa3a6f5a1ccacb52f8844c3c339fd46d83b37909a28ddad19fb155af`
  (byte-identical to the current recovery_dtbo).
- The current recovery ramdisk's `init.recovery.usb.rc` is AOSP 9
  `init.usb.rc` and drives only `/sys/class/android_usb/android0`.  The
  embedded kernel config has `CONFIG_USB_CONFIGFS=y` and no legacy
  `CONFIG_USB_ANDROID`, so that init cannot create the gadget.

## USB fix

The replacement `recovery/root/init.recovery.usb.rc` creates the ConfigFS
gadget, starts `adbd` when `sys.usb.config=adb`, and writes the UDC name
`musb-hdrc.0.auto` only after `sys.usb.ffs.ready=1`.  The UDC name was
observed on the Qin 2 Pro Android system as `sys.usb.controller`; the
kernel names the first MUSB instance `musb-hdrc.0.auto` (`musb_sprd.c`
with `PLATFORM_DEVID_AUTO`).  Runtime verification is still required on
the device.

The recovery image built with this tree is not yet signed with the key embedded
in the current active vbmeta chain; see `handoff/P3-REQUEST.md` and
`research/NOTES-018.md` for the AVB constraints.


## E-052 sensorhub autostart

E-052 adds `recovery/root/sbin/qin2pro_sensorhub.sh` and extends `recovery/root/init.recovery.usb.rc` with an `on boot` trigger for a oneshot service. The script waits for `/data/vendor/sensorhub`, sets the three shub firmware-family parameters with `printf '%s'` (no trailing newline), writes the 241,664-byte `pm_sys` partition to `/proc/pmic/pm_sys`, starts the PM_SYS CM4 (`/proc/pmic/start`), sleeps 3 s and runs `op_download`. Verified on two cold boots in TWRP (research/NOTES-054.md).
