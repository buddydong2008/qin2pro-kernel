# HANDOFF.md — 首次交接（2026-12-19）

## 已完成
- 2026-12-19 追加：仓库已发布于 https://github.com/buddydong2008/qin2pro-kernel（main，autopush hook 已装并验证）；候选 A 已浅克隆到 `C:/Users/drq-b/dsh/qin2pro-kernel-tree`；E-002 配置比对见 research/NOTES-002.md。
- 完整读取并原样保存 AGENTS.md（v1.0）。
- 建立项目目录结构、README/AUDIT/CLAIMS/BASELINE/MANIFEST/HYPOTHESES/NOTES-001/LANDMINES。
- P1 公开源码调查：4 组候选 + 1 个否证；选定候选 A 为工作基线（待原厂比对）。
- P0 材料清点：本机无 Qin 实机在线、无镜像；公开固件社区渠道已定位（未下载）。

## 未完成 / 下一步
1. [Agent] ~~克隆候选 A 到 `../qin2pro-kernel-tree`~~ 已完成（02656cbf，56050 files）。
2. [用户] 连接 Qin 2 Pro 并授权 adb → `scripts/capture-device.sh`（只读，输出到 `logs/`）。
3. [用户] 提供原厂 boot/recovery/DTB 或 PAC（社区 v1.1.x），Agent 做 sha256 + 解包比对。
4. [Agent] 结构化差异表 → 判断 P1 门槛是否通过 → 进入 P2。

## 用户最小动作
- adb 可用后告知（或直接运行脚本）；原厂镜像任何可用来源（官网/网盘/已有本地文件）。恢复链未确认前不进行任何刷写。
