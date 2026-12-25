# NOTES-114 / E-121：原厂 Android 只读硬件清单（确定本机真实硬件）

- 日期：2026-12-25 15:50–16:03 UTC+0800（授权：用户 m24255 允许 Android 环境只读探测）
- 当前 commit：main `0dae56e`；设备：Android 11 GSI（stock 内核 4.4.147 #2 Nov 7 2020），adb serial `Qin2ProSM2001021418`
- 主假设 / 可证伪条件：本机除触摸/按键/音频外还有加速度计、光感、接近、相机、Wi-Fi、BT、modem；若 dumpsys/sysfs 全部为空则否证。
- 对照组：E-116 recovery（E-056 内核）同名节点存在（/dev/sprd_sensor、/sys/class/sprd_sensorhub、i2c sensor_main/sub）
- 唯一因果变量：无（纯只读采集，未改任何状态）
- 预期：至少能枚举传感器与相机设备号
- 实际观察（详见 research/evidence/2026-12-25/e121_android_hw_inventory.txt，sha256 3b98833d…）：
  - 传感器 36 个 h/w sensor、13 种类型：accelerometer / light / proximity / step_detector / step_counter /
    tilt_detector / device_orientation / stationary_detect / motion_detect / significant_motion / glance / pick_up / wake_gesture；
    厂商 'Sprd Group Ltd.'，accel 5–100 Hz。→ 本机确有加速度计/光感/接近。
  - 相机：Number of camera devices = 1（Device 0），无 V4L2 节点，经 SPRD ISP + camera HAL；/dev/sprd_flash 存在。
  - modem/RIL：SIM ABSENT、reference-ril、ril-daemon running、无 /dev/radio*，数据面 seth_lte0..7、modem 通道 ttyGS0..7。
  - Wi-Fi：wlan0；BT：vendor.bluetooth-1-0 running。
  - 音频 4 卡：sprdphone / alli2s / saudiovoip / saudiolte。
  - GPU：PowerVR Rogue GE8322，GLES 3.2 build 1.10@5187610，/dev/dri + /dev/pvr_sync。
  - thermal-hal/thermald running；E-056 recovery 下 backlight max=255、battery 94% Charging 4.202 V。
  - 指纹：确认无指纹输入设备、microarray_fp refcount 0 → 维持搁置（C-190）。
- 结论：PASS（完成硬件清单）。传感器链路在自研 E-056 内核中已存在（CONFIG_SPRD_SENSOR_HUB=y、sensor_hub sysfs），
  但**尚未验证实际读数**；相机无 V4L2 节点、依赖 ISP/HAL；modem 无 SIM 不可测驻网。
- 替代解释 / 局限：只读枚举，未做传感器采样、未拍照、未插 SIM、未做 BT 配对。
- 回退结果：无需回退（未写设备）。
- 下一步：①在 E-116 recovery 读 sensor_hub 使能/raw_data 验证 accel/als 实际数据；②相机经 camera HAL 只读能否出帧；
  ③BT 在 Android 做 hcitool/配对；④物理按键 getevent（待用户说“开始”）。

实验 ID：E-121 / 状态：PASS（只读清单）/ 证据：e121_android_hw_inventory.txt（4078 B, 3b98833d9327b997c75e52a1a8df5f5d8f896a9dc63f446d73c4b94c38f5b0b3）

补充（同一轮，Android su 只读）：sensor_hub hwsensor_id 自报 acc:1(0x0020) / prox:1(0x0058) / light:1(0x0058) / mag:2 / gyr:2 / prs:2，
version=543，sensor_info '1 acc name:don't know'，raw_data0/1 空闲为 0。
=> 本机有加速度计、光感、接近；**无磁力计/陀螺仪/气压计**（status=2）。
