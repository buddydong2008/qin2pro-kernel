# NOTES-143 — E-153 真机触控捕获反推解锁图案（2026-12-26）

- 当前 commit（开工前）: 38254c9
- 设备: Qin2ProSM2001021418（Android 11 GSI，stock kernel 4.4.147 #2），ADB transport 671

## 主假设与可证伪条件
H: 设备图案锁的真实 1–9 序列可由真实手指解锁时的 event0 原始 MT 事件反推得到；若捕获到的轨迹点位顺序在解锁瞬间与 Gatekeeper 通过对应，则假设成立；若捕获期间无解锁成功，则不得据此下结论。

## 对照组与已知状态
- 2026-12-26 14:14 我用 `input motionevent` 合成一笔 3-2-6-9-5-1-4-8-7，Gatekeeper 返回 error:1（失败）。
- 当时据用户手绘图推得的顺序同样是 3-2-6-9-5-1-4-8-7 → 说明"读图"没读错，问题在合成注入方式。

## 唯一因果变量
采集方式：真实手指输入 vs `input motionevent` 合成输入。其余（设备、锁屏实现、图案序列）不变。

## 操作
1. 设备端部署常驻采集：`getevent -lt /dev/input/event0 > /data/local/tmp/ev0.log` + 60s 分段 `screenrecord`（后者在息屏下全部只产出 5847 B 空文件 → 不可用，见局限）。
2. 用户先短按电源键点亮屏幕（此前 mWakefulness=Dozing），随后用手指在图案盘上画一遍。
3. 采到解锁完成：`isKeyguardShowing=false`、`mWakefulness=Awake`。
4. `touch /data/local/tmp/stopcap` 停止采集，pull ev0.log（77599 B），用 `scripts/parse-evdev-strokes.py` 按 BTN_TOUCH DOWN/UP 切分笔画、按 45 px 半径映射到九宫格点位。

## 实际观察
- 共 2 笔：
  - #0 t=65078.98，0.17 s，17 点，x[364,408] y[547,1033]，未命中任何点位（点亮后上滑/误触）。
  - #1 t=65080.28，3.49 s，356 点，x[132,465] y[939,1229]，点位序列 **3,2,6,9,5,1,4,8,7**。
- 第 #1 笔结束后设备解锁成功（isKeyguardShowing=false）。
- 证据：research/evidence/2026-12-26/e153_unlock_pattern_ev0.log（原始 77599 B）、e153_unlock_pattern_summary.txt、e153_home_after_unlock.png（解锁后桌面截图）。

## 结论
PASS — 真实图案序列 = **3‑2‑6‑9‑5‑1‑4‑8‑7**（九宫格 1..9，左上=1，右上=3，左下=7，右下=9）。已存档，后续设备再锁屏可直接按此序列注入/人工使用。

## 替代解释 / 局限
- `input motionevent` 合成失效原因未定：与真实触摸的差异至少有 (a) 无 BTN_TOUCH 语义/单笔 downTime 一致性，(b) 每段 MOVE 独立进程注入导致 LockPatternView 可能把部分段当作独立手势。本条为 INFERRED，不作 CONFIRMED。
- `screenrecord` 在 Dozing（息屏）下只产出 5847 B 空 mp4（cap_1..cap_N 全部同尺寸）；Android 侧"录屏取证"必须在点亮屏幕后进行，或改用 event0 原始事件（本次采用）。
- 采集使用 root（su）读 /dev/input/event0；属只读抓包，无设备侧写入。

## 回退结果
pointer_location 叠加层已关（settings put system pointer_location 0，复读 0）；/sdcard/cap_*.mp4、unlock.mp4、/data/local/tmp/p5cap.sh|stopcap|cap_done|ev0.pid 已清理；ev0.log 保留在仓库证据目录。

## 下一步
- 设备已解锁且 Awake → 进行 E-145 电源键语义物理测试（短按灭屏/再短按亮屏、长按 3 s 是否出关机菜单）。
- 音频出声测试等 19:00–23:00 窗口（E-151 走框架播放）。
