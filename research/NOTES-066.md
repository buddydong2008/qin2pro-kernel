# E-065 — E-057 音频慢速：DMA period 回调缺失 + /proc 状态读唤醒侧效的静态证据（INCONCLUSIVE，待机验证）

实验 ID / 日期 / 当前 commit: E-065 / 2026-12-23 / 项目 HEAD `f113679`（E-064 后）。状态：INCONCLUSIVE（仅离线静态复核与既有 E-057 v2 日志；未上机）。

## 主假设及可证伪条件
- 主假设 H-073：E-057/E-059/E-060 的 48k PCM hw_ptr ~2.3–2.9k frames/s 慢速来自「无 DMA period 回调（sprd_pcm_dma_buf_done 从未被调）」，而 1 Hz 的 /proc/asound/card0/pcm0p/sub0/status 读本身调用 snd_pcm_update_hw_ptr 并通过 runtime->twake wake_up 唤醒写线程，每次读放行约一个 buffer（4160 帧）→ 测得的 hw_ptr 曲线是测量副作用。
- 可证伪：若设备恢复后不读 /proc 仍有 <2s 一次进度（不可能，无回调应 2s 超时 -EIO）或 /proc/interrupts sprd_dma 计数非 0 → 假设被推翻；若裸跑 ~2s 报 -EIO 且计数 0 → 支持。

## 对照组及已知状态
- E-057 v2（E-056 自研内核 TWRP）2,931.9 frames/s=48k 6.1%；E-059 原厂 #2 2,509.0（5.2%）；E-060-B 正常 Android GSI 2,322.6（4.8%）→ 共享 stock 4.4.147 音频栈。设备 17:23 复测 adb devices -l 空、fastboot devices 空（E-061 后失联）。
- E-056 最后确认态 recovery bd31e489…、boot e0a0a46c…、vbmeta b8e0bf43… 未改。

## 唯一因果变量 / 其余组件是否哈希相同
- 无上机、无镜像变化，纯既有日志+源码复核。输入: qin2pro-local/E-057/logs/e057_run_v2/dmesg_t3.txt（2982 行,210,775 B）; result.txt; tinyplay.log 0 B; qin2pro-local/work/e059_audio_test_v2.sh。

## 原厂/实验镜像 SHA-256 与大小
- 无新镜像。复核对象为 E-057 v2（E-056 recovery bd31e489…）。证据文 research/evidence/2026-12-23/e065_audio_dma_callback_static.txt（5,104 B，sha256 144f9f902b7a877e1dc5a07bc92a5121a652b018d99a3be6331416968c5df81c）。

## 构建环境、命令、退出码
- 无构建。命令：对 E-057/E-059/E-060 全部 playback 日志 grep 'DMA Callback CALL' → 0 命中；读 pcm_lib.c/pcm_native.c/pcm.c/sprd-2stage-dmaengine-pcm.c/sprd_dma.c 源码并核对行号（源码 qin2pro-kernel-tree @02656cbf）。

## 操作与真实设备身份/分区（脱敏）
- 无设备操作。17:23:56 adb devices -l 空、fastboot devices 空；未刷写、未重启。

## 预期结果
- 若 H-073 成立：E-057 v2 的 6s RUNNING 无 EIO 只能由 1Hz status 读续命；不读 status 时 ~2s 内 wait_for_avail 超时 -> -EIO；/proc/interrupts 的 GICv3 82 sprd_dma 计数 0。

## 实际观察与完整日志链接
- 无 'DMA Callback CALL'（全日志 0 命中）。宏 sp_asoc_pr_info（sprd-asoc-common.h:60-64）要求 SP_AUDIO_DEBUG_BASIC，默认开（:33 + sprd-asoc-common.c:36）；dmesg:2922 的同宏行证明 flag 开。sprd_pcm_dma_buf_done（sprd-2stage-dmaengine-pcm.c:1323-1365）:1332 首次 if(!rtd->cb_called) 设 1 并 :1334 打印；rtd->cb_called 每次 hw_params :2689 重置；dmesg:2938 回调已注册 → 6s 内一次都没调（snd_pcm_period_elapsed 也未发生）。
- IRQ 路径存在：sprd_dma.c:1058-1069 入口、:790-852 check、:826-831 cycle==1 调 callback；:733-734 由末节点 is_end>1 置 cycle，dmesg:2937 is_end=2 → 若中断被识别会回调。pr_dma 在未定义 SPRD_DMA_DEBUG 时为空（:35-40），'DMA channel' 0 条不能当无中断证据。E-057 播放未采 /proc/interrupts（待测）。
- 状态读副作用：pcm.c:450-465 proc_status_read→snd_pcm_status→pcm_native.c:756-757 snd_pcm_running 时 snd_pcm_update_hw_ptr；pcm_lib.c:487→snd_pcm_update_state→:228-230 if(runtime->twake && avail>=twake) wake_up(&runtime->tsleep)；:2057-2059 写线程设 twake 后 wait_for_avail。
- wait_for_avail:1903-1926 wait_time=max(2, period*2/rate)=2s，:1949 schedule_timeout，:1974-1979 timeout → -EIO。E-057 v2 6s RUNNING、tinyplay.log 0 B（无错）→ 只能是被 1s 一次的 status 读唤醒。
- 数字吻合：t1..t6 uptime 544.12/545.25/546.37/547.60/548.73/549.85，hw_ptr 4320/8240/12160/13120/17200/21120；步差 +3920/+3920/+960/+4080/+3920，间隔 1.13/1.12/1.23/1.13/1.12s，总 +16800≈4×4160；avg 2,931.9。e059_audio_test_v2.sh:26-37 每轮 sleep1 后 cat status → 1Hz。snd_pcm_lib_write1:2045-2047 入口的 update 只在写线程醒着时跑，不能替代唤醒。→ 每次读≈放行一个 buffer 的强嫌疑。
- 完整证据: research/evidence/2026-12-23/e065_audio_dma_callback_static.txt。

## 结论: INCONCLUSIVE
- 静态证据强支持 H-073（无 period 回调 + 1Hz /proc status 读副作用），但无设备侧验证（设备 ADB/fastboot 空），不能宣布根因；保留为 HYPOTHESIS。

## 替代解释 / 局限
- 仅离线：无 /proc/interrupts 播放时计数、无无读对照、无 DMA 物理寄存器数据；'DMA Callback CALL' 依赖 dmesg buffer 完整覆盖（dmesg 2982 行起 375.677 前？覆盖 543.09 起，是）。snd_pcm_lib_write1 入口更新 hw_ptr 的次路径未排除。E-060 也同 shape 未逐表算。

## 回退结果
- 无操作；无回退。

## 下一步
- 设备恢复（用户长按 ~10s）确认 E-056 哈希后：① 不改任何东西先读 /proc/interrupts 82 基线；② 不读 /proc 播放看 ~2s 是否 -EIO（若设备要出声须在 10–12/19–23 窗口）；③ 对照读/不读 hw_ptr；按 E-062 白名单别全范围读。窗口外只读。
