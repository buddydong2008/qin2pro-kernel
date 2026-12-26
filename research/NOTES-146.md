# NOTES-146 — E-156 sendevent MT 协议注入成功解锁（纠正 E-145/E-153 的注入结论）（2026-12-26）

- 当前 commit（开工前）: 01d656f
- 设备: Qin2ProSM2001021418，图案锁屏（keyguard=1）

## 主假设与可证伪条件
H: `input motionevent` 失败（E-153）原因不是序列问题，而是合成方式缺少真实触摸的 MT-B 语义；用 `sendevent` 按 fts_ts 能力（ABS_MT_SLOT 0x2f / TRACKING_ID 0x39 / POSITION_X 0x35 / POSITION_Y 0x36 / TOUCH_MAJOR 0x30 / PRESSURE 0x3a / BTN_TOUCH 0x14a）在同一进程内连续写入一笔，应能解锁。若仍 keyguard=1 且 Gatekeeper error，则假设不成立。

## 操作
1. `input swipe 288 1250 288 500 250` 上滑唤出图案盘（截图 pad.png，9 点坐标 1(151,945)…9(423,1217) 与 E-153 一致）。
2. 生成 `draw375.sh`：序列 3-2-6-9-5-1-4-8-7，每段 14 个插值点；每点写 X/Y + SYN_REPORT；起始写 slot0/tracking_id=101/touch_major=14/pressure=60/BTN_TOUCH=1；结束写 TRACKING_ID=4294967295 + BTN_TOUCH=0 + SYN。
3. `su -c "sh /data/local/tmp/draw.sh"` → 输出 DRAW_DONE，2 s 后 `isKeyguardShowing=false`、`mWakefulness=Awake`。

## 结论
PASS — sendevent 单笔 MT-B 注入一次解锁成功（未消耗失败计数）。因此：
- E-153 记录的图案 3-2-6-9-5-1-4-8-7 正确；
- 之前 `input motionevent` 的失败归因于其注入语义（分段进程、无 BTN_TOUCH/单笔一致性），而非图案错误；
- 后续可在无人值守时用 `su -c sh draw.sh` 解锁（脚本存 scripts/draw-pattern.sh，序列可参数化）。

## 局限
- 依赖 root（sendevent 需写 /dev/input/event0）与设备屏幕亮起；息屏需先 `input keyevent 26` 或物理短按。
- 坐标随锁屏布局变化，脚本首行注释标注 576×1440 下点位；布局变化需重测（用 uiautomator/截图核对点位）。

## 证据
- scripts/draw-pattern.sh（本次实跑版本）、qin2pro-local/E-151/pad.png、解锁后 isKeyguardShowing=false 输出。
