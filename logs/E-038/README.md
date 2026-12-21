# E-038 logs — SPRD MIR3DA port build

Complete build/result artifacts collected from VM `$PROJECT_OUT/E-038` after the successful clean-e038 build (GCC 4.9, 0 warnings/0 errors).
- `build.log`, `defconfig.log`, `olddefconfig.log`, `worktree-add.log`: build transcript.
- `resolved.config`, `config_vs_e036.diff`, `resolved-mir3da-line.txt`: resolved config and single-line delta vs E-036.
- `vmlinux.nm`, `symbols_added_vs_e036.txt`, `symbols_removed_vs_e036.txt`, `mir3da-symbols.txt`, `nm-name-type.txt`, `e036-nm-name-type.txt`: symbol table and deltas.
- `modules-info.txt`, `modules-list.txt`, `source-diff-stat.txt`, `kernel-release.txt`, `sha256sums.txt`: module metadata and hashes.
- `e038_build.sh`: build script executed on the VM; `run_vm_e038.log` (copied separately in work dir) not stored.

Large Image/Image.gz/vmlinux binaries remain on the VM at `/home/drq-b/projects/qin2pro/out/E-038` and `.../out/e038-mir3da`; only hashes/sizes are recorded here.
