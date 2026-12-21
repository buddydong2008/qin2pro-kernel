# logs/E-034 — E-034 单变量构建记录

- 实验：E-034（baseline 02656cbf2b9dfde4bbfc8fe584a02e25943d2144 + patches 0001..0011，GCC 4.9，VM los-b1）。
- 唯一变量：`CONFIG_SPI_SPIDEV=y`（`qin2pro_fts_v22_defconfig` 行 1755 / resolved 行 1762）。
- 结果：`BUILD_RC=0`、`WARNINGS=0`、`ERRORS=0`，release 4.4.147；resolved config 仅 1 行与 E-032 不同。
- 产物哈希：`Image` 9d6e0cc84ce0bd349db6a1e58d98215ef9328c2f2070daa63e6ce08d834177e4（17,269,344 B）；`Image.gz` f444eb00db495ee533948b2e37666150ea52d933a8d49da9d75f12bfc2b78556（6,986,179 B）；`vmlinux` a9b3eac8a303b216b2ec3299b9540a3584d6001586744f797b018a2abad18106（192,738,288 B）。
- 说明：首次构建使用的是追加式旧补丁，`defconfig.log` 出现 `override: reassigning to symbol SPI_SPIDEV`。已改为替换式补丁 0011（sha256 `1d221f0f...`）并用 clean-e034 重跑；本目录保存的是重跑后的干净日志，产物哈希与首轮一致。旧补丁不再使用。
- 文件：`build.log`、`defconfig.log`、`olddefconfig.log`、`resolved.config`、`vmlinux.nm`、`spidev-symbols.txt`、`symbols_added_vs_e032.txt`、`symbols_removed_vs_e032.txt`、`config_vs_e032.diff`、`resolved-spidev-line.txt`、`defconfig-spidev-line.txt`、`modules-info.txt`、`modules-list.txt`、`source-diff-stat.txt`、`kernel-release.txt`、`sha256sums.txt`（VM 路径原始哈希）、`e034_build.sh`、`image_cmp_e032_summary.txt`、`SHA256SUMS`（本目录校验）。
- 排除：`E-034/Image`、`Image.gz`、`vmlinux` 大二进制在 VM `/home/drq-b/projects/qin2pro/out/E-034` 与 `out/e034-spidev`；完整 163 MB `image_cmp_e032.txt` 仅在私有 `C:/Users/drq-b/dsh/qin2pro-local/work/e034/remote/E-034/`，本目录只保存统计摘要与哈希。
- 未做：实机测试、spidev probe/传输、重封 boot、刷写/重启；runtime NOT_TESTED。
