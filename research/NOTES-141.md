# NOTES-141 — E-151 计划：10:00–12:00 窗口 Android HAL 音频验证（播放/录音）

- 日期: 2026-12-26 00:51–00:53 UTC+0800（窗口外，仅只读探测）
- 背景: E-148 确认 4 张 ALSA 卡与 AudioFlinger；E-149 证实 tinycap 直录 SIGSEGV（不可用）；用户 m24931 已授权 Android HAL 音频（AudioTrack/AudioRecord）测试，出声仍受 m15480 时间窗限制（10:00–12:00、19:00–23:00），脚本 `scripts/audio-window-gate.sh` 先行门禁。

## 只读探测结果（窗口外，未出声）
- 已安装应用（pm list packages）：`code.name.monkey.retromusic`（Retro Music 4.0.010_0518202157，主 Activity `code.name.monkey.retromusic/.activities.MainActivity`）、`com.android.soundpicker`、`com.android.musicfx`。
- /system/bin 音频工具：`tinycap`、`tinymix`、`tinyplay`、`tinypcminfo`、`audioserver`、`mediaserver`、`screenrecord`；无独立录音 App。
- `/system/lib64/hw`：`audio.a2dp.default.so`、`audio.hearing_aid.default.so`（HAL 在别处，audio.primary.* 由 vendor 提供）。
- `cmd audio` → `No shell command implementation.`（无 CLI 播放/录音入口）。
- `/sdcard/Music/melody_c5.wav` 已在设备上，sha256 `cb4f88966a2481389b963f1ed60f14c3dfe87bd0dda618fbdb33945840b81154` 与 E-138 本地文件一致（29.37 s，C5–C6 小星星）。

## E-151 执行计划（10:00 窗口内）
1. 先 `sh scripts/audio-window-gate.sh` 确认 IN_WINDOW；记录 `tinymix` 初始 dump 与 `dumpsys media.audio_flinger` 基线。
2. **AudioTrack 路径（框架播放）**：`am start -n code.name.monkey.retromusic/.activities.MainActivity`，用 uiautomator 树定位播放按钮并 tap；同时采 `dumpsys media.audio_flinger`（Output thread 活动、frames written、采样率/格式）与 `dmesg | grep -iE 'sc2721|vbc|sprd.*audio|asoc'`；播放 `melody_c5.wav` 后由用户听感确认；结束后检查 mixer 是否由 HAL 自动恢复。
3. **AudioRecord 路径**：设备无录音 App、tinycap 崩溃、cmd audio 无实现 → 待定方案：(a) 通过 RetroMusic 无关；(b) 观察 AudioFlinger Input thread 是否可被触发（如语音助手不存在）；(c) 记录为 BLOCKED（缺录音客户端），或后续用现有 APK 工具（如有）验证。
4. 失败标准：窗口内启动播放后 `Output thread` 无活动 / frames written 不增 / dmesg 报 ASoC 错误 / 无声。
5. 结束恢复：停止播放、确认 tinymix 与初始一致、`am force-stop`。

- 结论: 计划已就绪（NOT_RUN）；窗口外不做任何出声操作。
