# E-040 logs — STK delay clamp / FIR reset build

Complete text artifacts collected from VM `$PROJECT_OUT/E-040` after the successful clean-e040 build (Hadenix 02656cbf + patches 0001..0015, GCC 4.9, 0 warnings / 0 errors).
- `build.log`, `defconfig.log`, `olddefconfig.log`, `worktree-add.log`: final successful clean build transcript; `e040_build.sh`: script executed on VM (sha256 c1778161a9afbf6c4234846d035002b697bc341a0e3a718ae246f03dc24f7fa2).
- `resolved.config`, `config_vs_e039.diff` (empty), `resolved-stk-line.txt`: config identical to E-039 (109,209 B, sha256 2289553f…; CONFIG_INPUT_STK3X3X=y at line 1620).
- `vmlinux.nm`, `nm-name-type.txt`, `e039-nm-name-type.txt`, `symbols_added_vs_e039.txt` (empty), `symbols_removed_vs_e039.txt` (empty), `stk-symbols.txt`: 96,060-line symbol table; symbol name/type delta 0; address layout shifted for 12,812 unique entries after delay_store grew 12 B (stk_send_store ffffff800863c3b8 → ffffff800863c3c4).
- `stock_stk_als_delay_store.dis`, `stock_stk_als_delay_show.dis`, `e039_stk_als_delay_store.dis`, `e040_stk_als_delay_store.dis`, `e040_stk_als_delay_show.dis`, `stock_stk3x3x_get_als_reading.dis`: objdump address-range disassemblies from stock 12117 ELF and candidate vmlinux images; the last confirms FIR field offsets +632/+636/+640 on stock.
- `modules-info.txt`, `modules-list.txt`, `source-diff-stat.txt`, `kernel-release.txt`, `sha256sums.txt`: module metadata, cumulative tree diff stat (0001..0015 vs baseline, 21 files) and hashes.

Large Image/Image.gz/vmlinux binaries remain on VM at `/home/drq-b/projects/qin2pro/out/E-040` and `.../out/e040-stk`; only sizes/hashes are recorded here.
Note: `delay-patch-diff.txt` (154,482 B full-new-file diff due to intent-to-add index) was deliberately not imported; the authoritative minimal patch is `kernel/patches/0015-align-stk-delay-and-fir-reset.patch` (717 B).
