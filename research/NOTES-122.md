# NOTES-122 — E-129：tinycap 构建与 TWRP 录音尝试（Round 114）

- 日期：2026-12-25 19:39–19:46 UTC+0800
- 当前 commit：db93f12
- 设备：E-116 recovery（recovery `ced4388f…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未写）
- 目的：为音频闭环补「录音」一侧，验证 VBC ADC → codec 捕获路径

## 构建

- VM los-b1 `aarch64-linux-gnu-gcc 11.4.0 -O2 -static` 编 tinyalsa `utils/tinycap.c` + `src/{pcm,pcm_hw,mixer,mixer_hw,limits,snd_card_plugin}.c`（排除 mixer_plugin.c/pcm_plugin.c，其依赖外部 snd_utils 符号）→ `qin2pro-local/E-129/bin/tinycap_static` 752,312 B sha256 `330aab48579293817654539cecce2e8f46e49a18bd8a37a4b559c2b79158a898`。

## 实测

1. 首次用 `-T 3` → `invalid option -- 'T'`（此版 tinycap 用 `-t 秒数`）。
2. 改 `-t 3`，按猜测路由设置 6 个 mixer 控制：`MIC Bias Switch=1`、`Mic Function=1`、`ADCL/ADCR Mixer MainMICADCx Switch=1`、`ADCL/ADCR Capture Volume=4`。
3. 结果：`TINYCAP_RC=1 T0=1804.85 T1=1806.98`（约 2.1 s 后）`Error capturing samples - 5 (Input/output error)`，`Captured 0 frames`，cap.wav 仅 44 B 头；`MIXER_RESTORED=1`（before/after 逐字节同）。

## 结论

INCONCLUSIVE：tinycap 可运行，但 recovery 下按当前 6 项控制录音路径报 EIO（0 帧）。可能原因：捕获通路还需要其它 mixer 开关（如 `VBC ADCL DG Switch`、`ADCL Mixer` 上游、`ADC LRCLK` 等）或 TWRP 未启用 ADC 供电/时钟；未影响播放路径（E-127）。

## 下一步

- 对照播放路径的 mixer 设置规律，逐一打开 VBC ADC DG/ADC 电源相关开关再试；
- 或在 Android（stock）下用 tinycap 复核硬件本身能录（确认非内核问题）。

## 回退

无分区写入；mixer 已复原。