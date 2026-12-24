# NOTES-081 — E-081 静态复核：E-056 noirq 回调枚举与 PMU syscon hwlock 候选更正（NOT_RUN）
## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-081；日期：2026-12-24 09:35–09:55 UTC+0800（Round 63/64）；基线 commit：`e85dd7c`。
- 目的：复核 E-074 `pm_test platform` 后 ADB offline 的静态候选集合；更正 Round 62 E-080 中对 `disp_power_off` 使用 syscon hwlock 的错误推断；确认剩余可能的 noirq 候选与 E-080 pstore 诊断方案的可见性条件。
## 主假设及可证伪条件
- 被复核假设（C-149 Round 62 部分）：`disp_power_off` 的 `regmap_update_bits` 会走 PMU APB syscon 的 `syscon_lock`→`hwspin_lock_timeout_irqsave(~0U)`，若 hwlock 1 被 remote CP/WCN 持有则在 noirq 中 busy-wait。
- 可证伪条件：若普通 `regmap_update_bits` 使用 `map->lock` 而不调用 `map->hw_lock`，且 `disp_power_off` 使用 `regmap_update_bits` 而非 `regmap_hwlock_update_bits`，则该候选被静态否证。
## 对照组及已知状态
- 设备 `qin2pro offline transport_id:1`，`fastboot devices` 空；未上机、未刷写、未构建。基线 E-056 自研 recovery `bd31e489…`，原厂 boot `e0a0a46c…`/vbmeta `b8e0bf43…` 未改。
## 唯一因果变量 / 其余组件是否哈希相同
- 纯静态/本地复核，无实验镜像、无因果变量；引用同一 `dev_runtime.dts`、`resolved.config` 与 tree 02656cbf 源码。
## 构建环境、命令、退出码
- 无构建。检查命令：对 `qin2pro-kernel-tree` 用 grep/read 核对 `regmap.c`、`syscon.c`、`regmap-mmio.c`、`i2c-sprd-v2.c`、`i2c-sprd-v3.c`、`disp_pm_domain_sharkl3.c`、`drivers/soc/sprd/pm.c`；对 `dev_runtime.dts` 与 `resolved.config` 做属性/配置行核对。
## 操作与真实设备身份/分区（脱敏）
- 本轮仅离线读取；未操作设备；未验证运行时寄存器、hwlock 争用或 ADB 恢复。
## 预期结果
- 若 Round 62 hwlock 候选成立，则 `disp_power_off` 应调用显式 `regmap_hwlock_*` API 或普通 regmap 内部应在 `regmap_update_bits` 路径取 `hw_lock`；否则候选不成立。
## 实际观察与完整日志链接
- 更正成立：`regmap.c:543-547` 复制 `hw_lock/hw_unlock`；`:553-557` 在 `fast_io` 下使用 spinlock；`:2590-2601` 的 `regmap_update_bits` 只用 `map->lock`；`regmap_hwlock_write`（`:1544-1559`）与 `regmap_hwlock_update_bits`（`:2614-2634`）才调用 `map->hw_lock`。`disp_pm_domain_sharkl3.c:61-64` 用普通 `regmap_update_bits`，故不取 hwlock。完整证先行号见 `research/evidence/2026-12-24/e081_noirq_hwlock_correction.txt`。
- 补充发现：显式 `regmap_hwlock_update_bits` 确有多处树内使用者（sprd-audio 宏、global_dsi、USB PHY、thermal、sprd_dma），但它们不在 `disp_power_off` 或已枚举的 enabled noirq 回调中；不能据此解释 E-074 挂死，只作为未来 hwlock 争用的潜在检查项。
- 剩余 noirq 候选：5 个 active r8p0 I2C 控制器（i2c-sprd-v2 的 `i2c_lock_adapter` rt_mutex）、1 个 r9p0（无 adapter 锁）、唯一 display genpd（普通 regmap spinlock + mdelay(10)），以及 PM resume/USB gadget/adbd 路径。E-080 脚本在 platform test 前将 `/proc/sys/kernel/printk` 写为 `7 4 1 7`（`e080_platform_diag_pstore.sh:42-45`），可让 `pr_info` 的 PM calling/returned 行进入 pstore。
## 结论: PASS（静态复核/更正）；运行时 NOT_RUN
- C-149 的 PMU syscon hwlock busy-wait 候选被静态否证并更正；E-056 可达 noirq 候选仅剩 genpd/display 与 i2c-sprd-v2/v3；H-081 保持 HYPOTHESIS，H-083 保持 HYPOTHESIS，H-085 的日志可见性前提静态成立但未上机验证。
## 替代解释 / 局限
- 静态源码不能证明 E-074 挂死点；E-074 仍可能是平台 resume、USB/adbd 或 genpd 普通 regmap 自旋锁（若持锁上下文未释放）等问题。E-080 pstore 是否可读出完整最后 `calling` 行仍取决于运行时 loglevel/pm_print_times 写入成功与 ramoops 是否被覆盖。
## 回退结果
- 未刷写/未重启，无需回退；设备仍为 E-056 recovery（待用户长按电源 ~10 s 后核对）。
## 下一步
1. 设备恢复后先运行 `scripts/capture-after-reboot-pstore.sh` 只读取证并确认三分区哈希与 `pm_test`。
2. 在 clean E-056（不加载 sprdwl_ng、不挂 /vendor）上用 `scripts/e077_platform_diag_marker.sh` 做 platform A/B；若挂死再刷 E-080 诊断 recovery 读 pstore 最后 `calling` 行，必要时 E-059 stock #2 对照。
3. 将 C-149/H-081/H-085 的更正同步入仓库（本文件、CLAIMS/HYPOTHESES/NOTES-080/AUDIT/README）。
4. 音频声测仍仅本地 10:00–12:00 / 19:00–23:00。