# NOTES-126 — E-136：44.1 kHz 录音（adc_src 重配分支）通过（Round 118）

- 日期：2026-12-25 21:01:19–21:01:22 UTC+0800；设备 E-116 recovery 在线
- 目的：补上 E-133/E-134 未覆盖的 44.1 kHz 采集分支（`vbc_hw_params` 的 44100 走 `do_vbc_adc_src(true)`，把 ADC 源重配到 `codec_replace_adc_rate`）。

## 结果

- 同原厂 builtin-mic 路由 + 并发 status 轮询；`tinycap_static -r 44100 -b 16 -c 2 -p 1024 -n 4 -t 3` → **rc=0，135,168 帧 / 3.10 s = 43,603 fps（98.9% of 44.1k）**，cap.wav 540,716 B，MIXER_RESTORED=1。
- dmesg：`do_vbc_adc_src adc_src_rate[48000] vbc_ad_src_idx[0]`（两次）→ 44100 触发 adc_src 重配分支，`codec_replace_adc_rate` = DT `sprd-audio-card,codec-replace-adc-rate=<0xbb80>` = 48000（与 48 kHz 时走 close 分支相对照）。

## 结论

- 44.1 kHz 采集（含 adc_src 重配路径）PASS；依旧需要轮询客户端（同 C-132/C-201 机制）。
- 覆盖：48 kHz（E-133/134）、44.1 kHz（E-136）两种采样率录音均通过。

## 回退
无分区写入；mixer 逐字节恢复。