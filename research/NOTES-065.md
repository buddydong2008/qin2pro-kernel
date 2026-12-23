# E-064 — E-057 v2 t3 VBC 播放态寄存器 dump 离线解码（INCONCLUSIVE）

实验 ID / 日期 / 当前 commit: E-064 / 2026-12-23 / 项目 HEAD `1c4d98c`（E-063 后）。状态：INCONCLUSIVE（仅离线解码既有 E-057 v2 t3 dump，未上机）。

## 主假设及可证伪条件
- 主问题：E-057 v2 的 t3 播放态 VBC 寄存器 dump 是否出现使能缺位/水位异常，可直接解释 48 kHz PCM hw_ptr 约 2.3–2.9k frames/s 的 ~1/16 慢速。
- 可证伪：若 VBC_ENABLE_CTRL 的 DAC01 FIFO/DMA 位、VBC_CHN_EN、DGMIXER_EN 有缺位，或 FIFO 水位与 VB_DA01 常量不符 → 支持；全部相符 → 该 dump 不能解释慢速。

## 对照组及已知状态
- E-057 v2（E-056 自研内核 TWRP）：hw_ptr t1..t6=4320/8240/12160/13120/17200/21120（2,931.9 frames/s，48k 6.1%）；t3 hw_ptr=12160。设备最后状态 recovery bd31e489…、boot e0a0a46c…、vbmeta b8e0bf43… 未改；qin2pro ADB/fastboot 15:05 仍空（E-061 后）。

## 唯一因果变量 / 其余组件是否哈希相同
- 无上机、无镜像变化，纯既有日志复核：E-057 v2 t3 的 vbc_t3.txt 5,447 B sha256 217df144…；codec_t3.txt 873 B sha256 a3f1a9af…；result.txt 3,149 B sha256 b0ccbd45…。e064 证据文 2,667 B sha256 ec3b3217…。

## 原厂/实验镜像 SHA-256 与大小
- 无新镜像。对应运行态=E-057 v2（E-056 recovery bd31e489…）；输入文件见上。

## 构建环境、命令、退出码
- 无构建。离线解析 vbc_t3.txt 的 0xNNNN | w0 w1 w2 w3 四字并对照 vbc-comm.h 位段定义（qin2pro-kernel-tree @02656cbf：vbc-comm.h:688-704,212-213,912-919,903-911,980-984,757-768,770-779,856-863；vbc-comm.c:1261-1324；vbc.c:702-778）。

## 操作与真实设备身份/分区（脱敏）
- 无设备操作。15:05:21 adb devices -l 空、fastboot devices 空；未刷写、未重启。

## 预期结果
- 若门控缺位/水位异常，t3 dump（hw_ptr 12160、state RUNNING）应显示相关 enable 位为 0 或水位为 0。

## 实际观察与完整日志链接
- 0x0018 VBC_ENABLE_CTRL=0x00000303 → bits0,1 DAC0/1_FIFO_EN=1、bits8,9 DAC0/1_DMA_EN=1，余0；0x00C8 VBC_CHN_EN=3 → DAC0/1_DP_EN=1；0x0044 bit16,17 DGMIXER_EN=1；0x0048 EQ6_EN/ALC_EN=1 → 播放通路使能位齐。
- 0x0094 VBC_DAC_SRC_CTRL=0 → vbc_da_src_set(48000) 应得 val=0（48k bypass，无异步 SRC）。0x00E4 VBC_DAC01_FIFO_LVL=0x0001e050 → AF_LVL=80、AE_LVL=240，等于 vbc-comm.h:212-213 的 VB_DA01_FULL_WATERMARK=80、VB_DA01_EMPTY_WATERMARK=240；0x00BC/0x00C0=0x00210250 → BIT18(DACx_FIFO_EMPTY)=0，FIFO 非空。0x0040 DAC_PATH_CTRL=0。
- 完整逐位表：research/evidence/2026-12-23/e064_vbc_playback_register_decode.txt（2,667 B，sha256 ec3b3217656a550abe0bcf8f0d3f578186c5f7ed080010f35948d0877a1f0bb6）。

## 结论: INCONCLUSIVE
- t3 的 VBC DAC01 使能位/水位全部符合驱动预期；未发现有「门控位为 0 / FIFO 阈值为 0 / DAC_SRC 错配」的寄存器异常。只排除 VBC 核心使能位缺位这一静态候选；不能证明 APB 时钟门控或模拟时钟状态，根因仍待设备侧白名单只读。

## 替代解释 / 局限
- 纯离线；单点 t3 dump，无前后对照曲线；vbc-comm.h 位段解释按源码，硬件保留位含义未知；不能读 AON APB 门控（E-062 白名单模块待上机）。

## 回退结果
- 无操作，无需回退。

## 下一步
- qin2pro 恢复后先核 E-056 哈希再按 E-062 白名单单寄存器读取（AON_APB_EB0 bit17-19 等）；窗口外只读；boot 保持原厂。