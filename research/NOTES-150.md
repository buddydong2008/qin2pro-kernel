# NOTES-150 — E-161 Android 侧 platform 级 suspend/resume（pm_test=platform + UDC 自愈）

- 实验 ID / 日期 / commit: E-161 / 2026-12-26 18:51–18:52 CST / a2bfdbe（本轮提交前 HEAD）
- 设备: Qin2ProSM2001021418，Android 11 GSI + stock 4.4.147 #2
- 主假设: H-PLAT: E-102 在 recovery 下证明 platform 级挂起后 ADB 掉线是 USB gadget（FunctionFS）层问题且可由 UDC rebind 自愈；Android 下应同型且自愈脚本能无人值守恢复。
- 可证伪条件: platform 挂起后 dmesg 无 noirq suspend/resume，或设备重启（uptime 归零），或 20 s 内 ADB 不恢复 → H-PLAT 否。

## 方法
- UDC=/sys/class/udc/musb-hdrc.0.auto；gadget=/config/usb_gadget/g1。
- 先以 root 后台武装自愈：sleep 10 → echo > g1/UDC → sleep 2 → echo musb-hdrc.0.auto > g1/UDC（脚本 scripts/android-udc-rebind.sh）。
- 触发：su -c "echo platform > /sys/power/pm_test; echo mem > /sys/power/state; echo none > /sys/power/pm_test"。

## 结果
- dmesg：74713.272 suspend entry → devices 434.885 ms → late suspend 3.448 ms → **noirq suspend 12.823 ms** → 74718.752 **noirq resume 11.252 ms** → early resume 1.496 ms → devices resume 34.727 ms → Restarting tasks → 74718.809 suspend exit（5 s 测试窗）。
- ADB：触发瞬间消失，t+3 s 仍无，t+23 s 自动恢复为 device（主机侧无操作）；uptime 连续（74762.51），未重启。
- 结论: **PASS**（platform 级含 noirq 阶段完整往返；ADB 掉线属 gadget 层，UDC rebind 自愈可用且可脚本化）。

## 局限
- 仍为 pm_test 测试窗（内核 5 s 后自动 resume），不是真实长挂起；未验证 RTC/alarm 唤醒、负载下挂起、多次连续挂起。
- 自愈依赖 root + configfs 未被卸载；若 gadget 目录缺失需重挂 configfs。

## 回退
- 无分区写入；pm_test 回 none；屏幕状态按需点亮。设备全程 uptime 连续。

## 证据
- research/evidence/2026-12-26/e161_android_platform_suspend.txt
- scripts/android-udc-rebind.sh（可复用自愈脚本）
