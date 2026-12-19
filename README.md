# Qin 2 Pro（s9863a1h10）内核重建 — 项目工作区

> 工程规范：[AGENTS.md](AGENTS.md)（v1.0，原件 sha256 `f5568fa2c9a406f66f4b407435996813f6888279e45ac8528d0c9b9fb0a2e5f2`，218 行，未改动）。
> 本文件 = 项目现状 / 目标 / 入口 / 下一步；每次实质进展同步更新。
> 仓库：https://github.com/buddydong2008/qin2pro-kernel （main）。研究/文档在 main；内核实验改动走独立工作分支。
> 最近更新：2026-12-19 E-006（AVB 链公钥比对 11/11 匹配、full-chain 止于 l_modem digest mismatch；ResearchDownload R23.19.3301 INI/XML/PE 静态分析完成）。证据：research/NOTES-006.md。另：用户已拔下 Qin USB 线，当前 Pi ADB 仅剩 PLK110，Qin 实机离线。

## 当前阶段（2026-12-19 E-006 后）

| 阶段 | 状态 | 摘要 |
|---|---|---|
| P0 材料与恢复链 | **进行中** | 实机只读采集完成（经 Pi USB adb -d）：uname 4.4.147 #2、/proc/config.gz、DTB/DTBO/runtime FDT、kallsyms、分区表、pstore、U-Boot log；2026-12-19 用户拔 USB 后 Qin 已离线（adb -d 无设备，Pi 仅剩 PLK110 10.144.144.7:5555）。原厂 Android 9 内容有两套：① PAC v1.1.8 = Qin build 251（2020-11-06，system 4GB，E-004）；② q2p 国际版包 = SPRD build 12117（2020-03-23，system 3GB，E-005），与现机 vendor/product 内容、dtb/dtbo/vbmeta/l_modem 一致（vendor 仅用户改动）。E-006：两包 11/11 chain 公钥与子镜像内嵌公钥一致；full-chain 在 l_modem 因 digest mismatch 中止，OEM 根未锚定；包内 ResearchDownload.ini 保存 Repartition=1/EraseAll=0/SaveToLocalFlag=0，XML IMEI BackupFlag use=0，exe 警告未备份 IMEI 将被擦除，eMMC/重分区字串存在；运行/反汇编未验证。两套构建不能混用，整包写入/重分区/NV 行为未确认；IMEI 风险未证实；恢复链、冷启动 dmesg 仍缺；无写实机授权 |
| P1 源码寻访与基线评分 | **条件性通过** | 基线固定：Hadenix 4.4.147 @02656cbf（`C:/Users/drq-b/dsh/qin2pro-kernel-tree`，56050 files）。E-003 证据：config 与 A1_EU enabled 差 3/26；符号命中 DSI 188/206、ADF 86/217、fan54015 26/42、focaltech 75/239；adaptive-ts 0/125。适配缺口：触摸符号映射、aw87339 缺失、设备 DTB 需作板级源、ZTE 专属项剔除。见 research/BASELINE.md |
| P2 可重复构建 | 未开始（下一步） | 目标：以设备 config + 候选 A 树做首次隔离构建；先解决触摸配置映射与 DTS 选择。用户已授权 Windows gcloud 用 johnsmith 账号申请云端构建机（尚未使用）。E-006 静态收尾已完成，P2 云构建为下一执行项 |
| P3 最小启动 | 未开始 | 需用户授权与恢复链确认；禁止在无授权与无恢复链时写实机 |
| P4 子系统恢复 | 未开始 | 已知缺口：aw87339 音频 PA 驱动（H-009） |
| P5 集成交付 | 未开始 | — |

## 目录
- `research/`：DEVICE / CLAIMS（C-001..C-033）/ BASELINE / MANIFEST / HYPOTHESES（H-001..H-016）/ NOTES-001..006 / LANDMINES / evidence/2026-12-19/（含 SHA256SUMS）
- `kernel/`：BASE.txt、configs/qin2pro-device-4.4.147.config、patches/（空）
- `scripts/`：bootimg_inspect.py、capture-device.sh、diff_configs.py、config_diff.py、symcmp.py、avb_inspect.py（解析 AVB footer/vbmeta/descriptors；chain descriptor 含原始 public_key；复杂 verify 仍用 avbtool）、avb_chain_check.py（逐字节比较 chain descriptor 公钥与子镜像内嵌公钥）
- `AUDIT.md`：独立审计入口（本仓库根）
- 本地私有材料（不入库）：`C:/Users/drq-b/dsh/qin2pro-local/`（PAC 提取物、q2small 备份、设备日志、work/dts）；Pi `/home/pi/spd-tools/qin2pro/`、`/home/pi/spd-tools/q2p-intl/`（q2p 国际版解包）、`/home/pi/spd-tools/q2p国际版系统.zip`

## 开工记录（预算 / 权限 / 限制）
- 时间、算力、API 预算：用户未指定 ⇒ 按低成本离线预研推进。
- 权限：本机文件读写、公网只读检索；Pi 10.144.144.2 SSH（pi）、USB adb -d 只读（含 su 只读采集）；Windows gcloud 用 johnsmith 账号申请云端构建机编译（2026-12-19 用户授权，尚未启动 VM）。**无实机写/重启/解锁授权**（本轮仅静态只读分析，未重启、未写任何分区）。
- 访问限制：Qin USB 无序列号必须 `adb -d`；Pi 上另有 10.144.144.7:5555（PLK110）、10.144.144.11:5555（lineage_chime）无关设备。
- 构建环境：尚未使用 VM los-b1；P2 若需编译按全局规则走 `cloud-idle/project-build.sh --project qin2pro -- ...`（隔离目录 `/home/drq-b/projects/qin2pro/{src,out}`）。本地 Windows 无内核交叉工具链（待确认）。

## 下一步（最小动作）
1. **Agent（P2 准备 + P0 余项静态，无需实机）**：
   - E-006 已完成：顶层 vbmeta full-chain follow（止于 l_modem digest mismatch）、11/11 链公钥比对、ResearchDownload INI/XML/PE 静态分析（C-031/C-032/C-033）；余项为 l_modem mismatch 根因、OEM 根锚定/官方渠道证明，等待外部证据或审计线索；
   - 用用户授权的 johnsmith gcloud 账号准备云端构建环境（不改默认 gcloud 配置；按 `cloud-idle/project-build.sh --project qin2pro` 隔离构建）；
   - 解决触摸配置冲突：对比 Hadenix focaltech V2_2/V3 与设备 fts_ts 符号/接口，确定构建配置（H-010/H-011）；
   - 检索 aw87339 驱动源码（H-009）；
   - 以设备 config 为目标（kernel/configs/qin2pro-device-4.4.147.config）在隔离工作副本中准备 config 适配：touch 映射、去掉 ZTE 专属项/不存在的符号；
   - 设备 DTB/DTS 整理为可编译板级输入（以 dev_dtb.dts 为源，DTBO 保持 overlay 或按构建方式决定）；
   - 选定工具链（设备内核为 gcc 4.9.x 20150123；候选 A 描述为 Clang 9.0.3）并做首次离线构建、记录完整日志与产物哈希。
2. **用户（P0）**：当前 Qin USB 已拔、实机离线；需要继续实机只读取证时重新插线并授权 adb。原厂 Android 9 固件内容已具备两套（PAC build 251 + q2p 国际版 build 12117）；如需冷启动 dmesg/pstore，授权一次只读冷重启采集；整包刷写需在恢复链与 NV 保全验证后另行授权；现有设备 NV 备份请勿删除（IMEI 风险线索）。
3. **风险红线**：恢复链确认前不刷写实机；boot-active/boot-trim 损坏备份禁用。

## 构建入口
未建立（P2 产出门槛后固定命令与工具链版本）。
