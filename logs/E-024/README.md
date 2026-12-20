# E-024 logs — FTS V2_2 with FTS_AUTO_LIC_UPGRADE_EN=1 (2026-12-20 UTC / 2026-12-21 CST)

- Build source: Hadenix 4.4.147 @02656cbf2b9dfde4bbfc8fe584a02e25943d2144 + 0001/0002/0003 (LF-only) + 0004 (clean-e024).
- Single variable vs E-022: `focaltech_config.h` `FTS_AUTO_LIC_UPGRADE_EN` 0 -> 1 (line 204); FTS_AUTO_UPGRADE_EN remains 1 (line 199).
- Defconfig: `kernel/configs/qin2pro_fts_v22_defconfig` (same as E-022).
- Toolchain: LineageOS aarch64 GCC 4.9.x 20150123; `ARCH=arm64`, `LOCALVERSION=`, fixed KBUILD_BUILD_TIMESTAMP/USER/HOST/VERSION.
- Result: BUILD_RC=0, WARNINGS=0, ERRORS=0, release 4.4.147; resolved.config sha256 matches E-022.
- Large Image/Image.gz/vmlinux remain in VM `/home/drq-b/projects/qin2pro/out/E-024/` and `out/e024-lic/`; only text logs, nm, and disassembly excerpts are copied here.
- No device access, flashing, reboot, or runtime test was performed.