# NOTES-129 — E-139：Android 相机取帧与 HAL 音频尝试（被图案锁阻挡）

- 日期：2026-12-25 22:06–22:27 UTC+0800；设备从 E-116 recovery `adb reboot` 进入 Android 11 GSI（stock 内核 4.4.147 #2，serial `Qin2ProSM2001021418`）。
- 目的：按用户 m24931 授权做相机真实出帧与 Android HAL 音频验证。

## 相机（只读枚举）

- `dumpsys media.camera`：1 个摄像头；HAL `device@3.3/legacy/0`；有闪光灯；后置、Orientation 90、LIMITED。
- `com.android.camera2` 存在（`CameraLauncher`）；`/vendor/bin` 只有 `cameraserver`，无厂商相机测试二进制。

## 阻塞：图案锁

- `dumpsys lock_settings` → **CredentialType: Pattern**（设备已设图案解锁）。
- `KEYCODE_WAKEUP` 后 `mWakefulness=Awake`，但 `mCurrentFocus=NotificationShade`、`isKeyguardShowing=true`；`uiautomator dump` 全是 keyguard 节点（时钟/充电/锁图标）。
- 上滑两次、`KEYCODE_MENU`、`wm dismiss-keyguard` 均无效；`locksettings get/set-disabled` 报 `Credential can't be null or empty`（存在凭据时必须校验）。
- **没有猜图案、没有清除凭据**；相机 UI 自动化无法进行，取帧未执行。

## Android HAL 音频

- `init.svc.audioserver=running`、`init.svc.vendor.audio-hal-2-0=running`、`/dev/snd/controlC0..C2` 存在；AudioFlinger 有输出线程（AudioOut_D / AudioOut_15），空闲 0 轨。
- 已装 `code.name.monkey.retromusic`；把 C5 旋律复制到 `/sdcard/Music/melody_c5.wav`（5,639,468 B）；`am start VIEW file://… -t audio/wav` 送达，media_session 出现该包但 `state=null`，AudioFlinger `numTracks=0`。
- 结论：锁屏状态下应用不能到前台，播放未启动，HAL 未被实际驱动。

## 结论与下一步

- 两项测试都需要**用户先解锁一次**（图案是用户凭据）。设备现停在 Android，等解锁后即可继续：①相机拍照写入 /sdcard/DCIM 并回拉校验；②用 RetroMusic 播放在 AudioFlinger 上验证 HAL；③随后做电源键语义测试（用户短按一次电源键，抓 getevent 与 Wakefulness 变化）。
- 未写任何分区；boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未动。
