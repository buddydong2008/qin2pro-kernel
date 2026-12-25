# NOTES-138 — E-148 Android 音频 HAL/ALSA 只读基线（无声测）

- 实验 ID / 日期 / 当前 commit: E-148 / 2026-12-26 00:31–00:35 UTC+0800
- 主假设及可证伪条件: H-120「Android 11 GSI 上音频 HAL 已加载、ALSA 声卡与 PCM 设备齐全，可直接用 tinycap 走通录音」；可证伪：服务缺失、声卡缺失、tinycap 采到非零帧。
- 唯一因果变量: 只读采集 + 一次 tinycap 录音（不发声，不触发出声窗口限制）。
- 镜像 SHA-256: 未变。
- 操作: dumpsys media.audio_flinger、service list、/proc/asound/cards、pcm、tinycap -D 0 -d 0..3。
- 实测（research/evidence/2026-12-26/e148_audio_hal.txt）:
  - 服务：audio (IAudioService)、media.audio_flinger、media.audio_policy 均注册（`dumpsys media.audio_policy` 直接调用报 Can't find service，需用 dumpsys media.audio_flinger / service call 方式）。
  - SoundFX 库已加载：dynamics_processing、loudness_enhancer、downmix、visualizer、reverb（NXP）、等。
  - ALSA 4 卡：card0 sprdphone（PCM 00-00 codec-normal playback+capture、00-01 voice playback+capture、00-02 ad1 capture、00-03 ad1-voice capture、00-04 fm playback、00-05 offload playback）、card1 alli2s (bt sco0 playback+capture)、card2 saudiovoip (PCM 02-00/02-01)、card3 saudiolte (03-00/03-01)。
  - 工具：/system/bin 有 tinycap、tinymix、tinyplay、tinypcminfo、audioserver。
  - tinycap 结果：-d 0/-d 1/-d 3 均报 Captured 0 frames（文件仅 44 B WAV 头）；-d 2 报 cannot set hw params: No such device。dmesg 显示 sprd_pcm_trigger 被调用但 'no trigger'，随后 hw_free/Close Capture → 未配置 DAPM/路由时无声数据。
  - AudioFlinger：存在 Input thread AudioIn_16（tid 10574，48000 Hz，2ch PCM_16，hal frame 1024，buffer 4096 B），Input device NONE、Audio source DEFAULT、Frames read 0、No active record clients（无前台录音客户端）。
- 结论: 音频 HAL/ALSA 静态基线 PASS（C-217）；tinycap 直接录音 INCONCLUSIVE（路由未由 HAL 配置，0 帧）。
- 替代解释/局限: 未做 AudioRecord 应用层测试（需在 10:00–12:00 窗口，出声测试与录音同窗安排）；未写 tinymix 手工路由（Android 下 audioserver 可能持有通路）。
- 回退: 无需回退。
- 下一步: 10:00–12:00 窗口内做 tinyplay 出声 + AudioRecord/AudioTrack 测试；或先离线查 mixer 路由表（tinymix 全量）。
