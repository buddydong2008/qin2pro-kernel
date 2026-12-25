# NOTES-117 / E-124：相机 HAL 与传感器只读识别

- 日期：2026-12-25 17:27–17:33 UTC+0800（stock Android 11 GSI，只读，授权 m24255）
- commit：main `97b6f96` 之后；设备 adb serial `Qin2ProSM2001021418`（stock 内核 4.4.147 #2 Nov 7 2020）
- 主假设 / 可证伪条件：本机有 1 个后置相机，可由 HAL 元数据确定分辨率/物理尺寸/对焦与候选 sensor；若 HAL 无设备则否证。
- 对照组：E-121 已列 `Number of camera devices: 1`。
- 唯一因果变量：无（只读）
- 预期：得到 pixelArraySize 与 lens 参数
- 实际观察（证据 research/evidence/2026-12-25/e124_camera_hal_probe.txt，sha256 e88ce1c9…）：
  - HAL device@3.3/legacy/0，LIMITED，Facing=Back，Orientation=90，flash available=true
  - focal 3.75 mm，aperture 1.8–3.0，minimumFocusDistance 2.0（定焦）
  - physicalSize 3.500×2.625 mm；pixelArraySize **4160×3120（12.98 MP）**；RGGB；whiteLevel 4000；ISO 100–1600
  - 设备节点：/dev/sprd_cpp、sprd_jpg、sprd_flash、sprd_image、sprd_otp、sprd_vsp、sprd-adf-dev*
  - logcat 传感器探测：gc5025n / ov13853 / imx135 三个模板均 'name match succesful'；gc5025n 驱动打印初始化（mode1 30fps）
  - 交叉核对：4160×3120 与 **OV13853**（13MP）原生阵列完全一致；GC5025 为 5MP、IMX135 为 4208×3120 → 最可能 OV13853
- 结论：**PASS（枚举+元数据）**；相机为单后置 13MP 定焦、带闪光灯，走 SPRD ISP（CPP/VSP/JPEG）；具体 sensor 型号高置信但未 100% 证实。
- 替代解释 / 局限：驱动同时探测多模板导致日志不唯一；**未做真实出帧**（需相机 App/写存储）、未验 ISP、未点闪光灯。
- 回退结果：无写入；采集后 `adb reboot recovery` 回 E-116（guard running、pm_test=none）。
- 下一步：出帧验证（可用 camera HAL 测试或 Android 相机 App，需用户同意写一张照片）；ISP/闪光灯测试。

实验 ID：E-124 / 状态：PASS（枚举/元数据） / 证据：e124_camera_hal_probe.txt（2244 B, e88ce1c99aff9451339f44aa1ffada915131e612ba900e08bfb57ce52acfe4d5）
