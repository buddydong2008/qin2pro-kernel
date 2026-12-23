# E-060 — 正常 Android GSI 原厂 #2 内核同条件仍音频慢速：排除 TWRP 环境

实验 ID / 日期 / 当前 commit: E-060 / 2026-12-23 / 项目 HEAD `0b3569d`（E-057/E-059 后）；无新构建、无刷写；仅重启切换运行环境。

## 主假设及可证伪条件
- 假设 H-071：E-057/E-059 的 hw_ptr 慢速来自 TWRP 环境（E-042 TWRP ramdisk / recovery 环境）。若正常 Android 11 GSI（原厂 #2 内核，无 TWRP）同条件播放恢复正常 ~48000 frames/s（或显著更快），则成立；若仍 2,000–3,000 frames/s 同量级，则 REFUTED。
- 可证伪条件：E-060-B 正常 Android GSI 下 hw_ptr 仍远低于 48k 即排除 TWRP 环境假设。

## 对照组及已知状态
- E-057（NOTES-059）E-056 自研内核 TWRP：2,931.9 frames/s（6.1%）；E-059（NOTES-060）原厂 #2 内核同 TWRP ramdisk：2,509.0 frames/s（5.2%）。
- E-060-A = 同一 E-056 TWRP（recovery bd31e489…）加挂 debugfs 后同条件（新增 clk_summary 读取噪声）；E-060-B = 正常 Android 11 GSI + 原厂 #2 内核（同一 boot e0a0a46c…，无 TWRP）。

## 唯一因果变量 / 其余组件是否哈希相同
- E-060-B 把运行环境从 TWRP recovery 切回正常 Android GSI（boot 仍 e0a0a46c…，recovery 未变）；E-060-A 只加 debugfs 挂载与只读 clk 统计。无镜像改动，无构建。

## 原厂/实验镜像 SHA-256 与大小
- 设备：recovery bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f（E-056，41,943,040 B）；boot e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a；vbmeta b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2；均未改。
- 原厂 #2 内核：E-059 stock-boot-Image d8fd3603e968d222fa4d557b5f95a6a36a5c9ed8db5aa07e44b32ac96a53ab39（17,357,464 B，uname #2 Nov 7 2020）。

## 构建环境、命令、退出码
- 无构建。E-060-A: adb -s qin2pro shell mount -t debugfs none /sys/kernel/debug rc0；adb -s qin2pro shell sh /data/local/tmp/e060_audio_test.sh rc0。
- E-060-B: adb -s qin2pro reboot 等正常 Android GSI → adb -s Qin2ProSM2001021418 shell su -c id（uid0）、su -c sh /data/local/tmp/e060_android_test.sh rc0。

## 操作与真实设备身份/分区（脱敏）
- 设备 Qin2 Pro qin2pro（TWRP serial 后）; 正常 Android GSI serial Qin2ProSM2001021418 product:treble_arm64_bvN model:Phh_Treble_vanilla device:phhgsi_arm64_ab；uname 4.4.147 #2 SMP PREEMPT Sat Nov 7 11:19:39 CST 2020 armv8l；/proc/version dqbldsvr2@jenkins-4。

## 预期结果
- H-071 若成立：E-060-B 应恢复接近 48000 frames/s；若同量级慢则 REFUTED。

## 实际观察与完整日志链接
- E-060-A（E-056 TWRP，debugfs 已挂）t1..t6 uptime 1165.85/1167.02/1168.18/1169.58/1170.75/1171.92；hw_ptr 3520/5440/7360/8000/2400/4480；appl_ptr 4480/7680/9680/11520/4480/6560；state 全 RUNNING；trigger_time t1–t4 1797995712.486144628、t5–t6 1797995717.760142394（t4→t5 重触发，不能跨段算）。段1 (8000−3520)/(1169.58−1165.85)=1201.1 frames/s（2.5%）；段2 (4480−2400)/(1171.92−1170.75)=1777.8 frames/s（3.7%）。六点 clk_summary 与 idle 全同：clk_26m_pmu、clk_audif、clk_audio_gate 0 0 26000000；vbc_eb、aud_eb、audif_eb 0 0 128000000 → clk framework 计数看不到直写 aon_apb gate 的硬件时钟状态。dmesg_t3: [1164.826451] vbc_hw_params VBC(DAC01); [1164.826463] vbc[0].rate=48000; [1164.880270] aw87339 id=0 spk_on=1; [1164.885952] aw87339_l spk on。tinyplay.log 0 B。
- E-060-B（正常 Android 11 GSI）t1..t6 uptime 61.69/62.88/64.07/65.52/66.70/67.89；hw_ptr 3040/5920/8800/12000/14480/17440；appl_ptr 4480/7200/10080/13040/16160/18640；delay 1440/1280/1280/1040/1680/1200；avail 2720/2880/2880/3120/2480/2960；state 全 RUNNING；同一 trigger_time 1797996086.521816380。 (17440−3040)/(67.89−61.69)=14400/6.20=**2322.6 frames/s = 48k 的 4.8%（约 1/20.7）**；分段 2420/2420/2207/2102/2487。hw_params 六点 48000/S16_LE/2ch/1040/4160；dmesg [60.666397] vbc_hw_params VBC(DAC01); [60.666410] vbc[0].rate=48000; [60.721231] aw87339 id=0 spk_on=1; [60.738666] aw87339_r spk on；mixer_after 已生效；tinyplay.log 0 B。
- 完整日志：qin2pro-local/E-060/logs/e060_run/{result.txt,dmesg_t3.txt,...}、e060_android_run/{result.txt,dmesg_t3.txt,...}；result sha256 `8d17535e…` / `220eb8d3…`；证据 research/evidence/2026-12-23/e060_audio_env_control.txt。

## 结论: PASS（对照成立，H-071 REFUTED）
- 正常 Android 11 GSI 的原厂 #2 内核（无 TWRP）同样 2322.6 frames/s（4.8%），与 E-059 2509.0（5.2%）和 E-057 2931.9（6.1%）同量级 → 排除 TWRP 环境/E-042 ramdisk；慢速在共享的 stock 4.4.147 音频栈（或硬件路径）内，非 E-056 内核改动。具体根因仍未定位。

## 替代解释 / 局限
- Android GSI 是 Android 11 userspace，不是原厂 Android 9；不能当作原厂完整系统的复现；无 TWRP 但并非纯 TWRP-only 变量；hw_ptr 是软件指针非频域测速；样本短；clk framework 计数为 0 不能证明实际 APB gate 状态。

## 回退结果
- 11:29 从 Android GSI `adb -s Qin2ProSM2001021418 reboot recovery` 回 qin2pro recovery；验证 recovery bd31e489…、boot e0a0a46c…、vbmeta b8e0bf43… 未改，uname #1 06:00 UTC。无刷写。

## 下一步
- 继续 stock 4.4.147 音频栈根因定位：尝试读 AON APB/PMU 寄存器（/dev/mem 未试）；查 VBC/codec 时钟门控与 DMA/pointer；窗口外只读，声测只在 10:00–12:00/19:00–23:00；boot 保持原厂。
