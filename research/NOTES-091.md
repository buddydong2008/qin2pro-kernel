# NOTES-091 — 音频慢速根因静态闭环：AON DMA 无 interrupts → 无 period 回调 → 无 period 唤醒

实验 ID：E-091
日期：2026-12-24（Round 77，20:40–21:00 UTC+0800）
当前 commit：40e6f0a（本轮仅新增文档，无内核/镜像改动）

## 主假设及可证伪条件
假设：Qin 2 Pro（s9863a）音频播放使用 AON DMA（dma-controller@40100000, sprd,aon-dma-v2.0），该节点在 BSP 与本机运行时 DT 中均无 `interrupts`；`drivers/dma/sprd_dma.c` 仅在存在 interrupts 属性时才 platform_get_irq + devm_request_irq，因此 AON DMA 无 IRQ → 描述符完成回调不执行 → `sprd_pcm_dma_buf_done()` 不执行 → `snd_pcm_period_elapsed()` 不调用 → 传统阻塞 PCM 写入收不到 period 唤醒，只能靠外部 status 轮询刷新 hw_ptr。
可证伪条件：若 AON DMA 节点存在 interrupts（本机运行时 DT 或任一 BSP dtsi），或 sprd_dma probe 无条件 request_irq，或 sprd_pcm_dma_buf_done 存在非 DMA IRQ 的调用路径，则假设不成立。

## 对照组及已知状态
- E-057/E-059/E-060：tinyplay（默认非 MMAP、阻塞 RW）播 48k WAV，hw_ptr 约 2.3–2.9k fps（48k 的 4.8–6.1%），dmesg 全程 0 条 `DMA Callback CALL`，/proc/interrupts 中 sprd_dma 计数 0。
- E-066：外部 ~9–10 Hz 读 /proc/asound status → 9,391.4 fps；紧循环读 status → 4.008295 s 播完 4.000 s WAV（47,900.7 fps，99.79%）。
- E-068：PCM_MMAP|PCM_NOIRQ|PCM_MONOTONIC 客户端，不读 status → write 4.034968 s / 47,584 fps（99.13%）。
- C-133/C-134：原厂 32-bit HAL 以 flags 0xb 打开 PCM（MMAP|NOIRQ|MONOTONIC）+ 时间戳轮询，无 pcm_write。

## 唯一因果变量 / 组件哈希
本轮为纯静态取证，无镜像、无刷写、无构建；设备 `qin2pro offline`。

## 关键源码/DT 证据（逐条）
1. dev_runtime.dts:4369-4379 sprd-pcm-audio dmas 全部指向 phandle 0xe0。
2. dev_runtime.dts:930-940 phandle 0xe0 = dma-controller@40100000 "sprd,aon-dma-v2.0"，属性仅 reg/#dma-cells/#dma-channels/sprd,full-type-offset/sprd,syscon-dma-glb/clock-names/clocks —— 无 interrupts。
3. dev_runtime.dts:706-716 AP DMA "sprd,ap-dma-v4.0" 有 interrupts=<0x00 0x32 0x04>（对照，I2S 用）。
4. qin2pro-kernel-tree/arch/arm64/boot/dts/sprd/sharkl3.dtsi:565、sharkle.dtsi:456、sharklj1.dtsi:684 —— 三平台 aon_dma 均无 interrupts（BSP 设计）。
5. drivers/dma/sprd_dma.c:1721-1726 条件取 IRQ；:1826-1829 条件 request_irq（注释 “if there is no irq, do not request”）；:1058-1069 dma_irq_handle；:790-852 sprd_dma_check_int。
6. sound/soc/sprd/platform/sprd-2stage-dmaengine-pcm.c:1323-1365 sprd_pcm_dma_buf_done（打印 + snd_pcm_period_elapsed）；:2689 cb_called 清零。
7. 同文件 :1040-1049 hw_params_config：非 I2S 分支 |SNDRV_PCM_INFO_NO_PERIOD_WAKEUP；:173-177 I2S 用 COMMON。
8. tinyalsa src/pcm.c:460-469（NOIRQ→NO_PERIOD_WAKEUP + noirq_frames_per_msec）、:1568-1590（mmap 轮询）、:1676-1691（阻塞 RW ioctl）。

## 预期结果
若假设成立：设备侧继续呈现“无 DMA Callback CALL / sprd_dma IRQ 0 / 阻塞客户端慢速 / MMAP+NOIRQ 客户端正常”四联征；源码与 DT 无相反证据。

## 实际观察与日志链接
- research/evidence/2026-12-24/e091_audio_period_wakeup_irq.txt（6,499 B，sha256 3fc6ee6757554c7bc8434cb6bfe6e8b4dd266cb9d54e80b4998065b1fc259166）
- 复用的运行证据：research/evidence/2026-12-23/e066_audio_polling_controls.txt、research/NOTES-067.md、NOTES-068.md、NOTES-069.md。

## 结论：PASS（静态根因闭环；运行时结论沿用 E-066/E-068 实测）
- C-132 由 INFERRED 升级为 CONFIRMED（静态链完整 + 与全部运行时观测一致）。
- 音频慢速不是 48k 采样时钟/codec/DAC 缺陷，而是“AON DMA 无 period 中断 + 阻塞型测试客户端”的组合效应。

## 替代解释 / 局限
- 未读 AON DMA 物理寄存器（E-061 宽范围读导致挂死的教训，禁止再扫描）；未做 IRQ trace / ftrace（CONFIG_FUNCTION_TRACER not set）。
- 未验证“给 AON DMA 补 interrupts”路线；AON DMA 的 GIC SPI 编号在本 BSP 全部 dtsi 中均未出现，属未知项，不得试刷。

## 回退结果
无镜像/无刷写，无需回退；设备保持 E-056 TWRP（recovery bd31e489…、boot e0a0a46c…、vbmeta b8e0bf43… 未改，本轮设备 offline 未操作）。

## 下一步
1) 音频侧按路线 A 结案：在 TEST-MATRIX 与 README 记录“验证音频须用 MMAP+NOIRQ 客户端或等价 HAL”，避免再用默认 tinyplay 判定。
2) 路线 B（内核补 AON DMA 中断）仅列为长期可选项，需 SoC 手册/原厂 aon-dma 中断证据。
3) 设备恢复后继续原计划：capture-after-reboot-pstore.sh + e083 解析 → clean E-056 platform A/B（e084）→ 必要时 E-090/E-089/E-080/E-059；再做 E-079 BT/FM insmod。
