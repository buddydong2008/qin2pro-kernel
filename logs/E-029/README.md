# E-029 logs

- 实验：E-029（FT8006P pramboot 与 stock 对齐 + `fts_get_chip_types` 范围反汇编）
- 基线：Hadenix `02656cbf` + 补丁 0001..0009；`qin2pro_fts_v22_defconfig`；GCC 4.9。
- 结果：`BUILD_RC=0 WARNINGS=0 ERRORS=0`；候选 `pb_file_ft8006p` 3,576 B sha256 `c26b1a67…` 与 stock/公开 V1.3 表完全一致；type 0x11 mapping 在 rodata table 中静态验证。
- 复现：`e029_build.sh`；完整证据见 `research/NOTES-029.md`、`research/evidence/2026-12-21/e029_*`。
- 边界：仅云端构建与本地静态反汇编；未加载模块/未启动/未刷写/未重启设备；大镜像 Image/Image.gz/vmlinux 只留 VM `/home/drq-b/projects/qin2pro/out/E-029/` 与 `out/e029-pramboot/`；stock pramboot 二进制本体不入公共仓库。
