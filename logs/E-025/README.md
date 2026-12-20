# E-025 logs — FTS V2_2 FT8006P port + exported fts_crc16_calc_host (2026-12-20 UTC / 2026-12-21 CST)

- Build source: Hadenix 4.4.147 @02656cbf2b9dfde4bbfc8fe584a02e25943d2144 + patches 0001/0002/0003/0004 + 0005 + 0006 (clean-e025).
- Change vs E-024 (patch 0006): add V2_2 `focaltech_flash/focaltech_upgrade_ft8006p.c` (client API port), register `upgrade_func_ft8006p`, export `fts_crc16_calc_host` (renamed from static `fts_pram_ecc_calc_host`), add `FTS_CMD_APP_DATA_LEN_INCELL 0x7A` and flash Makefile entry.
- Defconfig: `kernel/configs/qin2pro_fts_v22_defconfig` (same as E-022/E-024).
- Toolchain: LineageOS aarch64-linux-android-4.9, GCC 4.9.x 20150123 prerelease.
- Environment: `ARCH=arm64 LOCALVERSION= KBUILD_BUILD_TIMESTAMP='2026-12-21 00:00:00 UTC' USER=builder HOST=qin2pro-build VERSION=1`; `make O=out/e025-ft8006p ... Image modules`; `gzip -n -9`.
- Results: BUILD_RC=0 WARNINGS=0 ERRORS=0; resolved.config 109,171 B sha `281b6eab…` (same as E-024); fts_* text symbols 156 (E-024 150 +6); device 82 missing 1 (`fts_resume_work`), extra 75; Image 17,302,112 B sha `b9383078…`; Image.gz 6,999,210 B sha `5c6e8007…`; vmlinux 192,736,056 B sha `f6d9bf73…`.
- Disassembly: five added functions match stock instruction counts/mnemonics; `fts_ft8006p_upgrade_mode` 679 vs 696 ins (mnemonic 93/696, normalized 23) is not instruction-equivalent; pramboot public table 3682 B vs stock 3576 B remains misaligned.
- Boundary: build/static only; no module load, no runtime touch/probe/IRQ/upgrade test, no P3 boot repack, no device connection/write/flash/reboot.
- Files: build.log/defconfig.log/olddefconfig.log/worktree-add.log/source-diff-stat.txt/lic-macro-after.txt/modules-info.txt/modules-list.txt/resolved.config/vmlinux.nm/sha256sums.txt/kernel-release.txt/fts-symbols.txt/dis_cmp.txt + 12 disassembly texts + e025_build.sh + e025_dis.py; large Image/Image.gz/vmlinux remain on VM.
