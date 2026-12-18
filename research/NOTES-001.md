# NOTES-001 — E-001 首次启动：材料清点 + 公开源码基线初评

```text
实验 ID / 日期 / 当前 commit: E-001 / 2026-12-19 / 项目仓库首次提交（见 git log）
主假设及可证伪条件: 存在可用于重建 Qin 2 Pro 4.4.147 内核的公开同源候选（H-001）；若公开 4.4.147 树与 Qin 设备无关或不可获取则反证
对照组及已知状态: 无实机、无原厂镜像；第三方声明（KevinXu07 4.14 移植、Kscope 设备树）作为对照线索
唯一因果变量 / 其余组件是否哈希相同: 不适用（探索性取证，未做对照实验）
原厂/实验镜像 SHA-256 与大小: 无（MISSING）
构建环境、命令、退出码: 未构建；仅 GitHub API / curl 只读查询（约 30 次）
操作与真实设备身份/分区（脱敏）: 无设备操作；本机 adb 仅见 PLK110（未触碰）
预期结果: 找到 >=1 个同 SoC 同版本候选；确认设备连接/固件可用性
实际观察与完整日志链接: research/BASELINE.md、CLAIMS.md、MANIFEST.md、evidence/2026-12-19/
结论: PASS（证据收集完成）；构建/启动 NOT_RUN
替代解释 / 局限: 第三方仓库可能含错误（已见 GPU 字段错误）；未读取完整源码树，仅 API 树清单 + 关键文件
回退结果: 不适用
下一步: 克隆候选 A；运行实机只读采集；获取原厂镜像
```

## 发现要点
- 候选 A（Hadenix 4.4.147）存在且可访问（API 200），非 fork，59,936 文件。
- 发现 KevinXu07 的 Qin 2 Pro 4.14.199 移植工程（内核 + 设备树 + vendor），未在 AGENTS.md §7 附录中，需纳入证据与审计。
- 附录中 nos1609 仓库确认为 Realme RMX3231/RMX3235 树。
- 原厂固件社区渠道：fatcattech.cn 多亲2pro 专属帖子、listed.to 教程（Qin2Pro_s9863a1h10_v1.1.0.zip）。
- 本机无 Qin 设备在线；历史 .dbg 有 2026-11-22 qin2pro-1418 运行 Android 11 GSI + Magisk 22.0 的痕迹。

## 公开检索式记录（可复用）
- GitHub repo search: `qin2pro`（命中 5，含 KevinXu07 3 仓与 Kscope）、`s9863a1h10`（命中 twrpdtgen/android_device_zte_s9863a1h10、carvs124524/m10-kernel-4.14）、`sc9863a+kernel`（命中 Hadenix、ForeverInLaw/sc9863a-server-kernel、Inghenius-Lab/sc9863a-rmx3231-kernel 等 9 条）。
- Web: `Qin 2 Pro 固件 线刷包 多亲2 Pro PAC` → fatcattech.cn、listed.to、baike.baidu.com、romprovider、TrebleDroid wiki。

## 预算用量
- GitHub API：本轮约 30 次调用（5000/h 限额）。未产生付费 API；未启动 VM 构建。
