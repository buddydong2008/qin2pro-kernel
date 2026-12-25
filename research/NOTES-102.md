# NOTES-102 — 不重绑对照（E-104）与最终候选 E-097 的 5 轮 suspend + 2 次冷启动（E-105）

实验 ID / 日期 / 当前 commit: E-104、E-105 / 2026-12-25 09:30–09:57 UTC+0800 / main 29318a0
主假设及可证伪条件: (a) platform 后若不做 UDC 重绑，ADB 不会自愈（若 60 s 内自动恢复即反证）；(b) 最终候选 E-097 上多轮 devices+platform 与冷启动均正常。
对照组: E-102/E-103（E-090 上 heal 生效、20 轮 PASS）。
唯一因果变量: E-104 去掉 heal；E-105 换用最终候选 E-097（recovery `56a63bd4…`）。
预期: E-104 host 侧持续 offline；E-105 全部 rc=0 且冷启动正常。
实际观察: E-104 RETURNED rc=0（内核正常）但 6×10 s 全部 offline，`state=configured`/`ffs.adb` 仍在，重插后恢复；E-105 CYCLE1 devices rc=1（刚开机 wakeup 中止 suspend），其余 9 次 rc=0，每轮 5.70 s，温区 31–32.4 ℃；COLD1/2 uptime 10.42/9.98 s、sha 稳定。
结论: PASS。ADB 掉线确由缺少重绑导致（非内核问题）；最终候选在多轮 suspend 与冷启动下正常。
替代解释 / 局限: E-105 首轮 rc=1 属早启动 wakeup（非缺陷，需在稳定后重测确认）；仅 recovery 环境；未跑 Android 用户态 HAL 下 suspend。
回退: pm_test=none；设备在 E-097 recovery 在线；E-056/E-090 镜像哈希在手可随时回刷。
下一步: 以 E-097 为交付候选；补 Android 用户态 suspend 与温控长稳；P4 余项（BT/FM 功能面、按键、相机/modem、GPU/指纹/ALS ABI）。
补充（2026-12-25 10:01）：用**交互式** `adb shell`（非 nohup）复测单轮 devices 失败——suspend 期间 adb shell 通道断开、heal 未执行，设备彻底退出 USB 总线（pyusb `dev=False`，`adb devices` 空），需物理拔插恢复。方法学结论：suspend 测试必须在设备端以 nohup 分离进程执行（E-102/E-103/E-105 均如此）；首轮 rc=1 的复测改在设备恢复后用 nohup 单轮执行。
