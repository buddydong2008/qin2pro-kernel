# NOTES-136 — E-145 电源键语义（框架注入预演 + 物理按键待用户）

- 实验 ID / 日期 / 当前 commit: E-145 / 2026-12-25 23:50–23:57 UTC+0800
- 主假设及可证伪条件: H-118「KEY_POWER（gpio-keys event1 code 0x74）在 Android 11 GSI 上语义为：短按 → 息屏（Dozing/Asleep），再按 → 唤醒（Awake），长按 → 全局电源菜单（GlobalActions，承载于 NotificationShade）」；可证伪：短按不息屏、或长按无菜单。
- 对照组: E-142 已确认 sprd-gpio-keys 暴露 KEY_POWER 0x74（event1）。
- 唯一因果变量: 仅注入输入事件，无镜像/配置变更。
- 镜像 SHA-256: 未变。
- 操作: (1) input keyevent 26 模拟短按；(2) 再次 26 唤醒；(3) input keyevent --longpress 26 模拟长按；(4) input keyevent 4 返回。物理按键（用户手指）另行录制 event1 + logcat + mWakefulness。
- 实测（e145_soft_sim.txt）:
  - t0 23:51:09 mWakefulness=Awake
  - t1 短按 → mWakefulness=**Dozing**
  - t2 再按 → mWakefulness=**Awake**
  - t3 注入长按 → mCurrentFocus=Window{...} NotificationShade（并非 GlobalActions 电源菜单；注入长按不被 PhoneWindowManager 视为物理长按）→ 注入法无法验证长按语义
  - t4 返回后 Awake
- 结论: 短按/再按语义 CONFIRMED（框架层）；长按需物理按键验证 → 本实验整体 INCONCLUSIVE（部分）。
- 副作用与现状: 注入短按使屏幕进入 Dozing，设备回到**图案锁屏**（isKeyguardShowing=true，截屏 e145_k2.png 显示 3×3 图案九点 + 紧急呼叫）；需用户重新解锁。已避免再做 26 注入。
- 证据: research/evidence/2026-12-25/e145_power_key_soft_sim.txt；本地截图 qin2pro-local/E-145/e145_menu.png（锁屏）、e145_k2.png（图案锁）。
- 下一步: 用户解锁后物理短按/再按/长按各一次，读取 getevent_event1.log + logcat_power.log + wake.log 判读（录制 job 已重启，30 分钟）。
