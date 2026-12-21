# E-041 logs — MIR3DA step/enable reconstruction clean build

Experiment: E-041 (Round 23); date 2026-12-21.
Source: clean-e041 = Hadenix android_kernel_zte_sc9863a 4.4.147 @02656cbf2b9dfde4bbfc8fe584a02e25943d2144 + patches 0001..0016; qin2pro_fts_v22_defconfig; GCC 4.9 on VM los-b1.

Contents:
- build.log, defconfig.log, olddefconfig.log, resolved.config, config_vs_e040.diff, source-diff-stat.txt
- vmlinux.nm, symbols_added_vs_e040.txt, symbols_removed_vs_e040.txt, mir3da-symbols.txt, modules-info.txt, sha256sums.txt, kernel-release.txt
- e041_build.sh (VM build script; run with bash)
- newfuncs-nm-S.txt (candidate nm -S for the 12 new functions), e041_newfuncs.dis (candidate objdump range), e041_stockfuncs.dis (stock 12117 ranges for the 12 functions)

Artifacts (kept on VM, not committed): Image 17,354,848 B, Image.gz 7,022,384 B, vmlinux 193,169,200 B, leds ko 266,352 B, vibrator ko 234,280 B; hashes in e041_build_summary.txt.
Result: BUILD_RC=0, WARNINGS=0, ERRORS=0, release 4.4.147; runtime NOT_TESTED.