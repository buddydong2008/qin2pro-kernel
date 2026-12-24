# NOTES-088 — E-088 watchdog 自动复位可行性、saudio PF_NOFREEZE 线程与 E-074 USB 证据再推断（只读静态）

- 实验 ID / 日期 / 当前 commit：E-088 / 2026-12-24（Round 74）/ 基线 `90d76304eb03fdc1b25e7a3bbbd10aab790c80af`（E-087 提交后）
- 主假设及可证伪条件：若 pm_test platform 挂死时存在可用的内核自动复位手段（watchdog 停喂 / debugfs 控制），则设备可在无人值守下自动恢复；若所有接口要么同时停掉 watchdog 硬件、要么无法令喂狗周期大于超时，则自动复位不可行，需人工长按电源。
- 对照组及已知状态：设备仍 `qin2pro offline`，fastboot 空；分区未变（recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`）。E-074：pm_test devices PASS、platform 后 ADB offline 且长时间未自动重启。
- 唯一因果变量 / 其余组件是否哈希相同：无构建、无实机操作，纯只读源码核查。
- 原厂/实验镜像 SHA-256 与大小：本轮无镜像产物。
- 构建环境、命令、退出码：无构建；`grep`/`sed`/`read` 只读检查 rc=0；GitHub API 查询 proxy 10808 返回 `[]`（open issues 0）。
- 操作与真实设备身份/分区（脱敏）：仅 `adb devices -l`（qin2pro offline）、`fastboot devices`（空）；未执行设备端命令。
- 预期结果：确认 sprd_wdt_sys 的喂狗线程、关闭接口与约束；确认 saudio 线程是否可冻结及其日志频率；用 wakeup IRQ 语义解释 E-074 的 GET_DESCRIPTOR 成功 + bulk 超时。
- 实际观察与完整日志链接：`research/evidence/2026-12-24/e088_watchdog_autorecovery_saudio.txt`（见 SHA256SUMS 行）。
- 结论：INCONCLUSIVE（自动复位不可行已静态确认；platform 挂点仍待运行时 pstore 判别）
- 替代解释 / 局限：纯静态；未实测 debugfs 写 `en=0` 的硬件效果；pstore console 32 KB 覆盖风险未实测。
- 回退结果：无设备改动，无需回退。
- 下一步：设备恢复后 `scripts/capture-after-reboot-pstore.sh` + `scripts/e083_parse_pm_pstore.py` → clean E-056 `scripts/e084_platform_diag_selfheal.sh`；必要时 E-080（`f5501f04…`）或 E-059 stock #2（`00fe6cbf…`）对照；E-079 BT/FM 与 H-087/H-088 待设备。
