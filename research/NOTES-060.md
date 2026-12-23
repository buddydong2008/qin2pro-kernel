# E-059 — 原厂 #2 内核同条件音频对照：复现同量级慢速，排除 E-056 自研内核回归

实验 ID / 日期 / 当前 commit: E-059 / 2026-12-23 / 项目 HEAD `61d90b5`（E-056 后）；内核对照 = 设备原厂 boot 内 #2 内核 `d8fd3603…` + E-042 signed recovery 的 ramdisk/dtbo；不是新编译产物。

## 主假设及可证伪条件
- 假设 H-070：若 E-057 的 hw_ptr ~1/12（正确 v2 为 ~1/16）慢速是 E-056 自研内核改动引起，则换回设备原厂 #2 内核（同 E-042 TWRP ramdisk）同条件应恢复正常约 48000 frames/s 或明显更快；若原厂也同量级慢，则排除 E-056 内核回归。
- 可证伪条件：E-059 同一 v2 脚本下 hw_ptr 接近 48000 frames/s（或比 E-056 明显不同量级）即假设成立；若 2,000–4,000 frames/s 同量级则复现慢速。

## 对照组及已知状态
- 对照 E-057（NOTES-059）：E-056 自研内核同 E-042 TWRP ramdisk，v2 合法基线 2,931.9 frames/s（48k 6.1%），state 全 RUNNING，tinyplay 6 s 未完。
- 原厂 #2 内核来源：`qin2pro-local/small/boot` 的 kernel（`boot` 分区 sha `e0a0a46c…` 未改）解出 `qin2pro-local/E-059/stock/stock-boot-Image` 17,357,464 B sha256 `d8fd3603e968d222fa4d557b5f95a6a36a5c9ed8db5aa07e44b32ac96a53ab39`；`/proc/version`: Linux version 4.4.147 (dqbldsvr2@jenkins-4) (gcc version 4.9.x 20150123 (prerelease) (GCC) ) #2 SMP PREEMPT Sat Nov 7 11:19:39 CST 2020。
- 打包：template E-042 signed `be7c24f3…`（kernel sha d33c86fa…, ramdisk aa93ef94…, dtbo 67523e7b…）；只换 kernel；unsigned 41,943,040 B sha `7d856d07…`；签名 salt `1c2a28a3…` → signed recovery 41,943,040 B sha256 `00fe6cbfa7faf68f9dcd4d3634d3afc2e6a551cd1942de2c7e8ddd31dffe025f`（AVB verify RC=0，E-059/logs/sign.log、verify.log）。
- E-059 的真实 /proc/config.gz：4,156 行，sha256 d5cd8a5c…；与设备原厂配置一致；与 E-056 resolved.config 的 27 key 差异全是触摸/电池/NFC/LED 等，无音频项（C-124 证据）。

## 镜像 SHA-256 与大小
- stock-boot-Image: 17,357,464 B, sha256 `d8fd3603e968d222fa4d557b5f95a6a36a5c9ed8db5aa07e44b32ac96a53ab39`。
- E-059 signed recovery: 41,943,040 B, sha256 `00fe6cbfa7faf68f9dcd4d3634d3afc2e6a551cd1942de2c7e8ddd31dffe025f`；pack.log、sign.log、verify.log in `qin2pro-local/E-059/logs/`。

## 构建环境、命令、退出码
- 未编译新内核：只把原厂 #2 Image 用 `qin2pro-kernel/scripts/pack_bootimg_qin_full.py --template ...E-042 signed --kernel ...stock-boot-Image --out ...E-059 unsigned` 重打包（new_end 31,277,056），avbtool add_hash_footer SHA256_RSA4096 sign.pem 重签。
- E-059 于 10:45 从 E-056 TWRP：`adb -s qin2pro reboot bootloader` → fastboot flash recovery E-059 signed（Sending/Writing OK, FLASH_RC=0，`E-059/logs/flash_v2.log` sha256 `d11f0ac0…`）→ fastboot reboot → Android GSI serial Qin2ProSM2001021418 sys.boot_completed=1 → adb reboot recovery → qin2pro recovery，uname #2 Nov 7 2020。

## 预期结果
- 同 E-057 v2：rate 48000、period_size 1040、buffer_size 4160、state RUNNING；若原厂正常，hw_ptr 应接近 48000 frames/s，tinyplay 约 4 s 结束。

## 实际观察与完整日志链接
- 同 v2 脚本（`/data/local/tmp/e059_audio_test.sh`）：t1..t6 uptime 33.09/34.19/35.29/36.47/37.57/38.67；hw_ptr 2480/5280/8000/10960/13760/16480；appl_ptr 4480/6640/9440/12160/15120/17920；state 六点全 RUNNING；delay 2000/1360/1440/1200/1360/1440。
- 总变化 (16480−2480)/5.58 s = **2,509.0 frames/s = 48,000 的 5.2%（约 1/19）**；分段 2545/2473/2508/2545/2473。tinyplay.log 0 B；6 s 时仍 RUNNING 未结束。
- dmesg t3: `[32.073507] [ASoC: VBC ] vbc_hw_params VBC(DAC01)`、`[32.073517] vbc[0].rate=48000`、`[32.130116] [ASoC:BOARD] aw87339 id=0 spk_on=1`、`[32.146504] aw87339_r spk on`（另 aw87339_l spk on）。hw_params 六点均 rate 48000/2ch/S16_LE/period 1040/buffer 4160。mixer_after 与 E-057 全同（sha `dfa359ae…`）。
- 完整日志：`qin2pro-local/E-059/logs/e059_run_v2/{result.txt,mixer_before.txt,mixer_after.txt,dmesg_t3.txt,codec_t3.txt,vbc_t3.txt,spi5_t3.txt,tinyplay.log}`；result.txt sha256 `a49eb34c37ab56d708d6959ac0ce19a3cb940b71064b58255807c96ded12d085`；dmesg_t3 sha256 `e5ddcf79d0b0ec9c6f409bd72c1b897f793d9d05731dd4decd84d2c49606e52a`；tar sha256 `c8c969ff249c138e8b2764efeac06bb54fa2daac78a777e73863492c161d3d64`。

## 结论: PASS（对照成立，H-070 CONFIRMED；E-057 慢速非 E-056 内核回归）
- E-059 原厂 #2 内核同条件 2,509.0 frames/s（5.2%），与 E-056 2,931.9 frames/s（6.1%）同量级、均严重慢速；差 ~17% 属噪声/调度级别，不能称完全相同但同根本类。→ E-057 的慢速不能在 E-056 自研内核改动中找原因；指向 TWRP 环境/共享 stock 音频代码（可能 E-042 ramdisk/缺时钟/PCM 栈），根因未定。

## 替代解释 / 局限
- 两次都同用 E-042 TWRP ramdisk，未换原厂 recovery ramdisk 或在 Android 正常系统测试 → 不能排除 ramdisk/环境；不能证明故障是原厂内核自带（原厂 #2 在正常 Android 启动可能正常）。
- hw_ptr 是 pointer 计数（DMA source addr），非频域测速；只一组参数；测量窗短（5.6–5.7 s）；E-056 vs E-059 17% 差非严格同值。
- E-059 的 /proc/config.gz 与设备原厂一致（4156 行），E-056/设备 27 diff 无音频；配置不是混淆。

## 回退结果
- 10:56 已从 E-059 刷回 E-056 signed（bd31e489…），设备 uname #1 06:00 UTC、recovery bd31e489…、boot e0a0a46c…、vbmeta b8e0bf43…，`E-059/logs/restore_e056_v2.log` sha256 0513697b…；mixer 回默认（Speaker Function Off）。10:02 首次 E-059、10:26 回 E-056、10:45 再 E-059、10:56 回 E-056 的旧日志见 E-059/logs/flash.log、restore_e056.log。

## 下一步
- 在 TWRP 环境内继续分离变量：时钟 (clk_audif/clk_audio_gate) 在播放时 debugfs 不可读→mount debugfs 后读；DMA residue/指针链；换 period；只在音频窗 10:00–12:00/19:00–23:00 操作；boot 保持原厂。