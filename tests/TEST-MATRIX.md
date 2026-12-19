# TEST-MATRIX.md — 测试矩阵

状态：PASS / FAIL / INCONCLUSIVE / NOT_TESTED / BLOCKED。首次建立 2026-12-19；2026-12-19 E-007 更新构建/静态项（仍无实机写/启动授权）。

| 项 | 判据 | 状态 |
|---|---|---|
| 原厂对照启动 | 原厂 boot 冷启动到 Android 且 adb/串口可取证 | NOT_TESTED |
| 候选 A 可重复构建 | 固定工具链 + O= 独立目录产出 Image/DTB/模块，哈希记录 | INCONCLUSIVE（E-007：Image+2 模块 PASS 并记录哈希/日志；设备 DTB/DTBO 与 boot 未构建） |
| GCC 4.9 离线构建（Image+2 模块） | exit 0、0 warning、release=4.4.147、vermagic 匹配 | PASS（仅构建；启动 NOT_TESTED） |
| GCC 11.4 构建对照 | 同树同配置可构建 | FAIL（-Werror=array-bounds/stringop-overflow；归因工具链过新，未采用） |
| Image 静态核验 | arm64 magic、version、IKCONFIG 与 build .config 一致 | PASS（E-007：magic ARMd@0x38、release 4.4.147、嵌入 config 与 .config 相同、0 warning） |
| 原厂/设备/实验 IKCONFIG 对照 | 三处配置文本一致 | PASS（E-007：PAC 251、国际版 12117、设备 /proc/config.gz 文本 sha `d5cd8a5c…` 一致；gzip `aaec4b21…`） |
| 自编内核启动（P3） | 自编译 Image + 原厂 ramdisk/DTB 启动，dmesg/ADB 可取 | NOT_TESTED |
| 存储/分区/USB/ADB | 挂载、读写、ADB 重连 | NOT_TESTED |
| 显示/背光/触摸/按键 | 实际输出、坐标、重复输入 | NOT_TESTED |
| Wi-Fi/蓝牙/音频/传感器/基带/摄像头 | 实际数据通路 | NOT_TESTED |
| 休眠/唤醒/温控稳定性 | 多轮真实 suspend/resume | NOT_TESTED |

风险：在恢复链确认且用户明确授权前，不进行任何实机写操作（见 AGENTS.md §0/§3）。
