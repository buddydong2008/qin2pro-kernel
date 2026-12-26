# NOTES-149 — E-160 Android 侧内核 suspend/resume（pm_test devices，stock 4.4.147）

- 实验 ID / 日期 / commit: E-160 / 2026-12-26 18:37–18:42 CST / 9e59ad2（本轮提交前 HEAD）
- 设备: Qin2ProSM2001021418，Android 11 GSI + stock 4.4.147 #2
- 主假设: H-STR: stock 内核在 Android 下能完成设备级 suspend/resume（不只 recovery 能，见 E-101/E-102）。
- 可证伪条件: 写入 /sys/power/state=mem 后无 “PM: suspend entry/exit” 或 resume 卡死 / 设备重启 → H-STR 否。

## 过程与结果
- 先做负对照：stayon=true 与 stayon=false 两次 power 键灭屏，只到 mWakefulness=Dozing，/proc/uptime 连续递增，dmesg 只有 adf/dispc/dsi/dphy/panel resume 与 FTS gesture resume，无 PM suspend entry → **USB 在位时 Android 不自动整机 suspend**。
- 再用 `echo devices > /sys/power/pm_test; echo mem > /sys/power/state; echo none > /sys/power/pm_test`（root）：
  - 轮 1：73949.895 suspend entry → Freezing user space 0.004 s / freezable tasks 0.002 s → 73950.360 suspend of devices complete **433.740 ms** → 73955.396 resume of devices complete **35.494 ms** → 73955.406 suspend exit。
  - 轮 2：suspend entry 74107.723 → devices complete **433.499 ms** → resume **35.584 ms** → exit 74113.216。
  - 两轮均自动 resume（pm_test 5 s 测试窗），uptime 连续（73808.69 → 74148.08），设备未重启；ADB 在 suspend 期间掉线，**自动恢复**（无需重插/UDC rebind）。
- 结论: **PASS**（设备级 suspend/resume 路径可用，重复 2 轮，时序稳定）。

## 局限 / 未测
- platform(noirq) 级在 Android 侧未测；E-102 已证 recovery 下 platform 后 FunctionFS gadget unbind 需 UDC rebind 或 VBUS 重插，Android 下风险同型，避免在无物理接触风险时盲试。
- 未测：真实长时间 suspend、RTC/alarm 唤醒、有音频/相机负载时 suspend、多次连续挂起后的温升与稳定性。

## 回退
- 无分区写入；pm_test 已回 none，stayon 恢复 false（后续实验按需再设），设备 Awake。

## 证据
- research/evidence/2026-12-26/e160_android_suspend_resume.txt

## 下一步
- platform 级需先确认 USB gadget 自愈方案（脚本化 UDC rebind）后再测；RTC 唤醒可用 `su -c "echo +10 > /sys/class/rtc/rtc0/wakealarm"` 配合 pm_test 验证。
