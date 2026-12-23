# E-057 — E-056 自研内核 TWRP 音频通路与 hw_ptr 严重慢速（首次有效基线）

实验 ID / 日期 / 当前 commit: E-057 / 2026-12-23 / 项目 HEAD `61d90b5`（E-056 后）；内核 clean 基线 `Hadenix/android_kernel_zte_sc9863a` 4.4.147 @ `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`；实验镜像=E-056 signed recovery `bd31e489…`（Image `249b9929…`）

## 主假设及可证伪条件
- 假设：E-056 自研内核在 E-042 TWRP ramdisk 下，按正确 `tinymix_static -D 0 set ...` 设置播放通路后，1 kHz 48 kHz stereo S16_LE WAV 应经 VBC(DAC01)→SC2721 codec→AW87339 Speaker 正常播放：hw_params rate=48000、period_size=1040、buffer_size=4160，state=RUNNING，hw_ptr 按约 48000 frames/s 前进，4 s 文件应在约 4 s 播完。
- 可证伪条件：hw_ptr 增速 < 48000 frames/s；tinyplay 6 s 后仍 RUNNING 未结束；dmesg 无 vbc_hw_params/vbc[0].rate=48000/aw87339 spk on。

## 对照组及已知状态
- 本项目 E-056/E-042 TWRP 运行态（recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未改）；同条件原厂 #2 内核对照见 NOTES-060 / E-059。
- 注意：此前 06:xx 手工初测与 10:32 的 `E-057/logs/e057_run/` 用的是旧式 `tinymix_static 'NAME' 1` 语法（新版 tinymix 只认 `set NAME VALUE...`），没有设为任何 mixer 值；`e057_run` 的 hw_ptr 320/卡死结果无效，不作为证据。有效基线只有 `e057_run_v2/`。

## 镜像 SHA-256 与大小
- 实验镜像沿用 E-056：Image 17,306,720 B sha256 `249b9929ade296a19c2d4185d8aca1932c2302ebe5dadcfa379a8a9b8e6c9785`；signed recovery 41,943,040 B sha256 `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`。
- 设备回读：recovery `bd31e489…`、boot `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`、vbmeta `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`。

## 构建环境、命令、退出码
- 沿用 E-056 构建（GCC 4.9，clean worktree src-e056 @02656cbf + 补丁 0002-0004/0005-0010/0017/0018），无新构建。
- 运行脚本：`qin2pro-local/work/e059_audio_test_v2.sh` → 设备 `/data/local/tmp/e059_audio_test.sh`（2,435 B）。设置：SPKL Playback Volume 1、HPL/HPR Playback Volume 1、DAC Playback Volume 1、HPL EAR Sel HPL、HPL Mixer DACLHPL Switch 1、HPR Mixer DACRHPR Switch 1、SPKL Mixer DACLSPKL Switch 1、Virt HP Jack Switch 1、Speaker Function 1、Speaker Mute 0。`tinyplay_static /data/local/tmp/e057_tone.wav -D 0 -d 0 -p 1024 -n 4 -E` 后台，t=1..6 s 逐秒抓 status/hw_params；t=3 抓 codec/vbc/spi5/dmesg。

## 预期结果
- `hw_params`: rate 48000 (48000/1), format S16_LE, channels 2, period_size 1040, buffer_size 4160；state RUNNING；hw_ptr 约 48000 frames/s；4 s WAV 正常播完（tinyplay exit 0）。

## 实际观察与完整日志链接
- 运行：t1..t6 uptime 544.12/545.25/546.37/547.60/548.73/549.85 s；hw_ptr 4320/8240/12160/13120/17200/21120；appl_ptr 4480/8560/12400/16320/17680/21360；state 六点全 RUNNING；delay 160/320/240/3200/80/240；avail 4000/3840/3920/960/4080/3920。
- 总变化 (21120−4320)/5.73 s = **2,931.9 frames/s = 48,000 的 6.1%（约 1/16）**；分段 3469/3500/780/3611/3500 frames/s。6 秒时 tinyplay 仍 RUNNING 未结束（脚本随后终止），`tinyplay.log` 0 B（无报错输出）。
- hw_params 六点均为 rate 48000 (48000/1)、S16_LE、channels 2、period_size 1040、buffer_size 4160。dmesg t3 含：`[543.094502] [ASoC: VBC ] vbc_hw_params VBC(DAC01)`、`[543.094514] vbc[0].rate=48000`、`[543.143050] [ASoC:BOARD] aw87339 id=0 spk_on=1`、`[543.148970] aw87339_l spk on`。mixer_after 与设置值一致（SPKL Playback Volume 1、Speaker Function On、HPL EAR Sel HPL、Virt HP Jack On）。
- `clk_summary` 读不到：`/sys/kernel/debug/clk/clk_summary: No such file or directory`（debugfs 未挂），无时钟数据。
- 完整日志：`qin2pro-local/E-057/logs/e057_run_v2/{result.txt,mixer_before.txt,mixer_after.txt,dmesg_t3.txt,codec_t3.txt,vbc_t3.txt,spi5_t3.txt,tinyplay.log}`；`e057_run_v2.tar`。result.txt sha256 `b0ccbd45027497f478dc2709003c4b0ce99dd542ebb46d2c274d1de01c292feb`；dmesg_t3 sha256 `53e9434b6d00ec47410d66b7a08a8e6f828e7f1ba28896da294cea66bd449a96`；mixer_after sha256 `dfa359ae53c44f3f86d6f28e986ba9222afa2719b4146102efe20ef786580a54`；tar sha256 `74f179baafee3a02cbc315e41fcee3d92d16ae20ddc6c9ea0a450f67cc3ed6e5`。

## 结论: FAIL（音频通路可配置，但 hw_ptr 严重慢速）
- E-056 自研内核在 TWRP 下能走通 tinymix→VBC/DAC01→SC2721 codec→AW87339 的播放设置（dmesg/寄存器路径成立），但 hw_ptr 只按 2,932 frames/s 前进（48k 的 6.1%），4 s 的 WAV 6 s 未播完。

## 替代解释 / 局限
- hw_ptr 来自 `sprd_pcm_pointer_1stage` 的 DMA source address 计算（软件可见的 pointer），不是听感/频域测速；未采频谱或录音确认实际音频频率。
- 仅一次配置一组音量；clk_summary 不可用；未测 44.1k/32k、其他 period；未关其他 runtime 干扰。
- 本实验不能单独归因：可能是 E-056 自研内核差异，也可能是 TWRP 环境/共享音频栈 → 已由 E-059 原厂 #2 对照（NOTES-060）排除前者。

## 回退结果
- 10:45 由 E-056 刷 E-059 做对照；10:56 已刷回 E-056（恢复后 uname #1 06:00 UTC；recovery bd31e489…、boot e0a0a46c…、vbmeta b8e0bf43… 全同；重启后 mixer 回默认 Speaker Function Off）。`E-059/logs/restore_e056_v2.log` sha256 `0513697b2487b0c5f87e5252effa9bea61af1ba5a8a7701f9526c97179173cdb`。

## 下一步
- 对照 E-059 同条件数据（NOTES-060）：原厂 #2 内核 2,509 frames/s → 非 E-056 内核回归；根因仍指向 TWRP 环境/共享音频栈，继续查时钟/DMA/测试方法。