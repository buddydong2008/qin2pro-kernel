# Qin 2 Pro Bootloop Rescue (Magisk module prototype)

> **Scope warning:** this module runs only after Android init + Magisk reach
> `post-fs-data` (after `/data` mounts). If the kernel panics/hangs before
> userspace, or `/data` fails to mount, the counter never increments and this
> module does not trigger fallback. It does not cover E-043-style kernel boot
> failures; bootloader-level coverage requires U-Boot bootcount support.

Userspace/Magisk-layer bootloop fallback: count early boot attempts; after
`QIN2PRO_RESCUE_MAX_BOOTS` (default 3) attempts without `sys.boot_completed=1`
plus a stability window, write Android BCB command `boot-recovery` into
`misc` and reboot. Stock U-Boot's `get_recovery_message()` reads `misc` and
boots the recovery partition (E-042 TWRP with automatic USB ADB).

## Files
- `post-fs-data.sh`: increment counter, trigger BCB + reboot at threshold.
- `service.sh`: wait for `sys.boot_completed=1`, wait 60 s, reset counter.

## Safety
- Backs up the whole 1 MiB `misc` partition to
  `/data/adb/qin2pro-rescue/misc.backup` before first write.
- Writes only the first 32-byte BCB command field; reads back 13 bytes and
  verifies `boot-recovery` before rebooting.
- Counter/log live under `/data/adb/qin2pro-rescue/`; no boot/recovery image
  or vbmeta modification.

## Coverage and limits
- Covers Android userspace/framework boot loops that reach Magisk
  `post-fs-data` (after /data mounts).
- Does not cover kernel panic/hang before userspace, or failure to mount
  /data. Bootloader-level coverage needs U-Boot bootcount support.
- Stock U-Boot string scan shows `bootcmd=cboot normal`, `bootdelay=0`,
  `get_recovery_message`/`set_recovery_message`, `boot-recovery`, and no
  `bootcount`/`altbootcmd`; a bootloader-level fallback requires U-Boot
  modification and bootloader partition write authorization.

## Install (after explicit device authorization)
1. Zip this directory as a Magisk module (module.prop at zip root).
2. Install via Magisk or TWRP; reboot Android.
3. Inspect `/data/adb/qin2pro-rescue/rescue.log`; counter file is `boot_count`.

Test without waiting for real bootloop: temporarily set
`QIN2PRO_RESCUE_MAX_BOOTS=1` in a test copy and verify the BCB write/readback
and that TWRP boots; restore `misc.backup` if needed.
