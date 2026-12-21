# E-031 logs — FT8006P 升级入口链静态对照（2026-12-21）

- 输入：stock 12117 ELF（私有 `qin2pro-local/work/e027/stock_12117_vmlinux.elf`，sha256 `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3`）与 E-029 候选 vmlinux（sha256 `5fd6ac677b9cf39571d29dad40ba6bd31e390352e6e3c0d48d513ba6283f1fb3`）。
- 反汇编范围（GCC 4.9 aarch64 objdump 地址范围）：`fts_fwupg_enter_into_boot`、`fts_pram_write_init` 的 stock/候选两版，共 4 个 `.dis`；脚本 `scripts/upgrade_entry_compare.py`（在仓库 `scripts/`）输出见 `research/evidence/2026-12-21/e031_upgrade_entry_compare.txt`。
- 结论摘要：enter_into_boot stock 78 vs cand 57 ins，额外调用由 stock struct flags/else 分支解释；pram_write_init 365/365 ins、调用序列相同，仅 fwupgrade 重定位偏移、struct 标志偏移（0x46 vs 0x41）和 ECC 轮询 msleep(1) vs msleep(20) 差异。
- 本目录仅文本反汇编与说明；未包含大 ELF/Image/设备二进制；未加载/运行/启动/刷写/重启设备。
