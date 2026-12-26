# NOTES-147 — E-157 框架录音链路 + E-158 麦克风-扬声器声学回环

- 实验 ID / 日期 / 当前 commit: E-157, E-158 / 2026-12-26 16:58–17:42 CST / 30bcdb3（本轮提交前 HEAD）
- 设备: Qin2ProSM2001021418，Android 11 GSI + stock 4.4.147 #2（自研内核未在此分区运行，本实验只验证 Android 侧音频链路）
- 主假设:
  - H-A: Android 框架录音路径（AudioRecord/MediaRecorder）在本机可用，即内核 ALSA 采集链路正常。
  - H-B: 内置麦克风能真实拾取扬声器外放（声学回环可达），即“出声”不只数字证据。
- 可证伪条件: 录制期间无 RECORD input thread / Frames read 不增 / mp4 无 soun trak / kernel 无 ADC On → H-A 否；回环录音电平与静音对照无差异 → H-B 否。

## 方法与唯一变量
- 设备无录音 App；/system/bin 的 tinycap 以 root 直写 ALSA 返回 Captured 0 frames（裸 open 报 /dev/snd/pcmC0D0c Permission denied），与 E-151 tinyplay 直写卡死同型 → 按 C-222“必须走框架”改用 Camera2 VIDEO_CAMERA（MediaRecorder，AudioSource.MIC）作为框架录音探针。
- 对照组 = 同一相机、播放暂停时录制（VID_20261226_170545.mp4）。
- 唯一因果变量：录制期间扬声器是否在播放旋律（volume stream3 = 8/15）。

## 结果（H-A）
- run2 录制期间 AudioFlinger 新建 RECORD input thread AudioIn_26（tid 23945，IO handle 38，Standby no，44100 Hz mono PCM16，HAL frame 1920），录制前后均 Standby yes。
- Frames read：AudioIn_1E 458,880；AudioIn_26 314,880（≈7.14 s @44.1k）；mp4 有 soun trak（mp4a），stsz 265 样本。
- 内核 dmesg：68136.002 Capture rate [48000] → 68136.108 ADC On → 68143.317 ADC Off；run1 同型（67954.128 On / 67964.588 Off，另带 Set AUX MIC->ADCR Switch On）。
- 结论: H-A PASS（框架录音链路完整：AudioRecord→AudioFlinger→sprd_pcm PCM-in→VBC ADC01→SC2721 ADC→AAC 写盘）。

## 结果（H-B）
- 回环录制 VID_20261226_173120.mp4（3,333,899 B，1920x1080@15.4fps + aac 44.1k mono）：ffmpeg volumedetect mean **-32.8 dB** / max **-11.7 dB**；numpy peak 8548（26% FS）、rms 746.6；每 0.5 s RMS 在 31.1…63.7 dB 起伏（音符结构），非平稳噪声。
- 静音对照 VID_20261226_170545.mp4：mean **-65.7 dB** / max **-36.1 dB**。
- 差值：均值高 **32.9 dB**、峰值高 **24.4 dB** → 内置麦确实拾到扬声器输出，H-B PASS（声学回环可闻）。
- 局限：每 0.5 s 主峰在 414–1678 Hz 间跳动，谐波饱和（近场高声压 + 麦克风 AGC），基频不可解析；本方法不能用于音高/THD 精确测量。
- 混音器操作：为验证裸录音曾置 Mic Function On / Aux Mic Function Off / MIC Bias On；实验后已恢复默认（87=Off、88=On、71=Off），volume 恢复 3/15，播放已暂停。

## 结论
- E-157 PASS（框架录音链路）；E-158 PASS（麦克风-扬声器声学回环，定量 +32.9 dB mean 对比静音对照）。
- 未证实：精确音高/失真度；蓝牙录音（需对端）；通话 uplink（需插卡）。

## 回退
- 无分区写入；仅 /sdcard/DCIM/Camera 新增录像与 /sdcard/Music/tone1k_a25.wav（1 kHz 测试音，未经 VIEW 成功播放，无副作用），混音器与音量已复原。

## 证据
- research/evidence/2026-12-26/e157_framework_record_chain.txt
- research/evidence/2026-12-26/e158_mic_speaker_loopback.txt
- 本地分析脚本：qin2pro-local/E-157/{mp4probe.py,analyze.py,analyze2.py,analyze3.py,analyze_src.py}
- 录音文件：qin2pro-local/E-157/{vid2.mp4,vid5.mp4,vid5.wav}

## 下一步
- 通话 uplink 需插卡；BT 录音需对端；如需音高级验证，改用外部录音设备而非本机近场麦。
