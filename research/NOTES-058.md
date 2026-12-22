# E-056 — SPRD vibrator（SC2721 PMIC）内置驱动与 TWRP 运行时验证

实验 ID / 日期 / 当前 commit: E-056 / 2026-12-23 / 项目基线 HEAD `a1885a7`（E-055 后）；内核 clean 基线 `Hadenix/android_kernel_zte_sc9863a` 4.4.147 @ `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`

## 主假设及可证伪条件
- 假设 H-068：在 E-050 基线配置上仅把 `CONFIG_SPRD_VIBRATOR=m` 改为 `=y` 后，`drivers/soc/sprd/sprd_vibrator.c` 会以 `sprd,sc2721-vibrator` 匹配 runtime DTB `vibrator@eb4`，注册 `/sys/class/timed_output/vibrator/enable`；写入毫秒值会通过 regmap 清零 PMIC 0xeb4 的 bit8/bit9（LDO_VIBR_PD / SLP_LDOVIBR_PD_EN）并启动 hrtimer，到期后恢复断电位；马达应产生物理机械振动（由已启动的 CM4 sensorhub 加速度计检测）。
- 可证伪条件：无 timed_output 节点；写 enable 后 0xeb4 bit8/9 不变；get_time 不随时间减少/到期不归零；加速度计相对基线无显著运动方差。

## 对照组及已知状态
- 对照：E-050（`qin2pro_touch_audio_led_defconfig`，`CONFIG_SPRD_VIBRATOR=m`，TWRP 无模块加载，`/sys/class/timed_output` 为空，无 `/sys/module/sprd_vibrator`）。
- 本次唯一配置差异：`CONFIG_SPRD_VIBRATOR=m` → `CONFIG_SPRD_VIBRATOR=y`（resolved.config 相对 E-050 内容仅 1 行；`config_vs_e050.diff` 11 行含路径/@@）。defconfig 新增 `kernel/configs/qin2pro_touch_audio_led_vib_defconfig`（108,651 B，sha256 `2c37de91291fe84e42e39f47e7b35be8a75fc727a7e479bc2803bc06aac9172d`）。
- ramdisk 与 recovery_dtbo 保持 E-042 原值：ramdisk sha256 `aa93ef94…`、recovery_dtbo sha256 `67523e7b…`；boot/vbmeta 未改。

## 镜像 SHA-256 与大小
- E-056 Image：17,306,720 B，sha256 `249b9929ade296a19c2d4185d8aca1932c2302ebe5dadcfa379a8a9b8e6c9785`
- E-056 Image.gz：6,999,089 B，sha256 `a3ab879b3f2961120f7b0e9a7a89a4803754b3a56ec1b492cdeaf013e7961215`
- resolved.config：109,261 B，sha256 `affb55c49f262b6062b531710e3bc3deb03c5d0dc230e2aaf67e4ebe5ef887e9`
- vmlinux sha256 `7ca1f723d115dc9086a980963528db46a473701e1db46968aeb30a5c6cec5f1f`；vmlinux.nm sha256 `ea4a4db6c62a17ceef0277f25b9f7f4c32aa74b2d4350df90b59a6d62cef8d41`
- unsigned recovery：41,943,040 B，sha256 `c59890be97731e2c6c6702415c9226c71ece6b7c3bd560f8fd48e64ac2ca5738`；payload：31,225,856 B，sha256 `ac9e0dbb871e13fbebb736324d6be7f9f59da76ec9e44f9c1ca94b9e84a58480`
- signed recovery：41,943,040 B，sha256 `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`（模板 E-042 signed `be7c24f361370637434b79f44a4356486e5d71d6a1e0d3dc448ffc809e5e842e`）
- 打包偏移：new_ramdisk_off 17,309,696；new_dtbo_off 31,219,712；new_end 31,225,856；header_id `3fe9a42b…`

## 构建环境、命令、退出码
- VM los-b1（`cloud-idle/project-build.sh --project qin2pro`），clean worktree `/home/drq-b/projects/qin2pro/src-e056` @ `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`；补丁同 E-050：AW87339 0002/0003/0004、FTS V2_2 0005..0010、battery 0017/0018。
- 工具链 GCC 4.9（aarch64-linux-android-），`KBUILD_BUILD_TIMESTAMP='2026-12-23 06:00:00 UTC'`，`KBUILD_BUILD_USER=builder`、`KBUILD_BUILD_HOST=qin2pro-build`；`make qin2pro_touch_audio_led_vib_defconfig` → `olddefconfig` → `make LOCALVERSION= -j$(nproc) Image`。
- 退出码说明：外层 run_code 120s 超时断开 SSH，make 在远端继续并正常结束；后续 `e056_finish.sh` 完成产物复制与统计。`build.log` 正常以 `make[1]: Leaving directory ...` 结束，WARNINGS=0 ERRORS=0；未单独捕获 make 退出码（不把超时当编译失败）。
- 符号/字符串：vibrator 相关符号 23 个，`sprd_vibrator_probe` = ffffff800846a764，initcall `sprd_vibrator_driver_init` = ffffff8008d25e40，exit = ffffff8008d146a8；字符串含 `sprd,sc2721-vibrator`、`sprd_vibrator_probe`、`timed_output`。

## 操作与真实设备身份/分区
- 设备：Qin 2 Pro（`qin2pro`，fastboot serial 已在日志中保留，公库记录按脱敏引用）；操作前 TWRP recovery ADB 在线（transport_id 34），recovery `905fbc87…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…`，battery Charging 89%。
- 刷入：`adb reboot bootloader` → fastboot `Qin2ProSM2001021418` → `fastboot flash recovery recovery-qin2pro-e056-signed.img`（Sending OKAY 1.788s / Writing OKAY 1.661s / FLASH_RC=0，仅刷 recovery；警告 skip avb footer partition size 0 属正常）→ `fastboot reboot`。boot、vbmeta 未写。
- 启动：`fastboot reboot` 后先进入 boot 分区的 Android GSI（`treble_arm64_bvN`，uname 4.4.147 #2 armv8l，sys.boot_completed=1）；随后 `adb reboot recovery` 进入 E-056 TWRP，21:39:13Z ADB recovery 在线（transport_id 36）。
- 注意：等待脚本第一次 awk 误把 `List of devices attached` 表头当设备，第二次因 adb 输出 CRLF 未匹配 recovery；均为脚本解析问题，已手动确认。

## 预期结果
- TWRP 中出现 `/sys/class/timed_output/vibrator/enable`；写入 2000/1000 等值后读回剩余 ns（<2.147s 值为正且随时间下降），到期归零；PMIC regmap 0xeb4 在使能时由 `000003b4` 变 `000000b4`、关闭后恢复；加速度计在振动期间出现明显机械运动方差。

## 实际观察与完整日志链接
- 启动态：uname `Linux localhost 4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC aarch64`；`/proc/version` `Linux version 4.4.147 (builder@qin2pro-build) (gcc version 4.9.x 20150123 (prerelease) (GCC) ) #1 SMP PREEMPT 2026-12-23 06:00:00 UTC`；recovery `bd31e489…`、boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未改；battery Charging 89%。
- timed_output 节点：`/sys/class/timed_output/vibrator -> ../../devices/virtual/timed_output/vibrator`，仅 `enable` 属性（timed_output 类默认单属性）；pre=0。
- sysfs 测试（`vibrator_sysfs_test.txt`）：write 2000 rc0 → t0_ns=1979048577、t200ms=1736072308、t2300ms=0（uptime 138.02→140.45）；write 1500 后 0.2s=1256664384，write 0 后 100ms=0；最终 0。数值探针（`vibrator_value_probe.txt`）：500→478690923、1000→978851231、3000→-1316451835、16000→2094661843、20000→2094319074、final 0。解释：`vibrator_get_time` 返回类型 int，>2.147s 的剩余 ns 溢出为负或回绕；16000 与 20000 同为约 2.094e9 证明 clamp 15000 生效（15e9 mod 2^32）。
- PMIC regmap（`vibrator_regmap_toggle.txt`）：挂载 debugfs 后 `/sys/kernel/debug/regmap/spi5.0/registers` 0xeb4 初始 `000003b4`；write 3000 → on_immediate `000000b4`、200ms 后仍 `000000b4`；write 0 → off_immediate `000003b4`、100ms 后仍 `000003b4`。bit8 LDO_VIBR_PD 与 bit9 SLP_LDOVIBR_PD_EN 随开关翻转。
- 物理振动证据：E-056 使用 E-042 ramdisk，无 E-052 自启，冷启动 mcu_mode=0；手动运行 `qin2pro_sensorhub.sh`（push 到 `/data/local/tmp/`）后 SCRIPT_RC=0、mcu_mode=2、dmesg `CM4 Version:8(M:15,D:2,V:31,SV:543)` 与三条 `init sensor success`。IIO 设置 handle1 enable、trigger `SPRDSensor-dev1`、length=64、buffer enable=1；baseline `dd bs=40 count=50` 得 2000 B（sha `e4d64f565bfe2df3692cf76ac17e7046b9367a16864252e0c7503c950c3bae49`）；后台 `sleep 0.3; echo 3000 > vibrator/enable; sleep 1.5; echo 0` 同时 `dd count=150` 得 6000 B（sha `e3b535db86279d09538a48fc7611e1feaa9c93b8156ba848bab4086ef4a61dcf`）。
- 加速度解析：baseline n=50 handle1 ts301571000..302069000，x mean .1422/std .0510/range .2224，y -.0362/.0723/.3228，z 9.889/.1404/.538；vibration n=150 ts302079000..303594000，x .2453/1.4136/5.0211，y .146/2.9873/9.8844，z 9.8636/.3785/1.7072；最大均值偏差 5.624 m/s²（i137 ts303472000）。100ms 窗平均偏差 i<40 约 0.1–0.18，i40=2.31，i50=3.426，i80=5.321，i130=5.079；0.3s 触发后约 0.4s 起振。
- 第一次启动收尾：vib enable=0、0xeb4=`000003b4`；LED 六节点、fts_ts input0、AW 5-0058/5-0059、battery Charging 89、mcu_mode=2 保持；dmesg 完整日志 `dmesg_e056.txt`（sha `9870ee3d…`）。
- 第二次冷启动（`adb reboot recovery` 21:43:39Z）：11s TWRP online（uptime 5.98），uname 相同，分区哈希不变；vib pre=0，write 1000 → on_ns=982786616，write 0 → post=0；fresh dmesg 见 fts_ts input0 `[0.696264]`、AW chipid=0x39 `[0.892318]/[0.898611]`、tianmao battery `[0.952245]`、AW board hooks off `[1.005541]`；LED 六节点、fts、AW、battery 回归保持；mcu_mode=0（E-042 ramdisk 无自启，符合预期）。`dmesg_boot2_e056.txt` 2858 行 sha `cb33b52a…`。
- 日志：`qin2pro-local/E-056/logs/`（build.log、resolved.config、pack.log、sign.log、verify.log、flash.log、state_e056.txt、vibrator_sysfs_test.txt、vibrator_value_probe.txt、vibrator_regmap_toggle.txt、sensorhub_start_for_vib.txt、iio_base_e056.bin、iio_vib_e056.bin、boot2_e056.txt、dmesg_e056.txt、dmesg_boot2_e056.txt、state_final_e056.txt、state_boot2_final_e056.txt 等）；证据汇总 `research/evidence/2026-12-23/e056_vibrator.txt`。

## 结论
PASS（运行时，TWRP recovery 范围；物理振动由加速度计检测）。H-068 CONFIRMED（运行时）；C-123 CONFIRMED（运行时）。

## 替代解释 / 局限
- 物理振动仅在第一次启动、手动启动 sensorhub 后测量；未在第二次冷启动复测振动。
- 仅验证 TWRP recovery 环境；未验证 Android HAL（vibrator HAL / framework）、真实应用调用、suspend-resume、长时间连续振动、电流/功耗与发热。
- `get_time` sysfs 返回 int，>2.147s 溢出属驱动既有接口行为，非本次改动引入；clamp 15000 通过 16000/20000 读数间接验证。
- E-056 未包含 E-052 的 ramdisk 自启脚本，故冷启动 sensorhub mcu_mode=0；不影响 vibrator 本身。

## 回退结果
- 未回退；当前设备仍运行 E-056 signed recovery（`bd31e489…`），TWRP ADB 在线，vibrator enable=0。可随时重刷 E-042 signed recovery（`be7c24f3…`）回退；boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未改。

## 下一步
- P4 继续：将 E-052 ramdisk 自动 sensorhub 与 E-056 内核配置合并到后续集成；检查 FTS 残留警告、音频实际出声、sensorhub light/prox 物理语义、电源/充电稳定性。
- Android/HAL 功能（含 vibrator HAL、显示/触控 HAL、音频 HAL）与 boot 分区测试需用户明确授权窗口；当前 boot 保持原厂。