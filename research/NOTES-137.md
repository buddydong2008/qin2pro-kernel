# NOTES-137 — E-147 系统 STR 二次尝试（wakeup_count 读取 + echo mem）结果 INCONCLUSIVE

- 实验 ID / 日期 / 当前 commit: E-147 / 2026-12-26 00:05–00:11 UTC+0800
- 主假设: H-119「在屏幕 Dozing、无 SIM 状态下再次写 /sys/power/state=mem 仍会因 wakeup 事件 EBUSY 中止；dmesg 应出现 suspend entry/abort 行」
- 唯一因果变量: 无（仅一次写入尝试）；镜像未变。
- 操作: su 下依次读 /sys/power/wakeup_count、/sys/kernel/debug/wakeup_sources，再 `echo mem > /sys/power/state`，随后读 suspend_stats 与 dmesg。
- 实际观察:
  - `su -c 'cat /sys/power/wakeup_count'` 无输出（文件为空或读取被阻塞）；`wakeup_sources` 解析未得到有效行。
  - 整条命令链在 ~120 s 内未返回（fl_bash 超时），e147_str2.txt 仅写入标题行；adb shell 本身仍正常（echo hi、uptime、su id 均可，uptime 2:02）。
  - 之后 suspend_stats 仍为 success 0 / fail 1 / last_failed_errno -16（与 E-141 相同，未新增失败）；dmesg grep PM: suspend/abort 无任何行。
  - /sys/power/state 仍为 'freeze mem'。
- 结论: INCONCLUSIVE / NOT_RUN（第二次写 mem 未能确证执行；不重复尝试，避免阻塞 su 会话）。
- 替代解释: (a) echo mem 实际进入 suspend 并被反复中止导致阻塞 120 s；(b) su/Magisk 调用链在 Dozing 下挂起。现有证据无法区分。
- 局限: 未在屏幕唤醒（Awake）状态下重试；未抓 logcat 的 PowerManagerService 行。
- 下一步: 待设备解锁/Awake 后再做一次带 `timeout 20` 的受控尝试并同时抓 dmesg；若仍阻塞则改用 `echo freeze > /sys/power/state` 对比。
