# E-066 — 音频慢速根因定位：缺 period 唤醒下的 status 轮询节流；紧轮询 48 kHz 实时（PASS）

实验 ID / 日期 / 当前 commit: E-066（执行） / 2026-12-23 / 执行时项目 HEAD `c8bea3d4d0008f499b92b4f3c68177b2aaecf283`（此前本文件为 NOT_RUN 预案；19:08–19:53 窗口内执行并落库）。

## 主假设及可证伪条件
- 原 H-073：E-057 音频慢速 = `sprd_pcm_dma_buf_done` 从未被调用（无 DMA period 回调）+ 1 Hz `/proc/asound/card0/pcm0p/sub0/status` 读的 `snd_pcm_update_hw_ptr`→twake `wake_up` 副作用；当时的预测是不读 /proc 播放约 2 s 会 -EIO 退出。
- 本轮验证的问题：是 48 kHz 硬件采样时钟变慢，还是缺 period 唤醒时 ALSA 写端靠外部 status 读触发 hw_ptr 刷新并唤醒才前进？
- 可证伪条件：若紧轮询 status 下 4.000 s 的 48 kHz WAV 仍耗时远超 4 s（或 hw_ptr 不随读取频率变化），则“轮询节流/缺 period 唤醒”解释不成立；若紧轮询约 4 s 播完且 0 DMA Callback CALL / sprd_dma IRQ 0，则确认。

## 对照组及已知状态
- E-057 v2（E-056 自研内核 TWRP，1 Hz status 读）2,931.9 frames/s（48k 6.1%）；E-059 原厂 #2 2,509.0；E-060-B 正常 Android GSI 原厂 #2 2,322.6（H-069/H-071 REFUTED，排除自研内核与 TWRP 环境）。
- E-065 静态：全部 playback 日志 0 条 `DMA Callback CALL`；pcm_lib.c 的写端部分写/超时语义；AON DMA 无 interrupts 的 DT/driver 结构。
- 设备 TWRP recovery E-056：recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`；uname `4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC aarch64`。

## 唯一因果变量 / 其余组件是否哈希相同
- 唯一因果变量：播放期间读取 `/proc/asound/card0/pcm0p/sub0/status` 的频率。run1 = 不读 5 s；hifreq2 = ~9–10 Hz（30 点）；pollbusy = 紧循环（t0–t1 间 34 轮循环）。
- 其余相同：同一 `/data/local/tmp/e057_tone.wav`（768,044 B：44 B header + 768,000 B PCM = 192,000 帧 = 4.000 s@48 kHz）、同一 tinyplay_static 参数 `-D 0 -d 0 -p 1024 -n 4 -E`、同一低音量 mixer 路由、同一 E-056 recovery 镜像（未重刷、分区哈希不变）。

## 原厂/实验镜像 SHA-256 与大小
- 本轮无新镜像、无构建；设备 recovery `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`，boot `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`，vbmeta `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`。
- 脚本：e066_nopoll_test.sh sha `227a6b8e…`；e066_hifreq2.sh sha `fe30225a…`；e066_pollbusy.sh sha `e12869a4…`（完整 sha 与副本见 evidence）。

## 构建环境、命令、退出码
- 无构建。窗口内通过 adb 执行：19:08 `sh /data/local/tmp/e066_nopoll_test.sh`（run1）；19:32 `sh /data/local/tmp/e066_hifreq2.sh`；19:34 `sh /data/local/tmp/e066_pollbusy.sh`。
- 脚本 VM 侧来源：`qin2pro-local/E-066/prep/`；日志已 pull 到 `qin2pro-local/E-066/logs/{run1,hifreq2,pollbusy}`。

## 操作与真实设备身份/分区（脱敏）
- 仅 `adb -s qin2pro` 只读采集 + mixer 设置/恢复（无刷写、无重启、无内核模块加载）。
- 设备身份：qin2pro recovery（TWRP，E-056，transport_id=2）；boot/vbmeta/recovery 分区哈希见上，19:53 只读复核未变。

## 预期结果
- 若轮询节流：吞吐应随读取频率提高；紧轮询时 4.000 s 音频应在约 4 s 内完成，hw_params 仍 48000/S16_LE/2ch，dmesg 0 条 DMA Callback CALL，sprd_dma IRQ 计数仍 0。
- 若硬件采样时钟仅 ~4 kHz：无论怎样紧轮询，4.000 s 音频都需约 48 s，且 hw_ptr 增速不变。

## 实际观察与完整日志链接
- run1（19:08）：uptime 2403.23→2408.37；tinyplay pid 848；ALIVE_AFTER_5S yes；WAIT_RC=143（kill 15）；tinyplay.log 0 B；trigger Playback cmd:1 `2403.433759` → cmd:0 `2408.325670`；STOP drain cnt_1=589；dmesg 0 条 `DMA Callback CALL`；sprd_dma IRQ 前后 0。→ 原 H-073 的“~2 s -EIO 退出”预测被反证（部分写返回 xfer + tinyplay -E 后 `pcm_wait(-1)`）。
- hifreq2（19:32）：30 点 ptr_raw；i1 RUNNING hw_ptr 1760/appl 4480 @tstamp 1798025558.023050639 → i29 hw_ptr 31120/appl 34320 @1798025561.149307252；Δt=3.1262567 s，Δhw=29360 → 9,391.4 frames/s；每个 ~0.107 s 采样步进 960–1040 帧（约一个 1024 帧写块）；i8 抓 codec_t：AUD_DAC_CTL=0x03f1、模拟区非 0；clk_play：clk_audif/clk_audio_gate/vbc_eb/aud_eb/audif_eb framework enable/prepare=0/0；alive_at_end yes，wait_rc=143；sprd_dma IRQ 0；stop drain cnt_1=560。
- pollbusy（19:34:47–51）：tinyplay pid 2017 rc=0；t0=3968.92 t1=3973.08 loops=34；tinyplay.log `Played 768000 bytes. Remains 0 bytes.`；dmesg trigger cmd:1 `3969.025745` → cmd:0 `3973.034040` = 4.008295 s → 192,000 帧 / 4.008295 s = 47,900.7 frames/s（48,000 的 99.79%）；STOP drain cnt_1=462；sprd_dma IRQ 前后 0；dmesg 0 条 `DMA Callback CALL`。
- 完整证据：`research/evidence/2026-12-23/e066_audio_polling_controls.txt`；脚本副本 `e066_nopoll_test.sh.txt`、`e066_hifreq2.sh.txt`、`e066_pollbusy.sh.txt`；本地原始日志 `qin2pro-local/E-066/logs/`。

## 结论: PASS
- 根因机制运行上确认：E-057/E-059/E-060 的 ~2.3–2.9k frames/s 不是 48 kHz 采样时钟变慢，而是缺 DMA period 唤醒（无 DMA 完成回调；AON DMA 节点无 interrupts 是源码/DT 推断）时，写线程只在外部 `/proc/asound/.../status` 读更新 hw_ptr 并经 twake 唤醒后才前进；轮询频率决定表观速度，紧轮询恢复 48 kHz 实时（4.008 s / 4.000 s，99.79%）。
- H-073 原预测（无读取→~2 s -EIO 退出）REFUTED；其“0 条 DMA Callback CALL”观测保留。新增 H-074（CONFIRMED，运行对照）、C-131（CONFIRMED）与 C-132（INFERRED，AON DMA 无 interrupts）。

## 替代解释 / 局限
- 未做声学测量（人耳/麦克风/示波器）；48 kHz 结论基于 ALSA 帧计数、dmesg trigger 时间、WAV 大小与 tinyplay 完成日志；“声音是否可听”不在本实验判据内。
- pollbusy 是测试触发器（每秒数十次 status 读），不是产品级修复；CPU 开销、掉帧风险、长时间稳定性未测。
- 未验证原厂 Android 音频 HAL 在正常播放时如何规避该问题（可能自身轮询/不同 PCM flags/其它路径）；AON DMA 无 interrupts 的因果由 DT/driver 源码+运行时无 IRQ/无 Callback 推断，未通过寄存器/IRQ 路由硬件级证明。

## 回退结果
- 未改内核/分区/引导；仅 mixer 设置。测试后已恢复 10 个控制至默认，`diff --strip-trailing-cr logs/run1/mixer_before.txt logs/mixer_restored.txt` 为空（rc=0，mixer_restored sha `d7c96daa…`）；设备 19:53 仍在线，recovery/boot/vbmeta 哈希未变。

## 下一步
- 更新 CLAIMS/HYPOTHESES/README/AUDIT/SHA256SUMS 并提交推送（本轮完成）。
- P4 音频后续：查原厂 Android HAL/音频策略如何使用 PCM（是否持续刷新 hw_ptr 或不同 flags）；如需根治，评估为 AON DMA/VBC 补中断唤醒或采用不依赖 period 唤醒的客户端策略，修改前先做离线源码/DT 分析并单独授权。
- 声测仍仅限本地 10:00–12:00/19:00–23:00；boot 保持原厂。
