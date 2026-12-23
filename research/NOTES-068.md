# E-067 — 原厂 Android 音频 HAL 静态复核：MMAP+NOIRQ 时间戳轮询，不依赖 period 唤醒（静态 PASS）

实验 ID / 日期 / 当前 commit: E-067（静态分析） / 2026-12-23 / 项目 HEAD `657380884c74666982fcc92a9f3b97c00444fb99`（E-066 已提交）。设备仍为 E-056 TWRP，未刷写/未重启/未构建。

## 主假设及可证伪条件
- 假设 H-075：原厂 Android 音频 HAL（`/vendor/lib/hw/audio.primary.sp9863a.so`）通过 `pcm_open(..., PCM_OUT|PCM_MMAP|PCM_NOIRQ|PCM_MONOTONIC)` + 时间戳/缓冲轮询写入 PCM，从而不依赖 E-066 证实的“AON DMA 无 period 唤醒”；E-057/E-059/E-060 的慢速来自测试工具 tinyplay 默认的非 MMAP 阻塞写路径，而非原厂 HAL 或 48 kHz 硬件时钟。
- 可证伪条件：若 `out_write` 内 `pcm_open` 的 flags 不含 `PCM_NOIRQ`（不是 `0xb`），或 `out_write` 使用 `pcm_write`/`pcm_writei`（非 MMAP 阻塞写），或 `audio_hw.xml` 显示依赖中断播放，则假设不成立。

## 对照组及已知状态
- E-066（CONFIRMED）：E-056 TWRP 上不读 `/proc/asound/.../status` 5 s tinyplay 仍存活；~9–10 Hz 轮询 9,391.4 frames/s；紧轮询 4.000 s 48 kHz WAV 在 4.008295 s 播完（47,900.7 frames/s，99.79%）；全程 0 条 `DMA Callback CALL`、sprd_dma IRQ 0。
- E-057/E-059/E-060：1 Hz/稀疏 status 读的 tinyplay 只有 2,322–2,932 frames/s；E-065 静态确认 period 回调未发生。
- 设备分区未变：recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`；E-056 TWRP，uname `4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC aarch64`。

## 唯一因果变量 / 其余组件是否哈希相同
- 本轮为静态对照、无设备因果实验。对照的是两条客户端路径：原厂 HAL `out_write` 的 `pcm_open` flags/写入 API vs 测试工具 tinyplay 默认路径。
- 无新镜像、无重新刷写；/vendor 通过只读 bind/mount 读取（`mount -o ro /dev/block/by-name/vendor /tmp/vendor`）。

## 原厂/实验镜像 SHA-256 与大小
- 原厂 HAL：`audio.primary.sp9863a.so` 312,364 B，sha256 `132bcecdc9591d681f6551aa78b12e600847750ca3ac019d7677ccab08c07c39`（32-bit ARM；私有副本 `qin2pro-local/work/e067/`，未入库）。
- 64-bit `audio.primary.default.so` 68,864 B sha256 `894200dfd60e4433d89686105261778fe60426323bc1cfb0348ca8f01d17727d` 为 AOSP default stub（不采用为 Qin 音频 HAL）。
- libsprdaudiohal.so 68,336 B `f3a9d22a…`；libsprdaudiohal@4.0.so 136,240 B `d1ed874d…`；libaudionpi.so 68,320 B `3b811dad…`。
- HAL 的 `.gnu_debugdata` 解压得到 24,024 B mini ELF（`.symtab` 229 符号）：`out_write` 地址 0x22568（Thumb st_value 0x22569，size 9024）。
- 设备分区 SHA 见上；无构建、无新内核产物。

## 构建环境、命令、退出码
- 无构建。分析工具：Python 3.14 + pyelftools + Capstone（Thumb 模式，PLT 380 项）；`out_write.disasm.txt` 3,256 条指令、`adev_open_output_stream.disasm.txt` 598 条。
- 设备访问仅 `adb -s qin2pro` 只读挂载 /vendor 并拉取文件；未执行 vendor HAL、未修改 mixer、未加载模块、未刷写。

## 操作与真实设备身份/分区（脱敏）
- 设备：qin2pro recovery（TWRP E-056，transport_id=2）；所有操作只读。boot/recovery/vbmeta 哈希见上，未变。

## 预期结果
- 若原厂 HAL 规避缺 period 唤醒：`out_write` 的 `pcm_open` flags 应含 `PCM_MMAP|PCM_NOIRQ`（0xb），写调用应为 `pcm_mmap_write` 并伴随 `pcm_get_htimestamp`/`pcm_set_avail_min`/`usleep` 等轮询；`audio_hw.xml` 应关闭中断播放依赖。
- 若 tinyplay 慢速是工具行为：tinyplay 默认 flags 应为 `PCM_OUT`（0）且非 `-M` 时走 `pcm_writei`→非 MMAP 的 `pcm_rw_transfer` ioctl 阻塞写，不含 `PCM_NOIRQ`。

## 实际观察与完整日志链接
- `out_write` 共 5 处 `pcm_open` 调用：0x22b5e、0x22c36、0x23312、0x2389e、0x23f2a；每处调用前 `r2` 均为 `0xb`（0x22b5c/0x22c32/0x2330c/0x23898/0x23f26: `movs r2,#0xb`）。按 tinyalsa `pcm.h:48-96` 常量，`0xb = PCM_OUT(0)|PCM_MMAP(1)|PCM_NOIRQ(2)|PCM_MONOTONIC(8)`。
- `out_write` 无 `pcm_write`/`pcm_writei` 调用；有 5 处 `pcm_mmap_write`、1 处 `pcm_get_htimestamp`、3 处 `pcm_set_avail_min`、7 处 `usleep`；另含 compress offload 分支（compress_open/compress_write）。
- out_write 的轮询路径（反汇编推断）：`pcm_get_htimestamp` + `pcm_get_buffer_size` 检查可用/积压量；不足时按 `(sb-r4)*1e6/44100`（0xac44）计算睡眠微秒并以 5000 µs 下限调用 `usleep`，循环重读时间戳，缓冲足够后 `pcm_mmap_write`。
- `/vendor/etc/audio_hw.xml`：`<interrupt_playback_support value="false"/>`；debug 配置 `sleepdeltatimegate=2000`、`pcmwritetimegate=200000`、`lastthiswritetimegate=200000`。
- tinyalsa 源码：`src/pcm.c:460-469` 强制 `PCM_NOIRQ` 需要 `PCM_MMAP`，并设置 `SNDRV_PCM_HW_PARAMS_NO_PERIOD_WAKEUP` 与 `noirq_frames_per_msec=rate/1000`；`pcm_mmap_transfer:1536-1613` 在 NOIRQ 下用 `(avail_min-avail)/noirq_frames_per_msec` 计算 poll 超时（最小 1 ms），而非依赖 period 中断。
- tinyplay 源码：`utils/tinyplay.c:58` 默认 `flags=PCM_OUT`（0）；`-M` 只加 `PCM_MMAP`；`-E` 只设 eos；无 `PCM_NOIRQ` 选项。默认主循环 `pcm_writei`（L487-503）→ `pcm_rw_transfer`（src/pcm.c:1676-1694）走非 MMAP 的 `SNDRV_PCM_IOCTL_WRITEI_FRAMES` 阻塞写。E-057/E-059/E-060 使用的正是这条路径（`-p 1024 -n 4 -E`，无 `-M`）。
- 完整证据：`research/evidence/2026-12-23/e067_hal_audio_policy.txt`（5,121 B，sha256 `d5c97ebe3f357c1b86bddcf9eb45a92ac98bc186053c2855f429bd1de2d93808`）；私有 HAL、minidebug ELF 与反汇编位于 `qin2pro-local/work/e067/`（不提交专有二进制）。

## 结论: PASS（静态）
- 静态证据支持 H-075：原厂 32-bit Qin 音频 HAL 的播放路径用 `PCM_MMAP|PCM_NOIRQ|PCM_MONOTONIC` 打开 PCM，并通过时间戳/avail 轮询 + `pcm_mmap_write` 写入，`audio_hw.xml` 关闭 interrupt playback；因此它不依赖 E-066 证实的缺失 period 唤醒。E-057/E-059/E-060 的慢速属于测试工具 tinyplay 默认阻塞 ioctl 路径，而不是原厂 HAL 或 48 kHz 硬件路径。
- 登记 C-133（原厂 HAL MMAP+NOIRQ 路径，静态 CONFIRMED）、C-134（tinyplay 默认非 MMAP 阻塞路径解释 E-057/E-059/E-060，静态 CONFIRMED）；H-075 CONFIRMED（静态）。

## 替代解释 / 局限
- 仅静态分析：未在 Android 用户态实际运行 vendor HAL，也未观察音频策略最终选择 `pcm_config_mm`/`pcm_config_mm_ul`/offload 分支；`audio_hw.xml` 对 HAL 选择的具体影响为源码/字符串层面推断。
- 只完整扫描 `out_write`；其它 HAL 函数（如 in_read、其它 stream）未穷尽。无听感/声学测量。

## 回退结果
- 无修改：未刷写、未重启、未加载模块、未改 mixer；仅只读挂载 /vendor。设备仍在 E-056 TWRP 在线。

## 下一步
- 更新 CLAIMS/HYPOTHESES/README/AUDIT/TEST-MATRIX/SHA256SUMS 并提交推送（本轮完成）。
- P4 音频：内核侧无需为原厂 HAL 增加 period 唤醒（原厂 HAL 已规避）；在 TWRP 下若需播放工具，应使用支持 `PCM_MMAP|PCM_NOIRQ` 或持续刷新 hw_ptr 的客户端，或单独评估 AON DMA 中断方案（改内核前需单独分析与授权）。
- 声测仍仅限本地 10:00–12:00/19:00–23:00；boot 保持原厂；下一轮 round 48 按 goal 继续。