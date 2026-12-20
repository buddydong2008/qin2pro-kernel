# E-022 logs — FTS V2_2 touch build (2026-12-20 UTC / 2026-12-21 CST)

- Build source: Hadenix 4.4.147 @02656cbf2b9dfde4bbfc8fe584a02e25943d2144 + 0001/0002/0003 + 0004 (clean-e022).
- Defconfig: `kernel/configs/qin2pro_fts_v22_defconfig` (only FTS_V2_2=y and FTS_V3=n changed vs qin2pro_aw87339_defconfig); VM arch config sha256 `8bd9d5cfb5df1baa77a62790114ae71881f2a2ac97a3f259c799597b408ca951`.
- Toolchain: LineageOS aarch64 GCC 4.9.x 20150123; `ARCH=arm64`, `LOCALVERSION=`, fixed KBUILD_BUILD_TIMESTAMP/USER/HOST/VERSION; `make O=... qin2pro_fts_v22_defconfig`, `olddefconfig`, `make -j$(nproc) Image modules`.
- Result: BUILD_RC=0, WARNINGS=0, ERRORS=0, release 4.4.147.
- Large Image/Image.gz/vmlinux remain in VM `/home/drq-b/projects/qin2pro/out/E-022/` and `/home/drq-b/projects/qin2pro/out/e022-v22/`; only text logs and vmlinux.nm are copied here.
- `e022_disasm_cmp_v3_ft8006p.txt` compares stock 12117 against the existing V3 E-010 build (its script labels the second column `v22_range`; that label is a script artifact).
- No device access, flashing, reboot, or runtime test was performed.