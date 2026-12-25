# NOTES-131 — E-141：Android 环境系统 STR 尝试（EBUSY 归因）

- 日期：2026-12-25 22:36–22:41 UTC+0800；Android 11 GSI + stock 内核 4.4.147 #2。目的：P4 真实 suspend-resume 取证。

## 环境

- `init.svc.system_suspend=running`，`android.system.suspend@1.0-service`（pid 709，system）、内核 `[suspend_sys_syn]`；`/sys/power/state` = `freeze mem`。
- `suspend_stats` 是**单文件**：success/fail 计数 + `failures{last_failed_dev,last_failed_errno,last_failed_step}`。

## 三次尝试（实测）

| # | 条件 | 结果 |
|---|---|---|
| 1 | Doze `force-idle`，射频开 | mState=IDLE，40 s 后 success 0 / fail 0；活跃 wakelock `modem_control nvitem_work radio-interface` |
| 2 | 飞行模式 + `force-idle` | `/sys/power/wake_lock` 清空，45 s 后 success 0 / fail 0（Android 根本没写 `/sys/power/state`） |
| 3 | `su -c 'echo mem > /sys/power/state'` | **RC=1**；`success 0 / fail 1`；`last_failed_dev` 空、`last_failed_errno -16 (EBUSY)`、`last_failed_step` 空 |

## 归因证据

- `dmesg` 尾部持续 WCN/modem AT 通道心跳（约 1 s 一次）：`WCN: mdbg_proc->write_buf:at+loopcheck`、`WCN: sbuf chn[ATCMD] write cnt=13`、`WCN: cp2 comm rx count :145`、`WCN: CP run well with rx_cnt change`。
- `wakeup_sources`：`smsg-3-8`（active 1433 / event 12630）、`sbuf-5-6-1-rx`、`sbuf-3-11-0-rx`、`smsg-5-6`、`mdbg_wake_lock`、`smsg-3-11`、`eventpoll`、`alarmtimer`。
- `last_failed_dev/step` 为空 + errno `-16` ⇒ **abort-on-wakeup**（挂起入口被唤醒事件打断），不是某个驱动 `.suspend()` 返回错误。

## 结论

1. `system_suspend` HAL 在跑，但这套 GSI 配置下 Doze 从不触发内核 STR（success 恒 0）。
2. 唯一一次内核 STR 立即 EBUSY 中止；阻塞源是 WCN/modem 的 smsg/sbuf AT 心跳（`mdbg_wake_lock`）与 USB gadget 活动。
3. 要做真实 suspend-resume，需先静默这些源（断 USB、停 mdbg/AT 通道），或在我们自研内核里跑干净挂起路径——列为 P4 后续。
4. 未写任何分区；恢复飞行模式关闭、WiFi 重新启用、deviceidle unforce。
