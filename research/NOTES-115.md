# NOTES-115 / E-122：recovery 下传感器读取受限（MCU 停在 boot 模式）

- 日期：2026-12-25 16:39–16:47 UTC+0800；commit：main `47f24c4` 之后
- 设备：qin2pro recovery（E-116，自研内核 `4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC`）；root shell（u:r:su:s0）
- 主假设 / 可证伪条件：sensor hub sysfs 接口已存在，可直接读加速度原始值；若 mcu_mode 处于 boot 模式且 raw_data 返回 EPERM 则否证。
- 对照组：stock Android 同一 sysfs（C-191）`hwsensor_id` = acc:1/prox:1/light:1/mag:2/gyr:2/prs:2，version=543。
- 唯一因果变量：运行环境（TWRP recovery vs Android vendor 启动流程）
- 预期：raw_data0 返回三轴原始值
- 实际观察（证据 research/evidence/2026-12-25/e122_sensorhub_recovery_mcu.txt，sha256 9d941078…）：
  - `mcu_mode` = **0**（SHUB_BOOT/OPDOWNLOAD 区间）
  - `version`、`raw_data0` 读取 → `Operation not permitted`；`hwsensor_id`/`sensor_info` 全 0
  - 写 `echo "1 1" > enable`、`echo "1 1 200000000 0" > batch` 后 raw_data0 仍 EPERM
  - 源码 `drivers/iio/sprd_hub/shub_core.c:1362-1384` 在 `mcu_mode <= SHUB_OPDOWNLOAD` 时直接 return -1；:1096-1147 enable/batch 解析格式已核对。
- 结论：**INCONCLUSIVE（受环境限制）**。自研内核 sensor-hub 驱动与 sysfs 完整，但 TWRP recovery 下 MCU 固件未下载，无法取数；不是内核缺陷。
- 替代解释 / 局限：MCU 固件由 Android 侧 vendor 服务下载（hwsensor_id 全 0 支持此解释）；未尝试手工下载固件。
- 回退结果：仅一次 sysfs enable/batch 写尝试（被 mcu_mode 守卫无效化），未改分区。
- 下一步：传感器功能验证并入 P5（自研内核启 Android）后再做；或在 Android 侧用我们的内核+HAL 验证。

实验 ID：E-122 / 状态：INCONCLUSIVE / 证据：e122_sensorhub_recovery_mcu.txt（1935 B, 9d941078afd583bf6d5b82a33bc042f8ae7d9c67d24c3d65f97d29271d521217）
