# NOTES-087 — E-087 pm_test platform/noirq 挂死候选的离线静态复核（genpd / wakeup IRQ / watchdog / I2C-clk 锁）

- 实验 ID / 日期 / 当前 commit：E-087 / 2026-12-24（Round 72–73）/ 基线 `bcb404760be01531e728c7e3ef6a71c8ff8d122c`（提交后见 git log）
- 主假设及可证伪条件：承接 E-074（platform 后 ADB offline）与 H-081/H-083，静态核查 E-056 可达的 late/noirq 回调（display genpd、5×r8p0 i2c-sprd-v2、1×r9p0 i2c-sprd-v3、musb wakeup IRQ、watchdog feeder）是否含可确定的挂死点；若能定位具体锁/等待则给出可证伪预测，否则保留候选并给出设备恢复后的判别步骤。
- 对照组及已知状态：设备仍 `qin2pro offline`（transport_id 递增至 5601+），fastboot 空；分区未变（recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`）。E-074 devices 测试 PASS、platform 后 ADB offline。
- 唯一因果变量 / 其余组件是否哈希相同：无构建、无实机操作，纯只读源码/配置检查。
- 原厂/实验镜像 SHA-256 与大小：本轮无镜像产物。
- 构建环境、命令、退出码：无构建；命令为 `grep`/`sed` 只读检查（fl_bash），rc=0。
- 操作与真实设备身份/分区（脱敏）：仅 `adb devices -l`（offline）与 `fastboot devices`（空）。
- 预期结果：确认 platform 测试门槛位置、display genpd 回调内容、regmap/IRQ/I2C/clk 锁行为、watchdog feeder 可冻结性，缩小候选。
- 实际观察与完整日志链接：`research/evidence/2026-12-24/e087_platform_suspend_static_round73.txt`（见 SHA256SUMS 行）。
- 结论：INCONCLUSIVE（候选缩小为 display genpd / I2C-clk 锁 / musb wakeup IRQ；无运行时判别）
- 替代解释 / 局限：纯静态只读，无 pstore/dmesg 运行时证据；不能区分 I2C adapter 锁争用、musb IRQ synchronize_irq 等待，或 suspend 已返回但 USB/adbd 未恢复。
- 回退结果：无设备改动，无需回退。
- 下一步：设备恢复后先 `scripts/capture-after-reboot-pstore.sh` + `scripts/e083_parse_pm_pstore.py`，再 clean E-056 platform A/B（`scripts/e084_platform_diag_selfheal.sh`），必要时 E-080（`f5501f04…`）或 E-059 stock #2（`00fe6cbf…`）对照；E-079 BT/FM insmod 与 H-087/H-088 待设备。
