# NOTES-133 — E-143：相机静态特性与振动器基线

- 日期：2026-12-25 23:02–23:04 UTC+0800；Android 11 GSI + stock 4.4.147 #2。目的：把相机/振动的原厂基线落到证据，供自研内核逐项对照。

## 与 E-124 的关系

- E-124（Round 109）已只读记录：单后置 13 MP `4160×3120`、focal 3.75 mm 定焦、带闪光灯、候选 OV13853。本实验**补充** ISO 范围、曝光范围、AF 模式、JPEG 上限、物理尺寸/CFA，并新增振动器真实波形证据；不重复主张 13 MP 结论。

## 相机服务

- 1 个摄像头（API1 可见），Device 0 ↔ `0`，无活动客户端；Provider `legacy/0` v2.5（remote），HAL `device@3.3/legacy/0` v3.3，resource cost 100；API1：有闪光灯、后置、Orientation 90；API2 metadata 99/99 项、9,224 B extra。
- 关键值（API2 原文）：`pixelArraySize [4160 3120]`（12.98 MP）、`activeArraySize [0 0 4160 3120]`、`physicalSize [3.5 2.625] mm`、`colorFilterArrangement RGGB`、`sensitivityRange [100 1600]`、`exposureTimeRange [100000 100000000] ns`、`maxFrameDuration [30 s]`、`orientation 90`、`hyperfocalDistance 2.0`、`shadingMapSize [1 1]`、`maxDigitalZoom 4.0`、`afAvailableModes [0 1 2 4 3]`、`jpeg.maxSize 19,468,808 B`。
- 结论：单颗 13 MP RGGB 后摄，ISO 100–1600、曝光 100 µs–100 ms、4× 数码变焦、支持连续 AF；HAL3 v3.3 legacy provider。

## 振动器（真实历史事件）

- `dumpsys vibrator`：`mIsVibrating=false`，haptic/notification/ring 强度均 2。
- **Previous notification vibrations**：`2026-12-25 22:07:13`，`Waveform{mTimings=[0,100,150,100], mAmplitudes=[0,255,0,255], mRepeat=-1}`，usage=NOTIFICATION，opPkg=android，来源于 `com.kkrainbow.easytier` 通知。
- 结论：振动器 HAL 真实执行过波形（基线证据）。

## 备注

- 真实 JPEG 取帧仍被图案锁阻挡；未写任何分区。
