# E-030 logs — FT8006P 反汇编与 struct 布局对照（2026-12-21）

来源：VM los-b1（johnsmith 账号/project cloud-engine-4999，`cloud-idle/project-build.sh --project qin2pro`）
`/home/drq-b/projects/qin2pro/work/e030/out/`，由 `e030_extract.py` 用 GCC 4.9 `aarch64-linux-android-nm -S` + `objdump -d --start-address/--stop-address` 与 `objdump -s` 生成。

- `stock_fts_ft8006p_*.dis`：stock 12117 vmlinux（`stock_12117_vmlinux.elf`）5 个 FT8006P 函数反汇编；
- `cand_fts_ft8006p_*.dis`：E-029 候选 vmlinux（`out/e029-pramboot/vmlinux`，sha `5fd6ac67…`）同名函数；
- `stock_upgrade_func_ft8006p.hex` / `cand_upgrade_func_ft8006p.hex`：struct 0x88 B dump（stock 基址 `ffffff80090a7850`，candidate `ffffff8009091da0`）；
- `e030_extract.py`：远端提取脚本，保留可复现命令/参数；
- 对照结果见 `research/evidence/2026-12-21/e030_ft8006p_static_compare.txt` 与 `scripts/ft8006p_upgrade_compare.py`。

边界：仅静态反汇编/二进制 dump；未构建新内核、未加载模块、未运行/连接/写/刷写/重启设备；runtime NOT_TESTED。
