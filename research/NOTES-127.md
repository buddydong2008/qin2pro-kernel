# NOTES-127 — E-137：可辨识旋律播放（小星星）验证（Round 121 追加）

- 日期：2026-12-25 21:45:30–21:45:57 UTC+0800（音频窗口内）；设备 E-116 recovery 在线，内核 4.4.147 #1。
- 背景：用户反馈 E-130「三短一长」节拍音不明显，要求播放更有辨识度的旋律。

## 做法

- 本地合成《小星星》（Twinkle Twinkle Little Star），C 大调 120 BPM，6 句 25.26 s，正弦+2/3/4 次谐波、指数衰减、8 ms 起音，峰值 0.30 FS；48 kHz 立体声 S16（4,849,964 B，sha256 `3bf1b89b…`）。
- 客户端 `e068_noirq_player`（MMAP+NOIRQ，period 1024 / buffer 4096）；路由 SPKL 2 / HPL 2 / HPR 2 / DAC 2，三个 DAC mixer switch On、Virt HP Jack On、Speaker Function On、Speaker Mute Off。

## 结果

- `PLAYER_RC=0`；wav 4,849,920 B / 1,212,480 帧；write 25.303583 s → **47,917.3 fps**；total 25.460185 s → **overall 47,622.6 fps（48 kHz 的 99.2%）**；`result=OK`。
- mixer 恢复：脚本自带 `MIXER_RESTORED=0`（恢复循环缺陷：`tinymix get` 输出含 ` (range 0->N)` 后缀、枚举输出 `> EAR, HPL`，直接回写失败）；已手工恢复并逐项复读为播放前值（SPKL 0 / HPL 7 / HPR 7 / DAC 2 / HPL EAR Sel > EAR / 四个 switch Off / Speaker Function Off / Speaker Mute Off），与 `mixer_before` 完全一致。

## 结论

- 旋律播放链路 PASS（时长/速率正确、无 underrun 报错）；实际听感待用户确认。
- 脚本缺陷已定位，后续版本应解析 `get` 输出（去 range 后缀、取枚举当前项）再回写。
