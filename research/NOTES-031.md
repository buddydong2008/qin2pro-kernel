# E-031 — FT8006P 升级入口链（enter_into_boot / pram_write_init）静态对照

- 实验 ID / 日期 / 当前 commit：E-031 / 2026-12-21 / 基于 E-030（仓库 HEAD 待本实验提交后更新）
- 主假设：E-030 遗留的 `fts_fwupg_enter_into_boot` 78 vs 57 ins 差异主要来自 stock 额外保护分支，FT8006P（`pramboot_supported=1`）实际走同一 `fts_pram_write_init` 路径；`fts_pram_write_init` 仅存在地址重定位、struct 标志偏移与 ECC 轮询 `msleep` 参数差异。
- 可证伪条件：stock 额外调用在 `pramboot_supported=1` 时仍可达；`fts_pram_write_init` 出现非立即数语义差；或 `msleep` 差异被证明不存在/不作用于 ECC 轮询。
- 对照组及已知状态：stock 12117 vmlinux ELF（私有 `qin2pro-local/work/e027/stock_12117_vmlinux.elf`，19,019,574 B，sha256 `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3`）与 E-029 候选 vmlinux（sha256 `5fd6ac677b9cf39571d29dad40ba6bd31e390352e6e3c0d48d513ba6283f1fb3`）。两者 5 个 FT8006P 功能函数已在 E-030 归一化对照；本实验只取升级入口两个函数及 struct 标志位字节。
- 唯一因果变量：无构建/无代码改动；纯静态反汇编输入（stock 与 E-029 候选）与 E-030 struct hexdump。
- 原厂/实验镜像 SHA-256 与大小：无新镜像；stock 输入 sha 见上；候选 vmlinux 192,649,048 B。
- 构建环境、命令、退出码：无构建；本地 `PYTHONIOENCODING=utf-8 python scripts/upgrade_entry_compare.py --dis-dir logs/E-031 --struct-dir logs/E-030`（exit 0），输出与 `research/evidence/2026-12-21/e031_upgrade_entry_compare.txt` 逐字节一致。
- 操作与真实设备身份/分区：无设备操作；未连接/未写/未刷写/未重启。

## 结果

### fts_fwupg_enter_into_boot
- stock 78 条指令（0x138 B）vs 候选 57 条（0xe4 B）；mnemonic 同 27/57，addr_norm 同 24/57，imm_norm 同 26/57；调用数 stock 19 / 候选 14。
- stock 独有调用：`fts_fwupg_check_state`、`fts_fwupg_reset_in_boot`；候选独有调用：无。
- V2_2 源码 `focaltech_touch_V2_2/focaltech_flash.c:662` `fts_fwupg_enter_into_boot`：`:675` 检查 fw valid，`:676-682` 若 valid 调 `fts_fwupg_reset_to_boot`；`:684` `if (upg->func->pramboot_supported)`，`:687` 调 `fts_pram_write_init`；`:696-702` 的 `fts_fwupg_check_state` 调用位于 `#if 0` 中，不编译。
- 静态脚本/反汇编结论：stock 在 fwvalid 失败路径额外检查 struct byte@0x44，非零才调用 `fts_fwupg_reset_in_boot`；FT8006P stock struct byte@0x44=0，故该额外分支跳过。stock 的 `fts_fwupg_check_state` 仅在 `pramboot_supported=0` 的 else 分支可达；FT8006P 两侧 `pramboot_supported=1`（stock@0x46 / V2_2@0x41），因此两侧都进入 `fts_pram_write_init`。范围为静态指令对照；stock 源码不可得。

### fts_pram_write_init
- 指令数 stock 365 / 候选 365，mnemonic 全同 365/365；addr_norm 358/365；imm_norm 365/365；68 个调用序列完全相同。
- 7 处字面差异：ins#10/37/58/97/121 为 `fwupgrade` 全局加载偏移 stock `#3952` vs cand `#4064`（数据布局/重定位）；ins#21 `ldrb w0,[x0,#70]`（0x46，stock pramboot_supported）vs `[x0,#65]`（0x41，V2_2）；ins#238 `mov w0,#0x1` vs `mov w0,#0x14`（msleep 1 vs 20）。
- **ECC 轮询时序差（真实源码/机器码差异）**：V2_2 内联 `fts_pram_ecc_cal_algo` 在 `focaltech_flash.c:141` 设 `cmd[0] = FTS_ROMBOOT_CMD_ECC_FINISH`（0xCE），`:142` `for (i=0; i<100; i++)`，`:143` `msleep(20)`，`:144` `fts_i2c_read`，`:149` `val[0]==0` 退出，`:152` 超时返回 `-EIO`。stock 对应指令为 `msleep(1)`，循环次数同为 100（脚本检测两侧 `cmd_0xCE=True loop_100=True`）。单次等待/最长等待：stock 约 1 ms/100 ms，候选 20 ms/2000 ms，延迟比 20×。

### struct 标志字节（继承 E-030 hexdump）
- stock `0x40..0x47` = `00 00 00 00 00 00 01 00`（0x46=1，0x44=0）；候选 = `00 01 00 00 00 00 00 00`（0x41=1）。与 E-030 一致；stock 额外 bool 字段名/语义 UNKNOWN，不能据此改结构。

## 结论
- **PASS（静态）**：enter_into_boot 的 78 vs 57 差异可归因于 stock 的额外保护调用（0x44 标志/非 pramboot else 分支），FT8006P 默认 pramboot 路径下两侧都走 `fts_pram_write_init`；pram_write_init 指令/调用序列等价（除数据偏移/struct 偏移）。
- **新发现时序差**：候选 ECC 轮询 `msleep(20)` vs stock `msleep(1)`，最大等待 2 s vs 100 ms；可能影响 pramboot 升级/初始化超时，但未实机验证，不推断实际是否失败。
- runtime NOT_TESTED：未加载/运行内核、未测硬件 chip-id/probe、未触发 pramboot 或 LIC 升级；未重封 boot；未写/刷写/重启设备。

## 边界/局限
- 仅反汇编/hexdump 静态对照；stock 源码不可得，额外调用语义由指令和 struct 标志推断；候选源码位置已核对。
- 本实验无新构建、无新配置、无补丁；后续可设计 E-032 单变量补丁将 V2_2 `focaltech_flash.c:143` `msleep(20)` 改为 `msleep(1)` 对齐 stock，需 clean 构建/反汇编/符号对比，并保留 runtime NOT_TESTED 口径。

## 下一步
- E-032：在 clean baseline+0001..0009 上仅改 ECC 轮询 msleep(20)→msleep(1)，GCC 4.9 固定环境构建；对比 `fts_pram_write_init` 机器码/调用序列、resolved config、fts_* 符号与产物哈希；若通过再评估 P3/P4 实机验证。

## 证据
- `research/evidence/2026-12-21/e031_upgrade_entry_compare.txt`（2,259 B，sha256 `7798bead9a29f3fecb8dcc200934b13c79c3bf98a2dda37e859db381cf496968`）。
- `logs/E-031/`：4 个 .dis + README + SHA256SUMS（见目录清单 5/5 校验通过）。
- `scripts/upgrade_entry_compare.py`（sha256 `bdf42a6b45c1f676f28f7980b1d8d91304876c4c6c01033aa5c2b01460a788eb`）。
