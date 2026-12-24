# NOTES-092 — recovery 会话前置就绪核查（readiness gate）

实验 ID：E-092
日期：2026-12-24（Round 78，21:06–21:20 UTC+0800）
当前 commit：efd1471（本轮仅新增文档，无内核/镜像改动、无设备操作）

## 主假设及可证伪条件
假设：设备恢复后一次会话即可完成“pstore 采集 → clean E-056 platform A/B → 必要时 E-090 诊断”，前提是本地诊断/回退镜像、脚本与解析器全部完好且口径一致。
可证伪条件：任一镜像 sha256 与历史记录不符、任一脚本 bash -n 失败、解析器单测失败或无法识别 PM `calling/returned` 行、E-090 与 E-056 镜像除 kernel 外还有差异。

## 对照组及已知状态
- 回退基线 E-056 signed `bd31e489…`；stock #2 对照 E-059 `00fe6cbf…`；诊断 E-080 `f5501f04…`、E-089 `dcebd705…`、E-090 `5980ee2c…`。
- 设备 `qin2pro offline`（本轮 transport_id 7995→8059），fastboot 空；无 ADB 可用。

## 唯一因果变量 / 组件哈希
本轮不产生新镜像；仅校验既有产物。E-090 相对 E-056：kernel 249b9929…→792c2693…，ramdisk/recovery_dtbo/second 段逐字节相同（a8de379d…/b0ea8a1f…），cmdline 追加 45 B。

## 预期结果
全部哈希匹配、6 个脚本 bash -n OK、解析器 9/9 单测 OK 且对合成截断日志判出 HANG_IN_CALLBACK + candidate_device。

## 实际观察
- 5 个 signed 镜像 + 4 个 unsigned 全部存在且哈希与记录一致（清单见证据文件 A 节）。
- bash -n：capture-after-reboot-pstore.sh、e084_platform_diag_selfheal.sh、e090_platform_diag_pstore_err.sh、e080_platform_diag_pstore.sh、e077_platform_diag_marker.sh、e079_bt_fm_insmod_test.sh 全 OK。
- `python tests/test_e083_parse_pm_pstore.py` → Ran 9 tests … OK。
- 合成日志（qin2pro-local/work/e092_synth_console.txt）→ verdict=HANG_IN_CALLBACK、candidate_device=63000000.dispc、calls=4 returns=3 pending=1。
- E-056/E-090 内嵌 kernel/ramdisk/dtbo 校验：仅 kernel 不同，其余段一致；解释了历史 ramdisk/dtbo 哈希（aa93ef94…/67523e7b…）与精确切片哈希（a8de379d…/b0ea8a1f…）的口径差异（对齐楔形 vs header 长度切片）。

## 结论：PASS（就绪）
设备恢复后可直接按证据文件 D 节 runbook 执行；无阻塞项。

## 替代解释 / 局限
- 解析器功能测试为合成用例；真实 pstore 是否含 PM 行仍取决于 E-090 打印级别与 ramoops 覆盖（C-161/H-092）。
- e083_parse_pm_pstore.py 无 --help，参数须按位置给出（次要 UX 缺陷）。

## 回退结果
无刷写；设备仍 offline，未改任何分区。

## 下一步
1) 用户长按电源 ~10 s 重启 → 按 runbook 执行 capture + 解析。
2) 若 platform 返回，转向其他 P4 子系统（E-079 BT/FM、H-087/H-088 模块 ABI 与实例化）。
3) 若挂死，按 E-090/E-059 逐级对照，定位最后未返回的 noirq 回调。
