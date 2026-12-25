# NOTES-123 — E-130：可分辨节拍音播放（3 短 + 1 长，Round 115）

- 日期：2026-12-25 19:50:07–19:50:11 UTC+0800（声测窗口 19:00–23:00 内）
- 当前 commit：a9d2c3e
- 设备：E-116 recovery（recovery `ced4388f…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未写）
- 背景：用户对 E-127 的 4 s 单音答复「听到了，但不确定是不是 4 秒」→ 设计可数节拍模式验证时长与声音输出。

## 模式

- `pattern.wav`：3 ×（1 kHz 0.25 s 响 + 0.25 s 静），再 0.50 s 静，最后 1 kHz 1.5 s 长音；共 3.25 s / 156,000 帧（48 kHz 立体声 S16），624,044 B sha256 `1c61a29ec3aca7471dc1f88d0cb74d9540b6131615633fc462f15b75b6f0603d`。
- 播放脚本 `qin2pro-local/E-130/e130_play.sh`（E-127 v2 换 WAV 路径）sha256 `377c612f…`，同样的低音量 mixer 路由。

## 结果

```
PLAYER_RC=0 T0=2059.37 T1=2062.85
E068_PLAYER frames=156000 write_seconds=3.287022 write_fps=47459.4
E068_PLAYER total_seconds=3.443781 overall_fps=45299.1 result=OK
MIXER_RESTORED=0 (diff: SPKL Playback Volume 00 -> 01 only)
```

- 播放 3.44 s 正常结束（rc=0）。
- 小问题：脚本恢复时把 `SPKL Playback Volume` 写回 1，但播放前实为 0；已手工设回 0，与 before 对比 diff 为空（DIFF_DONE）。

## 结论

- **E-127 听感确认**：用户确认听到声音（时长不确定）→ H-108 由 HYPOTHESIS 升为 CONFIRMED（听到），时长维度由 E-130 判定。
- E-130 听感：待用户回答是否「3 短 + 1 长」。

## 回退

无分区写入；mixer 已与播放前逐字节一致。