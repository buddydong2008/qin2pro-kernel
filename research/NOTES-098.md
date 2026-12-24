# NOTES-098 — E-098 设备重启后只读采集（Round 83 补充）

实验 ID / 日期 / 当前 commit: E-098 / 2026-12-25 01:04–01:07 UTC+0800 / main dc8b7f2
主假设及可证伪条件: 若 E-074 platform 挂死发生在 dpm_suspend_noirq/late 段且未触发 panic，则重启后 pstore 不会出现新的 PM 挂死记录，而设备恢复为 E-056 且分区不变。
对照组及已知状态: E-074（pm_test devices PASS / platform 后 ADB offline）；E-090 诊断镜像已就绪未刷。
唯一因果变量: 仅只读采集，无设备状态改变。
操作与真实设备: `capture-after-reboot-pstore.sh` → `qin2pro-local/E-097/logs/after_reboot/`（只读）。
实际观察: 设备 E-056 TWRP（uname #1 2026-12-23 06:00 UTC）；分区 bd31e489/e0a0a46c/b8e0bf43 未变；pm_test=none；pstore 仅有 console-ramoops-0（433 B，当前启动）+ dmesg-ramoops-0（32,732 B，2026-12-22 13:22 旧 sprd_battery_init Oops）+ pmsg-ramoops-0；无 e074/e077/e080/e084/e090 marker。
结论: PASS（只读采集完成）；E-074 挂死无新 pstore 证据（符合预期），根因仍需 platform A/B 或 E-090 诊断镜像是证。
替代解释 / 局限: marker 缺失使上次测试结束状态不可判定；旧 dmesg-ramoops 与本轮无关。
回退结果: 无改动。
下一步: E-056 上 e084 platform A/B；需要 KERN_ERR PM 行时刷 E-090（recovery-only）跑 e090 脚本；均需人工长按恢复。
