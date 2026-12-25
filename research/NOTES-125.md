# NOTES-125 — E-135：P5 交付就绪度复评 v3（Round 117）

- 日期：2026-12-25 20:57 UTC+0800；仓库 main `90f6215`；设备 E-116 recovery 在线
- 目的：E-126 soak、E-128 冷启动、E-127/E-130 播放、E-133/E-134 录音完成后，按 AGENTS.md §3 P5 五条重新评估。

| P5 门槛 | E-096 | E-125 v2 | **E-135 v3** |
|---|---|---|---|
| ①固定 commit+配置干净重建并记哈希 | PARTIAL | MET | **MET** |
| ②去诊断 + 温度/长稳/多轮 suspend/冷启动 | NOT_MET | PARTIAL | **MET**（recovery 范围） |
| ③功能矩阵 PASS/FAIL/NOT_TESTED/BLOCKED | PARTIAL | PARTIAL | **PARTIAL** |
| ④变更清单/风险/安装前检查/回退/交接 | NOT_MET | MET | **MET** |
| ⑤基线稳定前不升大版本 | MET | MET | **MET** |

## ② 的依据
- E-097/E-116 生产源不含诊断补丁（quiet-saudio、pm-print-err 只在 E-089/E-090）。
- E-126 soak：153 轮 devices+platform 全 rc=0，guard 153 次自动重绑，tz0 27.7–30.4 ℃，均 23.5 s/轮（C-196/H-109）。
- E-128 冷启动 35 s 回 ADB，guard 自启，pm_test=none，随后 platform rc=0（C-198/H-110）。
- 局限：仅 recovery；Android 侧长稳未测。

## ③ 的明细（当前表 23 行）
- pure PASS 14；PASS+NOT_TESTED 6；SHELVED 1（指纹/GPU/ALS）；FAIL 1（E-072 用原厂模块的 ABI 路线，已被 E-073 自建 sprdwl_ng PASS 取代）；P5 行 1。
- 仍未测：相机真实出帧/ISP/闪光灯、BT 配对与音频、modem（无 SIM）、电源键语义、Android HAL AudioTrack/AudioRecord、44.1 kHz 采集。

## 结论
- **4 MET / 1 PARTIAL / 0 NOT_MET**；唯一缺口是 G6（P4 剩余需要外部条件的项目）。
- 下一步：等用户对 E-130 节拍音的听感回答；相机出帧需用户批准写 JPEG；BT 需对端；其余可离线/窗口内推进。

## 回退
无设备操作。