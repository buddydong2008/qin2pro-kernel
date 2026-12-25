# NOTES-124 — E-131..E-134：录音（ADC 捕获）通路打通与声学回环验证（Round 116）

- 日期：2026-12-25 20:18–20:46 UTC+0800
- 设备：E-116 recovery（recovery `ced4388f…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未写），kernel 4.4.147 #1
- 主假设：E-129 录音 -EIO 与播放慢速同源（AON DMA 无中断、无 period 唤醒），不是 ADC 通路缺失。

## 过程

| 实验 | mixer 路由 | 客户端 | 结果 |
|---|---|---|---|
| E-131 | E-129 六项 + VBC ADCL/ADCR DG Switch + AD01 EQ | tinycap 阻塞读 | -EIO，0 帧 |
| E-132 | `/vendor/etc/tiny_hw.xml:88-101` builtin-mic（ADC/ADC1 LRCLK=invert、ADCL MainMICADCL=1、Mic Function=1） | tinycap 阻塞读 | -EIO，0 帧 |
| E-133 | 同 E-132 | tinycap + 0.1 s 轮询 `pcm0c/sub0/status` | **rc=0，147,456 帧 / 3.12 s = 47,262 fps（98.5%）** |
| E-134 | 同 E-132 + 低音量扬声器播放 1 kHz 4 s | 同上（并发采集） | **rc=0**；FFT 主峰 996 Hz，900–1100 Hz 频带能量 6751（其余频带 ≤361） |

## 结论

- **录音通路本身正常**：数据持续流入 DMA，48 kHz 全速；E-129 的 -EIO 是阻塞读在无 period 唤醒时 `wait_for_avail` 超时（`kernel/sound/core/pcm_lib.c:1978` 返回 -EIO），与 E-057/E-059/E-060 播放慢速同根（C-132：AON DMA 无 `interrupts`）。
- **麦克风真实可用**：E-133 采集到房间噪声（peak 5809、-49.2 dBFS、非数字静音）；E-134 声学回环在 996 Hz 出现主峰 —— 扬声器 1 kHz 音被内置麦拾取。
- 结论：P4 音频「播放 + 录音」内核路径均 PASS；产品化需要一个刷新 hw_ptr 的客户端或补上 period 唤醒（AON DMA IRQ/VBC 中断）。

## 局限

- 仅 TWRP recovery；未运行 Android audio HAL 的录音（`AudioRecord`）路径；未做长时间录音与多采样率（44.1k 走 adc src 重配路径未测）。

## 回退

无分区写入；每次 mixer 均逐字节恢复（MIXER_RESTORED=1）。