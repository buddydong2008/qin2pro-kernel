# NOTES-148 — E-159 相机真实出帧（Java HAL Camera2 → JPEG 4160x3120）

- 实验 ID / 日期 / commit: E-159 / 2026-12-26 18:14–18:17 CST / 98df170（本轮提交前 HEAD）
- 设备: Qin2ProSM2001021418，Android 11 GSI + stock 4.4.147 #2（自研内核 P3 已在 recovery 验证，本实验验证 stock 内核 + Android HAL 的相机全链路）
- 授权依据: 用户 m24931（2026-12-25）确认“相机真实出帧（可向 /data 写 JPEG）”。
- 主假设: H-CAM: stock 内核的 sprd DCAM/ISP/CPP/VSP + sensor 驱动 + vendor camera HAL 能真正出帧，而非仅接口存在（对应旧状态 NOT_TESTED）。
- 可证伪条件: 无 JPEG 产出 / JPEG 结构损坏 / 亮度统计为纯黑或纯噪声 / 无 DCAM-CPP-MIPI 日志 → H-CAM 否。

## 方法
- `am start -a android.media.action.STILL_IMAGE_CAMERA`；uiautomator 取 shutter_button bounds [0,0][230,544]（横屏 1440x545 逻辑坐标），`input tap 115 272` 单次拍照。
- 唯一动作变量：一次快门；不动任何 mixer/驱动/分区。

## 结果
- 产出 IMG_20261226_181452.jpg **2,188,276 B**，SOI ffd8 / EOI ffd9 完整，SOF0 4160x3120（13 MP，4:3），ffmpeg 识别 mjpeg Baseline yuvj420p。
- signalstats：YMIN 0 / **YAVG 155.729** / YMAX 208 / SATAVG 4.60 → 正常曝光的真实场景（预览小图可见白墙、黄色线缆、深色笔记本边缘），非黑帧/非噪声。
- dmesg（72514.x）：sprd,iommuexl3-dcam IOMMU restore → CAM_CORE DCAM fourcc **0x3132564e**（NV21）input 4208x3120 → output 4160x3120（need_isp 1，scene_mode 1）与 720x544 预览路径；snapshot 路径 is_path_work 0 0 1 0 0 / scene_mode 3；dcam_bin set crop_eb；SENSOR_CORE mipi open csi successfully；CPP_CORE cpp scale over；sensor id:10 temp 41.7 ℃。
- 结论: **PASS** —— 真实出帧链路完整（sensor→MIPI CSI→DCAM→ISP→CPP→JPEG 编码→文件）。

## 局限 / 未测
- 闪光灯、前置摄像头、录像 ISP 调优、第三方相机 App、AE/AWB 标定均 NOT_TESTED。
- 本实验跑在 stock 4.4.147 + vendor HAL 上；自研内核（P3 recovery 镜像）能否同样出帧，需要 Android 用户态 + vendor 模块配套，属后续 P4/P5 集成项。
- 该机 sensor 型号仍未从驱动侧确证（旧记录候选 OV13853，C 记录标 UNKNOWN）；本实验只证明 13 MP 输出，不证明具体 sensor 型号。

## 回退
- 无分区写入；仅在 /sdcard/DCIM/Camera 新增 1 张 JPEG；相机已退出（force-stop），无残留进程改动。

## 证据
- research/evidence/2026-12-26/e159_camera_real_frame.txt
- research/evidence/2026-12-26/e159_camera_photo_preview.jpg（720x540 预览）
- 本地原图: qin2pro-local/E-159/photo.jpg（sha256 见下）

## 下一步
- 自研内核侧的相机链路需要 Android HAL 环境（P5 集成）；闪光灯需要额外 GPIO/PMIC 验证；sensor 型号可用 sysfs/i2c 读取确认。
