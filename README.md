# Qin 2 Pro（s9863a1h10）内核重建 — 项目工作区

> 工程规范：[AGENTS.md](AGENTS.md)（v1.0，原件 sha256 `f5568fa2c9a406f66f4b407435996813f6888279e45ac8528d0c9b9fb0a2e5f2`，218 行，未改动）。
> 本文件 = 项目现状 / 目标 / 入口 / 下一步；每次实质进展同步更新。
> 仓库：https://github.com/buddydong2008/qin2pro-kernel （main）。提交规范：研究/文档在 main；内核实验改动走独立工作分支。
> 证据基线提交：`75233bf`（E-002：克隆候选 A 工作树、defconfig 比对、P1 发现）。首次提交 `4111690`；后续见 `git log`。

## 当前阶段（2026-12-19 首次启动）

| 阶段 | 状态 | 摘要 |
|---|---|---|
| P0 材料与恢复链 | **进行中** | 公开固件渠道已定位（第三方镜像，未下载/未校验）；实机当前未连接本机 adb；恢复链未确认 |
| P1 源码寻访与基线评分 | **进行中** | 4 个候选已取证评分；工作基线候选 = Hadenix 4.4.147 已克隆至 `../qin2pro-kernel-tree`（56050 files）；E-002 完成 defconfig 比对（见 research/NOTES-002.md）；P1 门槛未过（缺原厂 config/DTS/符号对照） |
| P2 可重复构建 | 未开始 | 待 P1 门槛 |
| P3 最小启动 | 未开始 | 禁止在未授权与无恢复链时写实机 |
| P4 子系统恢复 | 未开始 | — |
| P5 集成交付 | 未开始 | — |

## 目录
- `research/`：DEVICE / CLAIMS / BASELINE / MANIFEST / HYPOTHESES / NOTES-001 / LANDMINES / evidence/
- `kernel/`：BASE.txt、configs/、patches/（巨型源码树放独立目录 `../qin2pro-kernel-tree`，尚未克隆）
- `device/`、`scripts/`、`logs/`、`tests/`、`artifacts/`、`handoff/`
- `AUDIT.md`：独立审计入口（本仓库根）

## 开工记录（预算 / 权限 / 限制）
- 时间、算力、API 预算：用户未指定 ⇒ 按低成本离线预研推进。本轮 GitHub API 约 30 次（token 限额 5000/h，剩余 4975）。
- 权限：本机文件读写、公网只读检索。**无实机写/重启/解锁授权**。VM los-b1 仅按全局规则经 `prewarm-build.sh` 使用（本轮未用）。
- 访问限制：本机 adb（2026-12-19）仅见 `10.144.144.7:5555 product:PLK110`；无 Qin 2 Pro 在线。
- 历史本机痕迹：`.dbg/qin*`（2026-11-22/28，非本项目生成）显示设备 `qin2pro-1418`（EasyTier 10.144.144.9）曾运行 Phh-Treble GSI Android 11 + Magisk 22.0 —— 未复核，仅作线索。

## 下一步（最小动作）
1. 用户侧（P0）：连接 Qin 2 Pro 并保持 adb 授权 → 运行 `scripts/capture-device.sh`（只读）；提供原厂 boot/recovery/DTB（或 PAC 镜像）。
2. Agent 侧（P1）：克隆 Hadenix 4.4.147 固定 commit 到 `../qin2pro-kernel-tree`；与 KevinXu07 4.14 移植树的 Qin DTS/defconfig 做结构化差异表；拿到原厂镜像后提取 config/DTS/符号做对照。
3. 满足 P1 门槛后进入 P2（隔离目录 + 固定工具链构建）。

## 构建入口
未建立（P2 门槛后固定命令与工具链版本）。
