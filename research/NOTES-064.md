# E-063 — E-057 音频慢速：DMA/采样率/时钟路径静态复核（设备仍失联，INCONCLUSIVE）

实验 ID / 日期 / 当前 commit: E-063 / 2026-12-23 / 项目 HEAD `a9c5b5d`（E-062 后）。状态：INCONCLUSIVE（仅离线静态复核，未上机）。

## 主假设及可证伪条件
- 主问题：E-057/E-059/E-060 的 48 kHz PCM hw_ptr 约 2.3–2.9k frames/s（4.8–6.1%）是否可由 1-stage DMA 链接节点参数、sprd_pcm_pointer_1stage 折算、AUD_DAC_CTL 采样率写入、或 clk_audif 时钟消费缺失在静态上解释。
- 可证伪：上述任一路径若存在 12× 量级的字段/计数错误 → 可解释；逐项复算全部自洽 → 这些路径无法解释，须改查物理寄存器（E-062）。

## 对照组及已知状态
- E-057（E-056 自研内核）2,931.9 frames/s；E-059（原厂 #2 内核）2,509.0；E-060-B 正常 Android GSI 2,322.6 → 慢速为共享 stock 4.4.147 音频栈。设备最后可确认状态：recovery bd31e489…、boot e0a0a46c…、vbmeta b8e0bf43… 未改。E-061 后 qin2pro ADB 失联；本轮 14:20:54 复测 adb devices -l 空、fastboot devices 空。

## 唯一因果变量 / 其余组件是否哈希相同
- 未上机，无因果变量，无镜像变化。纯源码/既有日志复核。

## 原厂/实验镜像 SHA-256 与大小
- 无新镜像。复核依据 E-057 v2 logs（qin2pro-local/E-057/logs/e057_run_v2/dmesg_t3.txt、result.txt）与 E-060-A result.txt；证据文本 research/evidence/2026-12-23/e063_audio_static_review.txt（4,133 B，sha256 cabc92e2…）。

## 构建环境、命令、退出码
- 无构建。只读源码复核（qin2pro-kernel-tree 的 sound/soc/sprd、drivers/dma/sprd_dma.c）与旧日志算术核对。

## 操作与真实设备身份/分区（脱敏）
- 无设备操作（qin2pro 仍 ADB/fastboot 空）。未刷写、未重启。

## 预期结果
- 若静态路径有错误应在复算中显现；若全部自洽，只能把根因留给设备侧读寄存器验证。

## 实际观察与完整日志链接
- DMA 1-stage：E-057 v2 dmesg_t3:2930-2956：chan=2 totsize=0x4100 period=0x1040 linklist_node_size=0x2a0；datawidth=1 fragmens_len=0xa0 block_len=0x820 trans_len=0x820 req_mode=0 irq_mode=2；src_step=4 dst_step=0 source_offset=0x1040 step_num=0x410 fact=2 node_bytes=0x820；4 个节点 src 0xf9250000/1040/2080/30c0、des 0x40021000、dev_id7、node_count4（chan1 对应 +2/+0x40021004/dev8）。与 `sprd-2stage-dmaengine-pcm.c:2240-2472` 的 fragments_len/block_len/trans_len/node_bytes 算法及 `sprd_dma.c:583-651`/`sprd_dma.h:62-64` 的掩码逐项一致，无截断。
- pointer：`sprd_pcm_pointer_1stage`（`sprd-2stage-dmaengine-pcm.c:2817-2869`）now_pointer=sprd_pcm_dma_get_addr(...)-runtime->dma_addr→bytes_to_frames→==buffer_size 归 0；`sprd-2stage-dmaengine-pcm.h:137-148` 取 dma_state.residue=SPRD_SRC_ADDR；`sprd_dma.c:440-450` get_src_addr=readl(base+0x10)|((readl(base+0x28)&0xF0000000)<<4)。未见算术/位宽错误。`is_use_2stage_dma` 判定 VBC_DAI_NORMAL 在 dma-2stage-usecase=2 下走 1stage，与日志 use 1 stage dma 一致。
- 采样率：E-057 v2 codec_t3 数字区 `0x0000 | 0x0005 0x0000 0x0780 0x03f1` → AUD_DAC_CTL(0x0c)=0x03f1 低4位=1=DAC_FS_MODE_48k；`sprd-codec.c:1225-1266` 48000→1 并 update_bits(DAC_FS_MODE_MASK)；`:4102-4138` sprd_codec_pcm_hw_params 写 da_sample_val=rate 并 set_sample_rate；`vbc.c:556-638` vbc_hw_params 只存 vbc.rate，`vbc-comm.c:1261-1324` vbc_da_src_set 48000 全 0(bypass)。全链无 12× 可疑点。
- 时钟：dev_runtime.dts:3297-3305 的 clk_audif muxed-clock 只有 3 父且全树无 consumer；E-060-A result.txt:31-35 六点全部 clk_audif 0 0 26000000 / clk_audio_gate 0 0 26000000 / vbc_eb 0 0 128000000 —— clk framework enable_count=0，但 APB gate 是 arch_audio_codec_audif_enable（sprd-audio-sharkl3.h:387-401）直接置位的，clk framework 看不到，不能据此判未开。
- web_search 4 组关键词（SPRD VBC hw_ptr slow / vbc_da_src_set / sprd_pcm_pointer_1stage / DAC_FS_MODE）无可用新来源；详见 research/evidence/2026-12-23/e063_audio_static_review.txt。

## 结论: INCONCLUSIVE
- 四条静态路径都复核自洽，未发现可解释 ~1/16 的算术/配置错误；根因仍未定，不能把慢速归给这些代码路径。
- 设备 ADB 失联未复测到设备（本轮仅只读静态）。

## 替代解释 / 局限
- 静态复核无法读取运行时 AON APB/PMU 物理寄存器；clk framework count 0 不能证明 APB gate 或 clk_audif 的实际选择位状态。未含新实验。

## 回退结果
- 无设备状态改动；无回退。

## 下一步
- 等用户长按电源键 ~10s → 确认 Android GSI serial Qin2ProSM2001021418 → adb reboot recovery → 确认 E-056 hashes → 按 E-062 白名单单寄存器读（AON_APB_EB0 bit17-19 等）；窗口外只读，10:00–12:00/19:00–23:00 才可出声。
