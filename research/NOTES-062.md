# E-061 — 音频寄存器只读调试模块：构建成功，读取全量 dump 超时后设备 ADB 失联（中止）

实验 ID / 日期 / 当前 commit: E-061 / 2026-12-23 / 项目 HEAD `ed4eedc`（E-060 后）；无新镜像、无刷写。

## 主假设及可证伪条件
- 假设 H-072：E-057/E-059/E-060 的 48k PCM 慢速来自运行时音频时钟门控/寄存器状态；用 out-of-tree 只读调试模块经 syscon regmap 读 AON APB 与 PMU APB、经 ioremap 读 VBC 寄存器即可判定。可证伪：若 AON_APB_EB0 的 VBC/AUDIF/AUD_EB 等门控位在播放时为 0，则支持门控假设；若为 1 且无异常，则排除。
- 本轮结果：读取未完成、无任何寄存器数据 → H-072 未验证（INCONCLUSIVE）。

## 对照组及已知状态
- 设备处于 E-056 TWRP（recovery `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`，boot `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`，vbmeta `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`，uname 4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC aarch64，serial `qin2pro`）。
- 已知：E-057 2,931.9 fps、E-059 2,509.0 fps、E-060-B 2,322.6 fps（48k 4.8–6.1%）；E-060 排除 TWRP 环境；无 /dev/mem、/dev/kmem、/proc/kcore（CONFIG_DEVMEM/CONFIG_DEVKMEM is not set）→ 无物理寄存器读取通道，故做 E-061 模块。

## 唯一因果变量 / 其余组件是否哈希相同
- 只加载一个 out-of-tree 内核模块（qin2pro_audiodebug.ko，212,528 B，sha256 `6460f3188bf74be8bb33a6e2fc44a3989b3077dde0f8e44e223ad2c903a2377c`，vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`）；load 前未改镜像/分区，无新构建镜像；recovery/boot/vbmeta 未改。

## 原厂/实验镜像 SHA-256 与大小
- 无新镜像。运行镜像仍为 E-056 recovery `bd31e489…`（41,943,040 B）；boot e0a0a46c…、vbmeta b8e0bf43… 未改。模块文件哈希见上。

## 构建环境、命令、退出码
- VM: cloud-idle/project-build.sh --project qin2pro；输出 /home/drq-b/projects/qin2pro/out-e056/module-audiodebug。`make -C src-e056 O=.../out-e056/build-gcc49 M=$D LOCALVERSION= -j8 modules` → rc 0，CC/MODPOST 1 modules/LD，无警告；build.log 747 B sha256 `6435aef6e554ea7014f1399652f999a17e7d6090965cfe1c78c0155068dc80cd`。CROSS_COMPILE 为 aarch64-linux-android-gcc 4.9，ARCH=arm64。
- 源码：qin2pro-local/E-061/module/qin2pro_audiodebug.c (2,746 B, sha256 `07e3a7685525542af0e49151dd2316e37aae96d36a4ad4b809f26a191c34c964`)、Makefile (30 B, `6a94418f…`)。模块 create /proc/qin2pro_audioreg；seq_show 计划读 AON APB 0x0..0xfc、PMU APB 0x0..0x2fc（regmap_read）与 VBC 0x0..0x1fc（ioremap+readl_relaxed）。读法是全范围顺序 dump。

## 操作与真实设备身份/分区（脱敏）
- 13:17:01 adb -s qin2pro push + insmod /data/local/tmp/qin2pro_audiodebug.ko → INSMOD_RC=0；dmesg `qin2pro_audiodebug: loading out-of-tree module taints kernel`、`aon=ffffffc07d7b7800 pmu=ffffffc07d329000 vbc=ffffff800f500000`；/proc/qin2pro_audioreg 存在。
- 13:17:29 `adb -s qin2pro exec-out cat /proc/qin2pro_audioreg` → timeout 30000ms（rc 124），输出文件 0 B（audioreg_idle_TIMEOUT_EMPTY.bin）。13:18:43 adb shell echo ALIVE → timeout 10s。此后 adb devices -l 无 qin2pro（仅无关 10.144.144.7:5555 PLK110）；get-state error device not found。60s 轮询、adb kill/start-server、adb reconnect offline 均无；fastboot devices 空。Windows PnP 仍见 Android ADB Interface（USBVID_18D1&PID_4EE7）Status OK/PROBLEM_NONE，说明设备端 USB 仍枚举但 ADB 不响应；pnputil /restart-device → Access is denied。
- 设备无刷写、无重启；未修改任何分区。

## 预期结果
- 若 H-072 成立：读取 AON_APB_EB0/VBC_CTRL/PMU APB 门控与 VBC 寄存器，与空闲态对照发现播放时缺失的门控位；若全部正常则排除。

## 实际观察与完整日志链接
- 无任何寄存器值返回。发生后设备失联。完整时间线：qin2pro-local/E-061/logs/incident.txt（1,045 B，sha256 `198831d8c25da4f99294db05fb47bd5823585ff20f80aec10613ce911fe6fe99`）；local: qin2pro-local/E-061/logs/{build.log,incident.txt}、E-061/module/*；repo 证据：research/evidence/2026-12-23/e061_audio_reg_module_incident.txt。

## 结论: INCONCLUSIVE — 设备失联，实验中止
- 调试模块构建与 insmod 成功，但 /proc/qin2pro_audioreg 的宽范围 regmap 读取后超时、设备 ADB 失联。未取得任何寄存器值，无法判定音频门控状态；H-072 未验证。
- 推断：宽范围顺序 regmap 读导致设备侧挂死/总线锁（具体寄存器未知）；立即停止。禁止再全范围读取。

## 替代解释 / 局限
- 失联原因仅为时间相关推断，尚无设备侧证据；可能读到了未定义/敏感偏移导致 PMIC/总线异常。设备端 USB 仍枚举 → 不是电源完全掉；需硬重启恢复。
- 不要引用本实验任何寄存器结论。

## 回退结果
- 无法自动回退：设备 qin2pro 已从 ADB 消失。未刷写，无分区修改。等待用户长按电源键约 10s 强制重启（重启后多半原 Android GSI，serial Qin2ProSM2001021418；再 adb reboot recovery 回 TWRP）；恢复后确认 E-056 recovery hash 与状态。

## 下一步
- 请求用户强制重启设备。恢复后：只做单寄存器、小范围读取（先读 AON APB_EB0 0x0、APB_RST0 0x8、VBC_CTRL 0x20 等 3 个，逐一 dmesg 输出），不读全段；检查 E-061 模块是否留在 /data/local/tmp（重启后）、下次不要自动加载；另设计安全替代或改用已有 proc/debugfs。
- 本轮无构建镜像/无刷写；声测窗口外不发声。