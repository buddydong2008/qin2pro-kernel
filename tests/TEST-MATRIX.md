# TEST-MATRIX.md — 测试矩阵

状态：PASS / FAIL / INCONCLUSIVE / NOT_TESTED / BLOCKED。首次建立 2026-12-19，全部 NOT_TESTED（无设备授权与无构建）。

| 项 | 判据 | 状态 |
|---|---|---|
| 原厂对照启动 | 原厂 boot 冷启动到 Android 且 adb/串口可取证 | NOT_TESTED |
| 候选 A 可重复构建 | 固定工具链 + O= 独立目录产出 Image/DTB/模块，哈希记录 | NOT_TESTED |
| 自编内核启动（P3） | 自编译 Image + 原厂 ramdisk/DTB 启动，dmesg/ADB 可取 | NOT_TESTED |
| 存储/分区/USB/ADB | 挂载、读写、ADB 重连 | NOT_TESTED |
| 显示/背光/触摸/按键 | 实际输出、坐标、重复输入 | NOT_TESTED |
| Wi-Fi/蓝牙/音频/传感器/基带/摄像头 | 实际数据通路 | NOT_TESTED |
| 休眠/唤醒/温控稳定性 | 多轮真实 suspend/resume | NOT_TESTED |

风险：在恢复链确认且用户明确授权前，不进行任何实机写操作（见 AGENTS.md §0/§3）。
