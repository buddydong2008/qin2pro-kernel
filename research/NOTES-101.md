# NOTES-101 — ADB 失联根因：FunctionFS gadget unbind；UDC 软件自愈；20 轮 suspend/resume PASS（E-102/E-103）

实验 ID / 日期 / 当前 commit: E-102、E-103 / 2026-12-25 02:15–02:31 UTC+0800 / main 4231280
主假设及可证伪条件: (a) E-101 的 `adb offline` 不是内核挂死（可由 uptime 连续性 + marker RETURNED 否证/证实）；(b) USB FunctionFS 层可通过 UDC unbind/rebind 恢复，无需物理插拔。
对照组及已知状态: E-074（交互式 adb shell 触发 platform 后 ADB 丢，曾用长按电源恢复）；E-101（02:01 起 offline，用户重插 USB 后恢复）。
唯一因果变量: E-102 在 devices+platform 后执行 UDC 重绑（heal）；E-103 循环 10×(devices+platform)，每轮后 heal。
操作与真实设备: E-090 recovery，nohup 后台脚本；host 侧轮询 `adb devices`。
预期结果: 内核返回 rc=0；heal 后 ADB 自动恢复。
实际观察: E-101 marker 显示 DEVICES_RETURNED rc=0 uptime=1240.98、PLATFORM_RETURNED rc=0 uptime=1259.13；设备 uptime 2059→2810 连续（无重启）。E-102 heal 后 1–3 s ADB 恢复（`t=2 qin2pro recovery`）；platform 轮 dmesg 出现 `configfs-gadget gadget: unbind function 'Function FS Gadget'` + `USB_STATE=DISCONNECTED`，heal 后 `CONNECTED`/`CONFIGURED`。E-103 20/20 RC=0，每轮 5.49–5.70 s，温区 32.5–33.3 ℃。
结论: PASS。无内核 suspend 挂死；ADB 丢失是 FunctionFS gadget unbind；UDC 重绑或 VBUS 重插可恢复；20 轮 devices+platform 连续通过。
替代解释 / 局限: E-090 含日志补丁（不改 PM/USB 功能路径）；仅 recovery 环境；未在最终候选 E-097 上重复（下一步）；未测 Android 用户态下的 adbd。
回退结果: pm_test 已复位 none；UDC=musb-hdrc.0.auto、state=configured；设备在线，无需长按。
下一步: 在最终候选 E-097（`56a63bd4…`）上重复 E-103 3–10 轮并冷启动验证；把 UDC heal 做成设备端守护脚本，供后续自动化。
