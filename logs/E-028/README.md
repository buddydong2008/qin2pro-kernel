# E-028 logs

E-028：FTS V2_2 增加 FT8006P 芯片配置与 mapping（2026-12-21，仅云端构建/静态）。

- `build.log`：clean-e028（Hadenix 02656cbf + 0001..0008）`qin2pro_fts_v22_defconfig` GCC 4.9 构建日志（BUILD_RC=0，0 warning/0 error）。
- `worktree-add.log` / `defconfig.log` / `olddefconfig.log`：worktree 与配置日志。
- `resolved.config`：109,171 B sha256 `281b6eab…`，与 E-024/E-025/E-026 逐字节相同。
- `chip-config-after.txt` / `chip-mapping-after.txt`：补丁后 `_FT8006P 0x86220811`、`FTS_CHIP_TYPE _FT8006P` 与 mapping type 0x11 行。
- `fts-symbols.txt` / `vmlinux.nm`：符号提取（device/stock 82 个 `fts_*` missing 0；candidate 153；candidate_only 71）。
- `source-diff-stat.txt` / `modules-info.txt` / `modules-list.txt` / `kernel-release.txt`：补丁统计、模块/版本信息。
- `objdump.err` / `candidate_get_chip_types.dis` / `chip_types_disasm_grep.txt`：GCC 4.9 objdump 不支持 `--disassemble=<sym>`，输出为空；不是构建失败。
- `e028_build.sh`：VM 构建脚本；`e028_symbol_diff.txt`：本地符号差输出。
- `sha256sums.txt`：VM 端产物哈希摘要。

边界：大二进制（Image 17,269,216 B、Image.gz 6,981,016 B、vmlinux 192,649,040 B）仅留 VM `/home/drq-b/projects/qin2pro/out/E-028/` 与 `out/e028-chip/`；未加载模块、未运行/启动、未重封 boot、未连接/写/刷写/重启设备；runtime/触摸/升级 NOT_TESTED（C-078/H-039）。
