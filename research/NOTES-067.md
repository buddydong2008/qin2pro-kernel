# E-066 — H-073 的直接验证预案：不读 /proc/asound 的对照播放（NOT_RUN，未执行）

实验 ID / 日期 / 当前 commit: E-066（预案） / 2026-12-23 / 项目 HEAD `de59f0b`（E-065 后，含修正）。状态：NOT_RUN（设备 qin2pro 仍 ADB/fastboot 空）。

## 主假设及可证伪条件
- 主假设 H-073：E-057 音频慢速 = sprd_pcm_dma_buf_done 从未被调用（无 DMA period 回调）+ 1Hz /proc/asound/card0/pcm0p/sub0/status 读的 snd_pcm_update_hw_ptr→twake wake_up 副作用。
- 可证伪：不读 /proc 播放时，若听感/播放仍正常超过 5s（非 ~2s -EIO）→ H-073 被推翻；若 ~2–3s 内 tinyplay 退出（-EIO）且 /proc/interrupts sprd_dma 计数不增 → 支持。
- 直接判据：pcm_lib.c:1903-1926 wait_for_avail 的 2s timeout → pcm_lib.c:1974-1979 -EIO；无外部读时不应有人触发 snd_pcm_update_state 的 twake wake_up。

## 对照组及已知状态
- E-057 v2（E-056 自研内核 TWRP，1Hz status 读）2,931.9 frames/s=48k 6.1%；E-059 2,509.0；E-060-B 2,322.6 → 共享 stock 4.4.147 音频栈。E-065 静态：全部 playback 日志 0 条 DMA Callback CALL。
- 设备 17:41 adb devices -l 空、fastboot devices 空（E-061 后失联）。

## 唯一因果变量 / 其余组件是否哈希相同
- 尚未执行。拟定唯一变量：播放期间是否读 /proc/asound/.../status（E-057 v2 是 1Hz 读；E-066 不读，其余 /data/local/tmp/e057_tone.wav + tinyplay_static 参数 -D 0 -d 0 -p 1024 -n 4 -E 同 E-057 v2）。

## 原厂/实验镜像 SHA-256 与大小
- 无新镜像；使用 E-056 recovery bd31e489…（需要恢复后确认哈希）。预案脚本副本 research/evidence/2026-12-23/e066_nopoll_test_plan.txt（976 B，sha256 fd923071a76e494e4ad66afbccf6866f801a001454ec1de039e133c2f14f6095）；本地原稿 qin2pro-local/E-066/prep/e066_nopoll_test.sh，bash -n rc=0。

## 构建环境、命令、退出码
- 无构建。脚本: 启动 tinyplay_static 后只 sleep 5（不读 /proc/asound 状态），之前/之后各采 /proc/uptime 与 grep sprd_dma /proc/interrupts，并留 tinyplay.log + dmesg tail 120。命令: sh /data/local/tmp/e066_nopoll_test.sh。未执行。

## 操作与真实设备身份/分区（脱敏）
- 无设备操作；17:41 复测 ADB/fastboot 空。声测仅在本地 10:00–12:00/19:00–23:00 窗口，当前 17:55 窗口外；只准备，不运行。

## 预期结果
- H-073 成立时：ALIVE_AFTER_5S no，WAIT_RC 非0，tinyplay.log 有 I/O error，dmesg 有 write error (DMA or IRQ trouble?)；before/after sprd_dma 计数不变（0）。若不成立：5s 仍 ALIVE（正常 48k）→ H-073 被推翻。

## 实际观察与完整日志链接
- 无新观察（未执行）。见 research/evidence/2026-12-23/e066_nopoll_test_plan.txt。

## 结论: NOT_RUN
- 预案已备好，等设备恢复且窗口内执行。

## 替代解释 / 局限
- 超时读不到 print 可能受 pcm_dbg 动态开关影响；以 tinyplay 退出码/日志终行为准。不能排除 snd_pcm_lib_write1:2045-2047 入口 update 的自循环（不靠 wake，若 loop 一直写本可自己转）。先核。

## 回退结果
- 无操作；无回退。

## 下一步
- 设备恢复（用户长按 ~10s）→ 确认 E-056 哈希 → 在窗口内 adb push 脚本并 sh → 判读；随后补 /proc/interrupts 与对照 hw_ptr 曲线（E-067）。窗口外只读。
