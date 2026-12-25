# NOTES-135 — E-146 Android 原厂基线补充：modem/telephony、电池、热区与 CPU/GPU

- 实验 ID / 日期 / 当前 commit: E-146 / 2026-12-25 23:42–23:47 UTC+0800
- 主假设及可证伪条件: H-117「stock 4.4.147 + Android 11 GSI 上，modem/RIL、电池计、热区与 GPU 均按原厂配置正常上报」；可证伪：RIL 未运行、无 baseband 版本、无 thermal zone、GPU 渲染器缺失。
- 对照组及已知状态: E-140（WLAN/BT/显示 runtime）、E-143（相机静态）；无镜像改动。
- 唯一因果变量: 只读采集，无变量变更。
- 镜像 SHA-256: 未变（boot e0a0a46c…、vbmeta b8e0bf43…）。
- 命令与环境: Windows platform-tools adb；详见证据文件。thermal 需 su（uid=0 root, magisk 域）。
- 操作与设备身份: Qin2ProSM2001021418，只读。
- 预期结果: 见下列实测。
- 实际观察（完整日志 research/evidence/2026-12-25/e146_modem_thermal_gpu.txt）:
  - 属性：gsm.version.baseband = FM_BASE_18B_W19.10.2_P25.03|sc9863A_modem|12-09-2019 18:10:02；gsm.version.ril-impl = android reference-ril 1.0；init.svc.vendor.ril-daemon=running；persist.radio.multisim.config=dsds；ro.opengles.version=196610 (3.2)；init.svc.gpu=running。
  - gsm.sim.state = ABSENT,ABSENT → telephony.registry Phone0 mServiceState 语音/数据均 OUT_OF_SERVICE；无 SIM 时属预期。
  - 电池：USB powered，level 100，voltage 4392 mV，temp 341 (34.1°C)，charge_counter 2,130,000，Max charging current 550 mA @5 V。
  - 热区（su）：zone0 cpu-thmzone 56.9°C、zone1 gpu-thmzone 55.9°C、zone2 chg-thmzone（temp 读取 EINVAL）、zone3 board-thmzone 49.1°C；cooling_device0/1 = thermal-cpufreq-0/1，cur 0，max 4/5；policy=power_allocator。
  - CPU：cpu0-3 max 1.2 GHz、cpu4-7 max 1.6 GHz，采集时全部跑在 max；governor 节点 shell 下为空（需 su 复核，遗留）。
  - GPU：GLES = Imagination Technologies PowerVR Rogue GE8322, OpenGL ES 3.2 build 1.10@5187610；GPU missed frame 899（累计）。
- 结论: PASS（只读基线）。modem/RIL、电池计、热区、GPU 全部按原厂配置存在且可读。
- 替代解释/局限: SIM 缺失，未验证注网/通话/数据；chg-thmzone 温度读失败需进一步确认（可能无 temp 节点或需不同路径）；governor 待 su 复核。
- 回退: 无需回退。
- 下一步: 电源键语义（E-145 待用户按键）、HAL 音频（10:00–12:00 窗口）、SIM 插入后注网验证需用户提供 SIM。

## 追加复核（23:49）
- `scaling_governor`（su）= schedutil（cpu0/cpu4 均）；之前 shell 读到空是权限/no-such 节点问题。
- `thermal_zone2` 目录仅含 power_allocator 参数（k_po/k_pu/k_i/k_d/slope/integral_cutoff/passive/policy/power/mode/offset/available_policies），无 `temp`/`type`-温度对——即 chg-thmzone 为虚拟 IPA zone，`temp` 读取 EINVAL 属预期，不是缺陷。
