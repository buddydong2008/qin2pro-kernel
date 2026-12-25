# NOTES-130 — E-140：Android 环境 P4 基线（WLAN/BT/显示 runtime PM）

- 日期：2026-12-25 22:32–22:34 UTC+0800；设备 Android 11 GSI + stock 内核 4.4.147 #2（serial `Qin2ProSM2001021418`）。目的：在等用户解锁期间，先取 P4 各子系统的原厂基线证据。

## WLAN（PASS，基线）

- `cmd wifi status`：已连接 `ASUS`，BSSID `5c:c7:d7:43:5e:36`，RSSI **-8 dBm**，2462 MHz（ch11），65 Mbps，supplicant COMPLETED；`successfulTxPackets 30131`、`retriedTxPackets 37450`。
- `cmd wifi start-scan` + `list-scan-results`：扫到 11+ 个 AP（ASUS -11、My BJMU -49、PKU Visitor/PKU Secure/PKU -50…-78、Xiaomi_B485 -68）。
- 结论：WLAN HAL/驱动/supplicant 在本机固件下正常，作为我们自研内核必须复现的对照。

## 蓝牙（adapter up）

- `dumpsys bluetooth_manager`：`enabled: true`、`state: ON`、address `10:DF:8B:97:69:61`、Name `hello`、已开机 00:24:54、`mPanIfName bt-pan`；`sRemoteDeviceName null`（无对端）。
- 结论：协议栈与控制器已起；配对测试需对端设备（待用户）。

## 挂起 / runtime PM

- `/sys/power/state` = `freeze mem`；`/sys/kernel/debug/suspend_stats` 是**单文件**：`success 0 / fail 0`，各 `failed_*` 全 0。
- 实测一轮：`mWakefulness=Dozing` → `input keyevent 26` → 25 s 仍 Dozing → keyevent 26 → `Awake`。
- `dmesg`（root）尾部：`sprdwl_set_power_save: set suspend mode,value : 1`；`[sprd-adf][adf_runtime_suspend] start` → `panel_suspend OK` → `sprd_dphy_suspend OK` → `sprd_dsi_suspend OK` → `sprd_dispc_suspend OK` → `adf suspend end`；`[FTS][Info]gesture suspend...`。
- `/sys/power/wake_lock` 活跃项：`modem_control`、`nvitem_work`、`radio-interface`。
- 结论：**显示/DSI runtime 挂起链（panel→dphy→dsi→dispc）完整执行，触摸 gesture suspend 触发**；系统级 STR 未进行（success 仍 0），被 modem/radio wakelock（及 USB 供电）压住。真正的 STR 需要无 wakelock 状态（或断 USB + 射频静默），列为 P4 待办。

## 汇总

1. 原厂基线证明 WLAN、BT 栈、显示 runtime PM、触摸 gesture suspend 在该硬件/固件上均工作；自研内核必须逐项复现。
2. 相机取帧与 AudioFlinger 播放仍被图案锁阻挡，等用户解锁。
3. 未写任何分区。
