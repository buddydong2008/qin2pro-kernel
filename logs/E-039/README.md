# E-039 logs — STK3x3x ALS/PS port build

Complete build/result artifacts collected from VM `$PROJECT_OUT/E-039` after the successful clean-e039 build (GCC 4.9, 0 warnings/0 errors).
- `build.log`, `defconfig.log`, `olddefconfig.log`, `worktree-add.log`: transcript of the final successful build (earlier failed compile logs were overwritten).
- `resolved.config`, `config_vs_e038.diff`, `resolved-stk-line.txt`: resolved config and single-line delta vs E-038 (+`CONFIG_INPUT_STK3X3X=y` at line 1620).
- `vmlinux.nm`, `nm-name-type.txt`, `e038-nm-name-type.txt`, `symbols_added_vs_e038.txt`, `symbols_removed_vs_e038.txt`, `stk-symbols.txt`: symbol table and raw type/name delta (220 added lines, of which 218 unique name/type; removed 0).
- `modules-info.txt`, `modules-list.txt`, `source-diff-stat.txt`, `kernel-release.txt`, `sha256sums.txt`: module metadata, cumulative tree diff stat (patches 0001..0014 vs baseline) and hashes.
- `e039_build.sh`: build script executed on the VM (copy of `/tmp/e039_build.sh`).

Large Image/Image.gz/vmlinux binaries remain on the VM at `/home/drq-b/projects/qin2pro/out/E-039` and `.../out/e039-stk`; only hashes/sizes are recorded here.
