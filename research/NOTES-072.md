# E-071 — 相机与 modem/SIPC 内核接口只读盘点（接口 PASS；数据通路 NOT_TESTED）

实验 ID / 日期 / 当前 commit: E-071（只读设备盘点） / 2026-12-24 / 项目 HEAD `8bb0741127b954c6d7dbea9c61cee777f28c5663`（E-070 已提交）

## 主假设及可证伪条件
- 假设 H-078：E-056 自研 4.4.147 recovery 内核具备相机与 modem/SIPC 的内核设备接口（驱动绑定 + 字符设备/网络接口注册）。
- 可证伪条件：相机 misc 设备节点缺失、dcam/jpeg/cpp/vsp 任一无驱动绑定，或 SIPC 平台设备未绑定/无 spipe_lte 与 seth_lte 接口。

## 对照组及已知状态
- 原厂 stock #2 内核可启动 Android 11 GSI 且 ADB 在线（E-059/E-060），但本轮未在 stock 上重复同一盘点。
- E-056 TWRP recovery（投屏/ADB、触摸、电池、音频、传感器、按键枚举已测，见 NOTES-068..071）；E-056 config 与 stock 的 27 个差异 key 不含 camera/modem/SIPC 项（E-070 已记录）。

## 唯一因果变量 / 其余组件是否哈希相同
- 本轮为只读盘点，无因果变量、无构建、无刷写、无模块加载。
- 分区哈希复核与 E-070 相同：recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`。

## 原厂/实验镜像 SHA-256 与大小
- E-056 signed recovery: 41,943,040 B，sha256 `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`。
- boot: sha256 `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`；vbmeta: sha256 `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`。
- stock #2 Image: 17,357,464 B，sha256 `d8fd3603e968d222fa4d557b5f95a6a36a5c9ed8db5aa07e44b32ac96a53ab39`（未在本轮重新刷写）。

## 构建环境、命令、退出码
- 无构建。主机本地 2026-12-24 00:52–01:06 UTC+0800；adb `-s qin2pro` 只读 shell 命令。
- 采集脚本：`qin2pro-local/work/e071_device_inventory.sh`（副本 `research/evidence/2026-12-24/e071_device_inventory.sh.txt`）；附加只读查询见证据文件。
- 所有采集命令 rc=0；设备保持 recovery ADB 在线，01:06 uptime 23864.31 s。

## 操作与真实设备身份/分区（脱敏）
- 设备：qin2pro recovery（transport_id=2），uname `Linux localhost 4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC aarch64`。
- 仅读 `/sys/class/misc`、`/sys/bus/platform/devices`、`/sys/bus/i2c/devices`、`/sys/class/net`、`/dev`、`/proc/devices`、`/proc/interrupts`、`/proc/config.gz`、`dmesg`、DT/驱动源码；未写任何分区/文件、未重启、未刷写。
- 另从 `/tmp/vendor/lib/hw/camera.sp9863a.so` 只读拉取到本地私有目录（860,364 B，sha256 `d7252c8f…`），未入库。

## 预期结果
- 若 H-078 成立：应看到 dcam/cpp/jpg/vsp 的 misc 设备节点与平台驱动绑定、sensor i2c 节点绑定，以及 sipc 平台驱动绑定和 spipe_lte / spipe_wcn / seth_lte 接口。
- 若存在明显缺口：应出现驱动绑定缺失、字符设备节点未创建或仅有 DT 节点而无 driver。

## 实际观察与完整日志链接
- 相机：无 `/sys/class/video4linux`、`/dev/video*`、`/dev/media*`；CONFIG_MEDIA_SUPPORT is not set，CONFIG_SPRD_CAMERA=y。`/dev/sprd_image`(10:53)、`/dev/sprd_cpp`(10:54)、`/dev/sprd_sensor`(10:55)、`/dev/sprd_jpg`(10:56)、`/dev/sprd_vsp`(10:58)、`/dev/ion`(10:61) 均在 `/sys/class/misc` 中。
- 相机平台绑定：`60a00000.dcam -> sprd_image`、`62300000.jpeg-codec -> sprd_jpg`、`62400000.cpp -> sprd_cpp`、`62200000.video-codec -> sprd_vsp`；6 个相关 iommu 节点 -> `sprd_iommu_drv`。`60b00000.isp` 与 `60c/d/e.csi` 无独立平台 driver；源码显示 ISP 由 `cam_core.c:411` 内部初始化、CSI 由 `sprd_sensor_core.c:714` 调用，不能仅据此判缺陷。
- 相机 i2c：`0-0020 sensor-main -> sensor_main`、`1-0020 sensor-sub -> sensor_sub`、`1-002a sensor-sub2 -> sensor_sub2`、`1-006c sensor-main2 -> sensor_main2`（对应 `sprd_sensor_drv.c:283-298`）。
- 相机源码入口：`dcam_if_r5p0_isp_r6p12/src/cam_core.c:48,909`、`sensor/sprd_sensor_core.c:715`、`cpp/lite_r4p0/cpp_core.c:1072`、`sprd_jpg/sprd_jpg.c:378`、`sprd_vsp/sprd_vsp.c:962`。
- modem/SIPC：`sipc@0xd000`、`sipc@87800000`、`sipc@88180000`、`sipc@8841b000` -> `sipc`；`1000c000.modem-dbg-log` -> `modem-dbg-log`。`/dev/spipe_lte0..14`、`spipe_wcn0..15`、`spipe_pm0..1`、`stty_lte0..31`、`sttygnss0`、`sctl_pm`、`slog_lte`、`sdiag_lte`、`gnss_common_ctl`、`gnss_dbg` 存在；`seth_lte0..7` 存在于 `/sys/class/net`，检查 seth_lte0/1 均 `operstate=down`、`flags=0x0`、`type=530`。
- dmesg 当前环形缓冲中 grep 不到 sipc/modem probe 行（仅表示已被覆盖，不作否定证据）；`/proc/interrupts` 中无 sipc 相关行。
- 完整证据：`research/evidence/2026-12-24/e071_camera_modem_inventory.txt`（汇总）、`e071_device_cam_modem_survey.txt`（27,512 B）、`e071_device_cam_modem_focus.txt`（2,712 B）、`e071_device_cam_modem_extra.txt`（385 B）。

## 结论
PASS（相机与 modem/SIPC 内核接口只读盘点；H-078 CONFIRMED 接口层）；数据通路 NOT_TESTED。

## 替代解释 / 局限
- 驱动绑定只证明 DT 匹配与内核注册，不证明硬件供电/时钟/sensor 上电序列/ISP 配置或实际取帧；未打开相机/ISP 寄存器、未执行 ioctl。
- TWRP 无完整 Android camera HAL/RIL；未验证 modem 固件加载、SIM、驻网、通话/数据/GNSS；未在 stock Android 上做逐项对照。
- `camera.sp9863a.so` 仅记录存在与哈希，尚未分析具体 sensor 型号/参数；私有 vendor 文件未入库。

## 回退结果
无写入，无需回退；设备仍为 E-056 TWRP recovery，ADB 在线，三分区哈希未变。

## 下一步
1. 进入正常 Android 11 GSI 后验证 camera HAL / RIL 数据通路（保持 boot 原厂，需用户窗口/设备条件）。
2. 对相机只读分析 vendor camera HAL 配置与属性（`persist.vendor.cam.auto.detect.sensor` 等），确定 sensor 型号后再设计最小取帧/寄存器验证。
3. 对 modem/SIPC 设计只读排查（Android 下 `/proc/interrupts`、sipc 状态、日志），不以 TWRP 接口存在代替功能成功。
4. 继续 WCN ABI 对齐或自建驱动路线；物理按键与音频声测仍按用户窗口/授权执行。