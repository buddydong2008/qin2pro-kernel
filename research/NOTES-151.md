# NOTES-151 — E-162 真实 mem 挂起被唤醒源打断（0.62 s）与 RTC alarm 能力确认

- 实验 ID / 日期 / commit: E-162 / 2026-12-26 18:55–18:57 CST / 3f9f2d0（本轮提交前 HEAD）
- 设备: Qin2ProSM2001021418，Android 11 GSI + stock 4.4.147 #2，USB 连接
- 主假设: H-RTC: RTC alarm 可编程且能作为唤醒源；H-REAL: pm_test 之外的**真实** mem 挂起能否持续（对照 E-160/E-161 的 pm_test 5 s 测试窗）。
- 可证伪条件: wakealarm 不可写/回读不符 → H-RTC 否；真实 mem 挂起后 dmesg 出现完整 suspend→长时间停留→RTC resume → H-REAL 真；若 1 s 内 resume → H-REAL 否（被唤醒源打断）。

## 结果（H-RTC 确认）
- wakealarm 可写：echo now+20 → 回读 1798282537，/proc/driver/rtc alrm_time 10:55:37；echo 0 可清除。
- /proc/interrupts 61: sprd_rtc (spi5.0) Edge 有计数；后续两次 “RTC ***** interrupt happen”（74979.881、75016.850）→ RTC 中断链活着。

## 结果（H-REAL 否，被唤醒源打断）
- 真实挂起：74968.019 suspend entry → devices 432.618 ms → late 3.327 ms → noirq 2.857 ms → **74968.578 wake up by mbox_tar_ap（mbox id=5）** → noirq resume 1.716 ms → devices resume 35.225 ms → 74968.643 suspend exit，总计 **623.8 ms**；uptime 连续（74967.91→75040.18）。
- 唤醒源清单（dmesg）：`charger_wake_lock`、`musb-sprd`、`pm_message_wakelock`、`sprdwl_keep_wakelock`、`smsg-3-8`、`sbuf-5-6-0-rx`。
- 解释：USB 在位时充电器 + musb + WCN keep wakelock + SIPC 通道持续有事件；AP 侧 mailbox 中断直接把系统拉回。E-160/E-161 的 pm_test 之所以“成功”，是因为 pm_test 5 s 后强制 resume，不依赖唤醒源。

## 局限 / 下一步
- 未做“断 USB + 关 Wi-Fi 后真实挂起”：需要用户拔线/关机级操作，属可达性风险，等用户确认。
- 若继续：先 `svc wifi disable` 释放 sprdwl keep wakelock，再断 USB，`echo mem > /sys/power/state` + wakealarm 15 s，观察是否停留；恢复靠 RTC 或电源键。

## 回退
- 无分区写入；pm_test 未设（none）；wakealarm 已自然过期；设备 Awake、ADB 正常。

## 证据
- research/evidence/2026-12-26/e162_real_suspend_abort_wakeup_sources.txt
