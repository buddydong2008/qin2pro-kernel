# E-068 — tinyalsa MMAP+NOIRQ 客户端运行时验证：无需外部 status 轮询即达 99.13% 48 kHz（运行 PASS）

实验 ID / 日期 / 当前 commit: E-068（TWRP 实机运行） / 2026-12-23 / 项目 HEAD `567f32d715c6608fb7b609ffc1664a2e12d9d035`（E-067 已提交）。设备 E-056 TWRP，recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`，未刷写/未重启。

## 主假设及可证伪条件
- 假设 H-075（运行预测）：在 E-056 TWRP（AON DMA 无 period 唤醒）上，显式 `PCM_MMAP|PCM_NOIRQ|PCM_MONOTONIC` 的 tinyalsa 客户端按 avail_min 自行轮询、不读 `/proc/asound/.../status`，也能按 48 kHz 实时（≈99%）播完。
- 可证伪条件：4.000 s 48 kHz WAV 的写入耗时显著超过 4 s（如仍为 2.3–2.9k fps）、`pcm_mmap_write` 返回错误，或结果依赖任何外部 `/proc/asound/.../status` 读取。

## 对照组及已知状态
- E-066（CONFIRMED）：E-056 TWRP 上紧轮询 `/proc/asound/.../status` 的 tinyplay 在 4.008295 s 播完 4.000 s WAV（47,900.7 fps，99.79%）；不读 status 时 5 s 仍存活但无法量化表观速率；~9–10 Hz status 轮询仅 9,391.4 fps；dmesg 0 条 `DMA Callback CALL`、sprd_dma IRQ 0。
- E-067（静态）：原厂 32-bit HAL `out_write` 所有 `pcm_open` flags=0xb（PCM_MMAP|PCM_NOIRQ|PCM_MONOTONIC）并使用 `pcm_mmap_write`；tinyplay 默认 flags=PCM_OUT 非 MMAP 阻塞写。
- 测试前 mixer 读数保存在 `mixer_before.txt`（sha256 `dceb8c21…`）；测试低音量路由生效（播放后 mixer 读数 SPKL/HPL/HPR Playback Volume=01、DAC Playback Volume=01、Speaker Function=On、HPL/HPR/SPKL Mixer DAC Switch=On，dmesg 有 `aw87339 id=0 spk_on=1`/`aw87339_l spk on`）。

## 唯一因果变量 / 其余组件是否哈希相同
- 唯一变量：客户端从 tinyplay 默认非 MMAP 阻塞写，改为自建 `e068_noirq_player`（flags=0xb，PCM_MMAP|PCM_NOIRQ|PCM_MONOTONIC，period=1024/count=4/avail_min=1024，按 1024 帧 chunk 调 `pcm_mmap_write`）。内核、recovery、WAV、mixer 路由、tinyalsa 源码版本（HEAD 0310596）其余相同。
- 播放脚本在 player 运行期间不读取 `/proc/asound`；仅用 `/proc/uptime` 做前后包夹，player 退出后才读 post_status/dmesg/interrupts。
- 测试后分区只读复核：recovery `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`、boot `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`、vbmeta `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`，与 E-056/E-057 相同，未写设备。

## 原厂/实验镜像 SHA-256 与大小
- 自建客户端二进制：`e068_noirq_player`，767,512 B，sha256 `1f3e286e51e76cfeb907cd43db1d0c1a981329ec224d0cd89582895215b2c604`；ELF64 AArch64 EXEC static NO_INTERP；源代码 5,449 B sha256 `152ecb2e…`。
- 测试 WAV：`/data/local/tmp/e057_tone.wav` 768,044 B（44 B header + 768,000 B PCM = 192,000 frames = 4.000 s @48 kHz/2ch/S16_LE）。
- 无新内核镜像；设备仍为 E-056 recovery `bd31e489…`。

## 构建环境、命令、退出码
- VM los-b1（`cloud-idle/project-build.sh --project qin2pro`）；`aarch64-linux-gnu-gcc (Ubuntu 11.4.0-1ubuntu1~22.04.4) 11.4.0`，`-O2 -static`，链接 tinyalsa 源码（limits/mixer/pcm/pcm_plugin/pcm_hw/snd_card_plugin/mixer_plugin/mixer_hw）。构建 RC=0；仅 `pcm_mmap_write` deprecated 与 static glibc `dlopen` 编译告警（`E-068/logs/build.log` sha256 `c19d0dfd…`）。
- 测试命令：`adb -s qin2pro shell sh /data/local/tmp/e068_noirq_test.sh`（设备本地时间 2026-12-23 21:07:50–21:10，窗口内）；脚本退出码 0，player 退出码 0。

## 操作与真实设备身份/分区（脱敏）
- 设备：`qin2pro recovery`（E-056 TWRP，uname `Linux localhost 4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC aarch64`，`/proc/version` 为 `Linux version 4.4.147 (builder@qin2pro-build) (gcc version 4.9.x 20150123 (prerelease) (GCC) ) #1 SMP PREEMPT 2026-12-23 06:00:00 UTC`）。
- 操作：push 客户端与脚本至 `/data/local/tmp`；设置 10 项低音量 mixer 路由；运行 player；播放后只读采集 status/dmesg/interrupts；恢复 mixer。未加载模块、未刷写、未重启。

## 预期结果
- 若 H-075 成立：写入 192,000 帧耗时约 4.0 s（≈48,000 fps，≥95% 即可视为实时），`pcm_mmap_write` 全部成功，`pcm_stop/pcm_close` rc=0，无需外部 status 读；dmesg 可出现正常 VBC/aw87339 启停日志但无 DMA period 回调、sprd_dma IRQ 0。

## 实际观察与完整日志链接
- `player.log` 全文：
  - `E068_PLAYER flags=0xb fmt=PCM/2ch/48000/16 period=1024 count=4 avail_min=1024 start_threshold=1024 wav_bytes=768000 frames=192000`
  - `E068_PLAYER opened buffer_frames=4096 open_seconds=0.005460`
  - `E068_PLAYER write_done frames=192000 write_seconds=4.034968 write_fps=47584.0`
  - `E068_PLAYER drain_sleep_ms=150 post_avail=576 post_buffer=4096 htstamp_ret=0 htstamp_sec=9556.112621241 total_seconds=4.191714 overall_fps=45804.7`
  - `E068_PLAYER pcm_stop_ret=0 pcm_close_ret=0 result=OK`
- `player_bracket.txt`: start_uptime=9552.06, player_rc=0, end_uptime=9556.29。
- dmesg 过滤日志：`9552.073229 vbc_startup VBC(DAC01)`；`9552.078004 vbc_hw_params VBC(DAC01)`；`9552.133860 aw87339 id=0 spk_on=1`；`9552.139525 aw87339_l spk on`；`9556.270250 vbc_da01_fifo_enable_raw wait fifo empty 2 channel, cnt_1=565, cnt_2=0`；`9556.270583 vbc_hw_free`；`9556.270595 vbc_shutdown`；无 `DMA Callback CALL`。
- `/proc/interrupts`: GICv3 82 Level `sprd_dma` 全 0；`post_status.txt`: `closed` / `closed`。
- 证据文件：`research/evidence/2026-12-23/e068_noirq_client.txt`（sha256 `5c387714…`），源码副本 `e068_noirq_player.c.txt`（`152ecb2e…`）、脚本副本 `e068_noirq_test.sh.txt`（`f9681841…`）、构建日志 `e068_build.log.txt`（`c19d0dfd…`）、构建信息 `e068_build_info.txt`（`093712b7…`）。
- 本地原始目录：`C:/Users/drq-b/dsh/qin2pro-local/E-068/logs/e068_run/`（player.log、player_bracket.txt、dmesg_filtered.txt、interrupts.txt、post_status.txt、mixer_before.txt、mixer_after_reset.txt、mixer_restored.txt、script.log）；二进制 `E-068/bin/e068_noirq_player`。

## 结论: PASS（H-075 运行预测成立）
- 4.000 s WAV 写入 4.034968 s = 47,584.0 fps（48k 的 99.13%）；含 150 ms drain sleep 的总时长 4.191714 s（overall_fps=45,804.7）。与 E-066 紧轮询 tinyplay 的 4.008295 s / 99.79% 同一量级。
- 因播放期间没有任何外部 `/proc/asound` 读取，这一结果直接证明：在 AON DMA 无 period 唤醒时，MMAP+NOIRQ 客户端可自行轮询达到 48 kHz 实时；E-057/E-059/E-060 的低速是 tinyplay 默认非 MMAP 阻塞写 + 外部低频 status 读的测试工具现象，不是采样时钟或硬件/DMA 频率变慢。

## 替代解释 / 局限
- 仅验证 TWRP 下自建客户端与 4 s 单次播放；未测试原厂 Android HAL 运行、连续长播、多流、暂停/恢复或睡眠唤醒；无听感/声学/示波器测量。
- `pcm_mmap_write` 在 tinyalsa 中标记 deprecated（原厂 HAL 也使用同类调用）；静态 glibc `dlopen` 警告对已链接的 PCM 路径无影响（open/write/stop 均成功）。
- `pcm_get_htimestamp` 返回 `htstamp_sec=9556.112621241`（未校准为 UTC 比较用），post_avail=576 表明 150 ms 后仍有 576 帧未消费/可写，未做周期签名追踪；`overall_fps` 含人为 drain sleep，不作为实时率主指标。
- 测试脚本内 `tinymix_static -D 0 reset` 本版本不支持（输出 usage），已按 `mixer_before.txt` 手动恢复 11 个控制项并 `diff -u` 验证一致（`mixer_restored.txt` sha256 同 `mixer_before.txt` = `dceb8c21…`）；路由生效有 mixer 回读值与 aw87339 dmesg 双重佐证。

## 回退结果
- 无镜像写入/内核修改，无需镜像回退；mixer 已恢复为测试前默认值（diff 为空，rc=0）；设备仍在线 E-056 TWRP，三分区哈希未变。

## 下一步
- 将自建 MMAP+NOIRQ 客户端作为 TWRP 音频回归/验证工具（不是内核修改）；在授权窗口内可做更长时长/重复播放验证；继续 P4 其他子系统/整体 P0–P5 重建；boot 保持原厂。
