# NOTES-145 — E-155 Android 框架音频播放（AudioTrack→HAL→VBC→aw87339 喇叭）实测（2026-12-26）

- 当前 commit（开工前）: b2601f5（规则临时窗口提交为 01d656f）
- 设备: Qin2ProSM2001021418（Android 11 GSI，stock 4.4.147 #2）
- 授权: 用户 m25725 将 2026-12-26 音频窗口临时放行至 16:29–23:00

## 主假设与可证伪条件
H: 绕开 tinyplay（E-151 直写 ALSA 卡死）改走 Android 框架（MediaPlayer→AudioTrack→AudioFlinger→audio HAL→sprd_pcm→VBC→SC2721 DAC→aw87339 功放）能完整播完 29.37 s 的 melody_c5.wav，且 DMA 持续前进；若 frames 不增长 / PCM 停在 RUNNING 但 avail 不变，则假设不成立。

## 操作
1. `media volume --stream 3 --set 6`（实际 speaker 设备生效音量 3/15）。
2. 解锁设备后 `am start -n code.name.monkey.retromusic/.activities.MainActivity`，点「随机播放」[432,316][576,456] 中心 (504,386)。
3. `dmesg -c` 清空环形缓冲 → `input keyevent 85`（MEDIA_PLAY）起播 → 等 34 s → 再 `dmesg -c` 收全程日志。
4. 期间采样 `dumpsys media.audio_flinger`、`/proc/asound/card0/pcm0p/sub0/status`、`dumpsys media_session`。

## 实际观察
- **media_session**: `package=code.name.monkey.retromusic`，PlaybackState state=3（PLAYING），metadata `description=melody_c5, <unknown>, Music`。
- **AudioFlinger**: `Output thread AudioOut_D tid 10562`，Standby: no → 播完 `Frames written: 1428480`；1428480 / 48000 = **29.76 s**（曲长 29.37 s，多出为首尾填充）。
- **PCM**（播放中）：`state: RUNNING owner_pid 23196 trigger_time 66707.806 delay 1840 avail 80` → DMA 正常推进（对比 E-151 tinyplay：avail 恒 1920、dma_used_total_cnt 0x0）。
- **dmesg 全链路**（dmesg_play2.txt）：
  - 67101.713 `[ASoC: VBC ] VBC Power On`
  - 67101.719 `[ASoC: PCM ] sprd_pcm_open ret=0`
  - 67101.724 `[ASoC:SC2721] DAC On`
  - 67101.764 `hook_spk_aw87xx id: 0, gpio: 15, mode: 5, on: 1` → `aw87339 id=0 spk_on=1` → `aw87339_r spk on`
  - 67101.832 `hook_spk_aw87xx id: 1, gpio: 16, ... on: 1` → `aw87339_l spk on`
  - 67101.904 `sprd_pcm_trigger ... Trigger Playback cmd:1`（起播）
  - 67134.324 `sprd_pcm_trigger ... cmd:0`（停播）→ 67134.38/67134.39 两个功放 off
- 播放整段期间无 xrun/underrun 报错；首播 1,428,480 帧后自停于曲尾。

## 结论
PASS（数字链路）— 框架路径可完整播放 melody_c5.wav：AudioFlinger 写满 1,428,480 帧、PCM DMA 推进、左右功放 aw87339（gpio15/16）起停与曲目同步。**人耳可闻性待用户确认**，故声学验收暂记 PENDING。

## 替代解释 / 局限
- 未做外部声压计/录音回采（内置麦在 TWRP 下采集仅 -55 dBFS，底噪主导）；本轮只证明数据链路与功放使能。
- 音量仅 3/15，符合"从低音量起步"。

## 回退
播放结束自动 spk off；无 mixer 常驻修改（本次未手改 tinymix，全部由 HAL 完成）；设备保持解锁。

## 下一步
- 请用户确认是否听到《小星星》旋律；若可闻即封 E-155 声学 PASS。
- 之后做 AudioRecord 录制链路（同窗口）。
- 证据：research/evidence/2026-12-26/e155_*。
