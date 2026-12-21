# E-032 logs — ECC polling delay single-variable build (2026-12-21)

- Baseline: Hadenix 4.4.147 `02656cbf2b9dfde4bbfc8fe584a02e25943d2144` + patches 0001..0010 in `/home/drq-b/projects/qin2pro/clean-e032`.
- Toolchain: LineageOS AOSP GCC 4.9 (`aarch64-linux-android-4.9`). Build: `-j$(nproc) Image modules`, `LOCALVERSION=`, fixed `KBUILD_BUILD_TIMESTAMP/USER/HOST/VERSION` as in `e032_build.sh`.
- Result: `BUILD_RC=0 WARNINGS=0 ERRORS=0`; Image sha `7c0c8222…`, Image.gz sha `fdbe419c…`, vmlinux sha `62b7ae4e…`, resolved config sha `281b6eab…` (same as E-026/E-028/E-029).
- Single variable: `e032_vs_e029_focaltech_flash.diff` shows only `msleep(20)` -> `msleep(1)` at `focaltech_flash.c:143`; `pram_write_init_disasm_e029_vs_e032.txt` shows only instruction `ffffff800861d1e4` (`mov w0,#0x14` -> `mov w0,#0x1`) changed; `image_cmp_e029.txt` has 122 differing Image bytes (immediate encoding 2 B + 50 path-string pairs 100 B + 20 B GNU build-id).
- `vmlinux.nm` (4,046,601 B): symbol name/address/type set comparison against `logs/E-029/vmlinux.nm` shows 95,682 lines / 93,513 unique names each, 0 missing/extra, 0 address/type diffs.
- Scope: build/static only. No module load, boot, touch probe/IRQ/coordinates/upgrade test, boot.img repack, or device write/flash/reboot; runtime NOT_TESTED.
- Large products remain on VM `/home/drq-b/projects/qin2pro/out/E-032/` and `/home/drq-b/projects/qin2pro/out/e032-ecc/`; not committed. `e032_build.sh` and the compared disassembly were copied from `qin2pro-local/work/e032/`; `pram_write_init_disasm_e029_vs_e032.txt` was CRLF-normalized to LF.
