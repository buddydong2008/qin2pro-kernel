# NOTES-054 — E-052：TWRP recovery 持久化启动 PM_SYS CM4 与 sensorhub（ramdisk init 服务）

## 实验 ID / 日期 / 当前 commit
- 实验 ID：E-052（2026-12-22 UTC，2026-12-23 CST）。
- 项目仓库起点 HEAD：`0f05b6641e8b9e008d77d2481bcd934c3a4eade3`（main）。
- 设备：Qin 2 Pro，TWRP 3.5.0_9-20210125，ADB 序列号 `qin2pro`（脱敏），recovery=/dev/block/mmcblk0p3。

## 主假设及可证伪条件
H-064：把 E-051 已验证的运行时启动步骤固化到 recovery ramdisk 的 init 服务（`/sbin/qin2pro_sensorhub.sh`，由 `/init.recovery.usb.rc` 的 `on boot` 启动）后，每次冷启动进 TWRP 都应自动完成：设置 acc/light/prox 固件参数（无尾换行）→ 写 241,664 B `pm_sys` 到 `/proc/pmic/pm_sys` → `echo 1 > /proc/pmic/start` → 触发 `op_download`，从而 `mcu_mode=2`、`version=543`、accel/light/prox 固件 init 成功，无需手工命令。反证：冷启动后 `mcu_mode` 仍为 0、version 读取失败、`init sensor success` 缺失或服务未启动。

## 对照组及已知状态
- 对照：E-051 在 E-050 recovery（`4c4aa081…`，kernel E-050 Image sha `5bd15b0d…`）上手工执行相同步骤成功；冷启动时 CM4 未启动（`mcu_mode=0`，SIPC 6-4 未 READY）。
- vbmeta 为方案 B 自定义 vbmeta（sha `b8e0bf43…`），boot 未写（sha `e0a0a46c…`），recovery 使用同一 sign.pem 重签。

## 唯一因果变量 / 其余组件是否哈希相同
- 唯一变量：recovery ramdisk 增加 `/sbin/qin2pro_sensorhub.sh`（1,242 B sha `e8108f09…`，mode 0755）并在 `/init.recovery.usb.rc` 增加 `on boot` 的 `start qin2pro_sensorhub` 与 service 定义（2,951 B sha `de370760…`）。
- 其余保持：kernel 为 E-050 Image 17,305,184 B sha `5bd15b0d…`；recovery_dtbo sha `67523e7b…`；vbmeta `b8e0bf43…`、boot `e0a0a46c…` 未写。

## 原厂/实验镜像 SHA-256 与大小
- E-042 signed 模板：41,943,040 B sha256 `be7c24f361370637434b79f44a4356486e5d71d6a1e0d3dc448ffc809e5e842e`。
- E-052 ramdisk-new.gz：13,909,132 B sha256 `ffc2fe1f0a6810dbb033042776036a8006c05672f96ae82363cabd770b62fae4`。
- E-052 unsigned：41,943,040 B sha256 `cd621aa402946fff3fbc555fa7b1a89c11085c21a583d3054b02126c0abb93a3`。
- E-052 payload：31,223,808 B sha256 `fb6ae4d2055168e8c622504171fad511da1da15469bdb45dcb51342a16f2eda2`。
- E-052 signed：41,943,040 B sha256 `905fbc874babed43ef94858d535e4b2d29b824135e0397eead25208d92a83c57`。

## 构建环境、命令、退出码
- Windows Python 3.14；仓库脚本 `scripts/repack_recovery_ramdisk_qin.py`（sha `dadf6eae…`）从 E-042 signed 提取 ramdisk 并替换/新增文件：`--replace init.recovery.usb.rc=... --add sbin/qin2pro_sensorhub.sh=...:0755`，输出 gz sha 与首次构建逐字节相同（`ffc2fe1f…`），RC=0。
- `python qin2pro-kernel/scripts/pack_bootimg_qin_full.py --template E-042/recovery/recovery-qin2pro-e042-signed.img --kernel E-050/artifacts/Image --ramdisk E-052/ramdisk_new/ramdisk-new.gz --out E-052/recovery/recovery-qin2pro-e052-unsigned.img` → RC=0；new_ramdisk_off 17,307,648、new_dtbo_off 31,217,664、new_end 31,223,808；kernel/ramdisk/dtbo 哈希保留。
- payload：`head -c 31223808` 截取 unsigned；avbtool 1.3.0 `add_hash_footer --image ... --partition_size 41943040 --partition_name recovery --algorithm SHA256_RSA4096 --key keys/sign.pem --rollback_index 0 --flags 0 --salt 792b4a012f9b1a7f2b94791ee5cfbacf36eb26c65cd69bb9eb8df7a04ca05164 --internal_release_string 'avbtool 1.1.0'` → RC=0；`verify_image --image recovery.img --key keys/sign.pem` → RC=0（需将文件复制为 `recovery.img`）。
- 完整日志：`qin2pro-local/E-052/logs/{pack.log,sign.log,verify.log,flash.log}`。

## 操作与真实设备身份/分区（脱敏）
1. 刷前只读：recovery=`4c4aa081…`（E-050）、boot=`e0a0a46c…`、vbmeta=`b8e0bf43…`；`mcu_mode=2`、`version=543`（E-051 运行时遗留），TWRP ADB 在线。
2. `adb push qin2pro_sensorhub.sh /data/local/tmp/` 后 `/sbin/sh -n` 语法检查 RC=0。
3. `adb reboot bootloader` → fastboot `Qin2ProSM… fastboot`；`fastboot flash recovery recovery-qin2pro-e052-signed.img`：Sending OKAY 1.799s / Writing OKAY 1.642s / FLASH_RC=0；`fastboot reboot` → Android GSI ADB 在线；首次 `adb reboot recovery` 因重启窗口 transient 失败，重试后 TWRP recovery ADB 在线。
4. 设备回读：recovery=`905fbc87…`、boot=`e0a0a46c…`、vbmeta=`b8e0bf43…`；uname `Linux localhost 4.4.147 #1 SMP PREEMPT 2026-12-23 04:00:00 UTC aarch64`；/proc/version `builder@qin2pro-build gcc 4.9.x`。

## 预期结果
每次冷启动 TWRP 后无需手工命令：init 启动 `qin2pro_sensorhub` 服务，dmesg 出现 PM_SYS 写入/启动、SIPC 6-4/6-5/6-6 open、`CM4 Version:8(M:15,D:2,V:31,SV:543)`、三条 `init sensor success`，服务 exit 0；`mcu_mode=2`、`version=543`、hwsensor_id acc/prox/light=1；IIO 加速度计可采样。

## 实际观察与完整日志链接
- Boot1 dmesg：`[1.781660] init: starting service 'qin2pro_sensorhub'...`（行 809）；`cproc_proc_write` offsets 0..237568（行 908-967）；`[2.900580] cproc_proc_write: start!`（行 970）；`sbuf_thread: channel 6-5/6-6/6-4 state = 0, recv cmd msg, flag = 1!`（行 983-987）；`[7.093561] [SensorHub]opcode_download 853:CM4 Version:8(M:15,D:2,V:31,SV:543)`（行 1269）；三处 `request_send_firmware 538:init sensor success`（行 1285/1306/1315）；`[8.383590] init: Service 'qin2pro_sensorhub' (pid 267) exited with status 0`（行 1358）。
- Boot1 状态（`state_e052.txt`）：`mcu_mode=2`、`version=543`；hwsensor_id `acc:1(0x0020)`、`prox:1(0x0058)`、`light:1(0x0058)`，mag/gyr/prs=2；参数 acc=`accelerometer_mir3da,accelerometer_mc3416`、light=`light_stk3339`、prox=`proximity_stk3339`；`init_svc=stopped`、trigger 空、buffer_enable=0。
- Boot1 IIO 采样（`iio_test.txt`、`iio_accel_e052.bin` 160 B sha `b80687fd…`）：启用 handle 1 + trigger `SPRDSensor-dev1` + buffer 后 `dd bs=40 count=4` 得 4 条记录，z≈9.82–10.13 m/s²、时间戳每 10 ms +10000；测试后停用 handle 1。
- Boot2（TWRP 内 `adb reboot recovery`，7 秒后 ADB 在线）：`mcu_mode=2`、`version=543`、hwsensor_id 同前、`init_svc=stopped`、`/proc/pmic/status=started`；dmesg 行 2248 `starting service 'qin2pro_sensorhub'`、行 2707 CM4 Version、行 2723/2744/2753 三条 `init sensor success`、行 2796 服务 exit 0。
- 回归标记：`fts_ts` input0、AW87339 两路 chipid=0x39、`this is tianmao battery`、board hook 三次 off、`/sys/class/leds` 六节点均保持。
- 日志：`qin2pro-local/E-052/logs/{state_e052.txt,dmesg_e052.txt,iio_test.txt,iio_accel_e052.bin,iio_parsed.txt,state_boot2_e052.txt,dmesg_boot2_e052.txt}`；证据副本 `research/evidence/2026-12-23/e052_sensorhub_autostart.txt`。

## 结论: PASS
- H-064 CONFIRMED（运行时，TWRP recovery 范围）：仅通过 recovery ramdisk 的 init 服务即可在每次冷启动 TWRP 时持久启动 PM_SYS CM4 并加载 accel(mc3416)/light(stk3339)/prox(stk3339) 固件；二次冷启动重复成功，服务 exit 0；kernel 保持 E-050 不变，boot/vbmeta 未动。

## 替代解释 / 局限
- 仅验证 TWRP recovery；正常 Android boot 由 vendor.modem_control 加载 PM_SYS，不在本实验范围。
- 脚本只负责 CM4 启动与传感器固件 init；未自动启用 IIO trigger/buffer，未验证 light/prox 数据路径（E-051 已记 NOT_TESTED），未验证 Android sensor HAL。
- 服务是 oneshot，只等待 /data 最多 90 秒；若 /data 挂载失败则退出，不会报错到用户界面（可在 dmesg 查 init service 日志）。

## 回退结果
- 未触发回退。回退可用 E-042 signed recovery（`be7c24f3…`）或 E-050 recovery（`4c4aa081…`）同私钥直接 fastboot flash recovery，无需重刷 vbmeta。

## 下一步
- 继续 P4：验证 light/prox 数据路径（enable handle 5/8 + 合适 batch/trigger，读取 IIO 或 raw_data），或转向 Android boot/HAL 验证（需用户授权 boot 写入）；保持 boot 原厂。