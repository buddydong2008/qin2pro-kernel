# Qin 2 Pro 内核重建 — P5 最终验收快照（2026-12-25 Round 119）

## 一句话状态

P2 可重复构建 + P3 recovery-only 最小启动已通过；P4 子系统恢复大部分已验（Wi-Fi/蓝牙/按键/相机枚举/音频播录/悬挂恢复/光线传感器环境限制）；P5 集成交付 gate v3 = **4 MET / 1 PARTIAL / 0 NOT_MET**（E-135）。当前设备在 E-116 recovery（带内置 UDC/ADB 守护）。

## 关键产物（sha256 前 16 位）

| 镜像 | sha256 | 大小 |
|---|---|---|
| E-097 最终候选（生产源重建，无诊断补丁） | 56a63bd43627db360bf9c3f8b46eb97972b329178ea2fb74d28e26c94c78cfb3 | 41,943,040 |
| E-116 最终候选 + 内置 UDC/ADB 守护 v5（在机） | ced4388f81d7ca11430d046b666e3f701b661cad50d0d0e0488791e8e9e189cd | 41,943,040 |
| E-056 回归基线（E-042 TWRP ramdisk + 自研内核） | bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f | 41,943,040 |
| E-059 stock #2 内核对照 | 00fe6cbfa7faf68f9dcd4d3634d3afc2e6a551cd1942de2c7e8ddd31dffe025f | 41,943,040 |
| boot（原厂，永不写） | e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a | 36,700,160 |
| vbmeta（原厂，永不写） | b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2 | 1,048,576 |

## 证据索引

- 全部 126 篇 NOTES：`research/NOTES-*.md`；主张 `research/CLAIMS.md`（C-001..C-204）、假设 `research/HYPOTHESES.md`（H-001..H-114）
- 测试矩阵：`tests/TEST-MATRIX.md`（当前表 23 行）
- 交接：`handoff/HANDOFF.md`、`CHANGES.md`、`KNOWN-RISKS.md`、`PRE-INSTALL-CHECKLIST.md`、`ROLLBACK.md`、`DIAGNOSTIC-IMAGES.md`、`P3-REQUEST.md`
- 本轮验证：`research/evidence/2026-12-25/e137_p5_final_acceptance.txt`；SHA256SUMS（24日 72 项 + 25日 61 项）全 OK；git main `2cecafa`

## 剩余缺口（P5 的 1 PARTIAL）

- Android HAL 音频（AudioTrack/AudioRecord）未测；相机真实出帧需写 JPEG 授权；BT 配对需对端设备；modem 无 SIM；电源键语义未测；传感器实数据需在 Android 环境；内核 period 唤醒修复（AON DMA 无 IRQ）未做。
- 音频声测窗口：本地 10:00–12:00 / 19:00–23:00（m15480）。
