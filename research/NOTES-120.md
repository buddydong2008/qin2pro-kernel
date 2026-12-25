# NOTES-120 — E-127：音频物理出声链路运行（MMAP+NOIRQ 客户端，低音量，19:09 窗口内）

- 日期：2026-12-25 19:09:25–19:09:30 UTC+0800（声测窗口 19:00–23:00 内）
- 当前 commit：2a6e0bf
- 设备：E-116 recovery（recovery `ced4388f…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未写），kernel 4.4.147 #1
- 目的：验证自研内核 + TWRP 环境下从 mixer 路由 → VBC → codec → AW87339 → 扬声器的完整物理出声路径；用户在场确认听感

## 主假设与可证伪条件

H-108：在正确设置 mixer（Speaker Function On、SPKL Mixer DACLSPKL Switch On 等 11 项）后，用 MMAP+NOIRQ 客户端播 1 kHz 4 s 单音会在扬声器发出可听声音，且播放后 mixer 可恢复到播放前状态。反证：播放期间 `aw87339 spk on` 未出现、或用户明确未听到声音。

## 脚本

- `qin2pro-local/E-127/e127_audio_acoustic_v2.sh`（sha256 `9052f1a5a4040c1fce3f10688774e383abb28e0deedc54d2200aff6bf01f1bf9`）
- 首版 v1 用错控制名（`SPKL Mixer DAC Switch` 等不存在）→ tinymix 只打印 usage，mixer 未变，作废；v2 按 E-068 已验证的 11 个控制名（`SPKL Playback Volume`/`HPL/HPR Playback Volume`/`DAC Playback Volume`/`HPL EAR Sel`/`HPL Mixer DACLHPL Switch`/`HPR Mixer DACRHPR Switch`/`SPKL Mixer DACLSPKL Switch`/`Virt HP Jack Switch`/`Speaker Function`/`Speaker Mute`）并改用 `contents` 快照。
- 音量：SPKL 1、HPL/HPR 1、DAC 1（低音量起步）；播放后写回默认（SPKL 1、HPL/HPR 7、DAC 2、其余 Off/0）。

## 实测结果（PASS）

```
START Fri Dec 25 11:09:25 GMT 2026 uptime=5924.90 uname=4.4.147
PLAYER_RC=0 T0=5924.99 T1=5929.21
E068_PLAYER flags=0xb fmt=PCM/2ch/48000/16 period=1024 count=4 avail_min=1024 start_threshold=1024 wav_bytes=768000 frames=192000
E068_PLAYER write_done frames=192000 write_seconds=4.035926 write_fps=47572.7
E068_PLAYER total_seconds=4.192671 overall_fps=45794.2 result=OK
MIXER_RESTORED=1
DONE Fri Dec 25 11:09:30 GMT 2026
```

- 播放时长 4.192671 s（WAV 4.000 s，含 150 ms drain），overall 45,794.2 frames/s = 48 kHz 的 95.4%；write_fps 47,572.7。
- `mixer_set.txt`/`mixer_restore.txt` 均 0 字节（无 tinymix 报错）；`mixer_before.txt` 与 `mixer_after.txt` 均 9,783 B 且逐字节相同 → MIXER_RESTORED=1。
- `mixer_during.txt`：Speaker Function=On、Speaker Mute=Off、SPKL Mixer DACLSPKL Switch=On、SPKL Playback Volume=01。
- dmesg：`[ 5925.062294] [ASoC:BOARD] aw87339 id=0 spk_on=1`、`[ 5925.067776] [ASoC:BOARD] aw87339_l spk on`；VBC trigger cmd:1→cmd:0、DAC01 fifo enable/disable、vbc_eq Enable/Disable 成对。

## 结论

PASS（软件/寄存器/dmesg 链路：mixer 路由生效 → PA `spk_on=1` → VBC 起停 → 4.19 s 播完 → mixer 复原）。
物理听感：**待用户确认**（19:09:25–19:09:30 是否听到 1 kHz 蜂鸣）。若用户确认听到 → H-108 CONFIRMED，TEST-MATRIX 音频 Android HAL/声学行升级为「PASS（TWRP 扬声器出声，听感确认）」；若未听到 → 需查模拟音量/PA 增益/听筒-扬声器切换。

## 局限

- 仅 TWRP recovery 环境、单声道源（立体声 1 kHz 同相）、4 s 单次；未测 Android HAL 播放/录音、音量档位听感、耳机/听筒切换。

## 回退

无分区写入；mixer 已逐字节恢复（MIXER_RESTORED=1）。