# logs/E-013 — E-013 补丁 clean replay 与确定性构建日志

来源：VM los-b1 `/home/drq-b/projects/qin2pro/`；小文件归档到 `qin2pro-local/work/e013-small.tgz`、`qin2pro-local/work/e013-same-small/`、`qin2pro-local/E-013/`。

- 跨 O 目录 e013-clean-1 / e013-clean-2：`build-1.log`、`build-2.log`、`defconfig-1/2.log`、`olddefconfig-1/2.log`、`resolved.config`、`sha-build1.txt`、`sha-build2.txt`、`source-hashes.txt`、`clean-tree-diffstat.txt`、`config-vs-e010.diff`、`kernel-release.txt`、`key-symbols.txt`、`modules-info.txt`、`modules-list.txt`。
- 同 O 路径 e013-same 连续两轮：`same-path-build-1/2.log`、`same-path-defconfig-1/2.log`、`same-path-olddefconfig-1/2.log`、`same-path-resolved-1/2.config`、`same-path-sha-1.txt`、`same-path-sha-2.txt`、`same-path-sha-diff.txt`。
- 说明：`same-path-sha-diff.txt` 的 `SAME_PATH_ALL_SHA_DIFF` 是文件名标签 `Image-1.gz`/`Image-2.gz` 造成的误报；全部 64 位哈希在 `same-path-sha-1.txt` 与 `same-path-sha-2.txt` 中逐项一致（见 `research/evidence/2026-12-19/e013_same_path_repro.txt`）。`config-vs-e010.diff` 为空文件（0 B），表示 resolved config 与 E-010 完全相同。
- 私有大文件 Image/Image.gz/vmlinux.nm 不在仓库；摘要见 `research/evidence/2026-12-19/e013_build_summary.txt`、`e013_cross_dir_diff.txt`。
