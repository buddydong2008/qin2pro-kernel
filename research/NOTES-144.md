# NOTES-144 — E-154 电源键语义物理实测（2026-12-26）

- 当前 commit（开工前）: f2da48a
- 设备: Qin2ProSM2001021418（Android 11 GSI，stock 4.4.147 #2），已解锁、Awake
- 采集: 设备端 setsid 常驻 `getevent -lt /dev/input/event0`（fts_ts）、`/dev/input/event1`（sprd-gpio-keys）＋ 每秒记录 `mWakefulness`/keys, 15 分钟上限

## 主假设与可证伪条件
H: 物理电源键具备三段语义——短按灭屏、再短按亮屏、长按约 1 s 弹出 GlobalActions 电源菜单；若任一行为在事件时间戳与系统状态迁移上对不上，则该段不成立。

## 操作（用户手动，16:21:57–16:22:10）
1. 短按电源键一次；2. 约 0.8 s 后再短按一次；3. 长按电源键约 1 s；随后点空白取消菜单。

## 实际观察
- **event1 (sprd-gpio-keys) 三组 KEY_POWER**（uptime 秒）：
  - #1 DOWN 65738.120 → UP 65738.324（**204 ms**）
  - #2 DOWN 65739.080 → UP 65739.256（**175 ms**）
  - #3 DOWN 65741.422 → UP 65742.545（**1123 ms**）
- **state.log 迁移**：16:19:11 起 Awake/keyguard=0 → **16:21:57 Dozing/keyguard=1**（对应 #1）→ **16:21:58 Awake/keyguard=1**（对应 #2）→ 之后保持 Awake。
- **GlobalActions 出现**：logcat 16:22:06.045 起 `com.android.systemui.globalactions.GlobalActionsItem{...}` requestLayout 连发（菜单已展开），16:22:06 之后用户点按取消；对应 #3 长按。
- ev0.log 同期只有 BTN_TOUCH 点按（用户点菜单外区域），无 KEY_POWER，说明电源键只走 event1。

## 结论
PASS — 物理电源键语义三段齐全：短按→灭屏（Dozing，且自动重新上锁 keyguard=1）；再短按→亮屏（回到锁屏，不直接回桌面）；长按 1123 ms→GlobalActions 电源菜单弹出。E-145 注入法长按无效的旧结论被物理实测取代。

## 替代解释 / 局限
- GlobalActions 弹出与长按的因果由时间戳对齐（65742.5 UP → 16:22:06 菜单渲染）确认；未逐帧录屏（息屏录屏已知无效）。
- 每次灭屏都会重新上锁；后续操作用已知图案 3-2-6-9-5-1-4-8-7 解锁（E-153）。
- 采集中止后设备停留锁屏；无设备写入。

## 回退
/data/local/tmp/p5key.sh、stopkey、key_done、ev0/ev1/state.log 已清理；证据已 pull 到 research/evidence/2026-12-26/。

## 下一步
- 音频出声（E-151 框架播放）等 19:00–23:00 窗口。
- BT 配对需对端设备；SIM 注网需插卡。
