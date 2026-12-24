# NOTES-083 — E-083: E-074 platform/noirq 挂死后 pstore/marker 自动判读工具与采集脚本补强（离线准备）

实验 ID：E-083 | 日期：2026-12-24（UTC+0800，Round 66/96）| 当前 commit：978a923b765e292f08fe12a84b8657cde1e50f75
状态：PASS（离线工具与自检）/ 设备运行 NOT_RUN（qin2pro 仍 offline；未刷写、未构建、未重启、未发声）

## 主假设与可证伪条件
- 目标：设备恢复后，E-074 `pm_test platform` 再次挂死并强制重启时，能在 Android/GSI 重启后的 `/sys/fs/pstore/console-ramoops*` 与 `/data/local/tmp` marker 中自动识别最后一条 PM `calling` 设备，区分挂死阶段。
- 可证伪条件：若 pstore 为空/被 boot 覆盖到没有任何 `PM: suspend entry`/`calling` 行，解析器应返回 `NO_PM_EVIDENCE`；若 marker 是 ARMED 但 `pm_print_times != 1`，返回 `UNKNOWN_DEBUG_DISABLED`；若 marker 有 RETURNED 或 suspend exit，返回 `RETURNED`，不得误报 HANG_IN_CALLBACK。9 个单元测试覆盖这些分支并全部通过。

## 对照/基线
- E-074 E-056 TWRP（recovery bd31e489…、boot e0a0a46c…、vbmeta b8e0bf43…；4.4.147 #1）：`pm_test devices` PASS（430.264 ms suspend + 5 s wait + 32.643 ms resume），`pm_test platform` 后 ADB offline、无 dmesg、pm_test 未复位、需长按电源。
- E-082 静态结论（C-150/C-151/C-152、H-086）：platform 额外进入 dpm_suspend_late/noirq + 5 s 等待/逆序 resume；watchdog feeder 仍喂狗不会自动复位；运行时 e080 脚本设 console_suspend=0、pm_print_times=1、printk `7 4 1 7` 可让 PM pr_info calling/returned 行进入 32 KB ramoops console；E-080 镜像可作 pstore 覆盖回退。

## 唯一因果变量 / 组件哈希
- 本轮未构建、未刷写、未改设备；新增/修改的仅是主机端离线判读工具：
  - `scripts/e083_parse_pm_pstore.py` 10494 B sha256 `fe46084b14c89b83acd0d70f26fa2c9de2e4f535fdeccf87881202b831b1760e`
  - `tests/test_e083_parse_pm_pstore.py` 4347 B sha256 `0c26b923daf93056149a9c4aa5710c3582df155306c0d58fa5b563dee976c437`
  - `scripts/capture-after-reboot-pstore.sh` 3693 B sha256 `c8f9bc30db6e81f827f36e183fc643539399e8a3e274e05e990cf1e7d85b18f0`（新增 `/data/local/tmp` e074/e077/e080 marker 与 e080_run 原值文件抓取）
  - 设备三分区哈希本轮未读（设备 offline）；上轮记录 recovery `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`、boot `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`、vbmeta `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2` 应保持不变。

## 构建环境、命令、退出码
- 无内核/模块构建。Windows python 运行单元测试：`cd qin2pro-kernel && python tests/test_e083_parse_pm_pstore.py` → exit 0，`Ran 9 tests in 0.001s — OK`。
- 静态语法检查：`bash -n scripts/capture-after-reboot-pstore.sh` → RC 0。
- CLI 合成冒烟：`python scripts/e083_parse_pm_pstore.py /tmp/e083_test_pm.txt /tmp/e083_test_marker.txt` → verdict=HANG_IN_CALLBACK，candidate_device=dispc。
- 证据：`research/evidence/2026-12-24/e083_pm_pstore_parser_selftest.txt`（含文件哈希、9 个测试名、输出摘要、采集脚本新增清单）。

## 操作与真实设备身份/分区
- 本轮设备 `qin2pro offline transport_id=516`、fastboot devices 空；只做主机端离线文件/脚本修改。无实机操作、无开机、无 insmod、无刷写/重启。

## 预期结果
- 设备恢复后：运行 `capture-after-reboot-pstore.sh <OUT>`（新增强制抓 marker）；在有 pstore 的 OUT 上运行 `python scripts/e083_parse_pm_pstore.py <OUT>/console-ramoops.txt <OUT>/e080_platform_diag.txt`（或 e077 marker）。
- 若日志有未匹配 calling（如 `70800000.i2c+` 或 `dispc+`）→ HANG_IN_CALLBACK + candidate_device，直接指向 noirq 回调；若只有 entry 无 calling → HANG_BEFORE_FIRST_CALLBACK；若有 wait 无 exit → HANG_AFTER_TEST_WAIT_BEFORE_RESUME；若 marker RETURNED 或 suspend exit → RETURNED；无证据 → 走 E-080 诊断镜像/E-059 stock #2 对照。

## 实际观察与完整日志链接
- 9/9 测试通过；CLI 合成样本输出正确（见证据文件）。未在真实 pstore/marker 上运行；当前 `/sys/fs/pstore` 内容未知（设备 offline）。

## 结论: PASS（离线工具自检）/ NOT_RUN（真实设备）
- 解析器覆盖 RETURNED、HANG_IN_CALLBACK（含截断环）、HANG_BEFORE_FIRST_CALLBACK、HANG_AFTER_TEST_WAIT_BEFORE_RESUME、UNKNOWN_DEBUG_DISABLED、NO_PM_EVIDENCE 六类；采集脚本在设备线后可直接补充 marker 证据。
- E-083 仅提升取证自动化，不改变 E-074/H-081/H-086 的假设状态；H-086 仍为 HYPOTHESIS，待 clean E-056 platform A/B 验证。

## 替代解释 / 局限
- 解析器只支持 E-080/E-077 marker 的固定文本格式与 PM calling/returned 行；若 pm_print_times 未生效（如 sysfs 不可写/被 init 覆盖）则可能只出现 entry，判为 HANG_BEFORE_FIRST_CALLBACK 而非具体设备。
- pstore console 仅 32 KB，长按后 Android 启动仍可能覆盖；marker 在 /data/local/tmp（userdata）通常可跨重启保留，但若进入 recovery 前 /data 未挂载/被清则不可用。E-080 低 loglevel 镜像仍是回退。
- 未在真实设备执行，未验证 Android GSI 下 `su -c cat` 对 `/data/local/tmp`、`/sys/fs/pstore` 的权限；capture 脚本已有 root/su 双路径。

## 回退结果
- 不改设备、不改分区；无回退动作。恢复后先只读 `capture-after-reboot-pstore.sh`，再决定是否运行 clean E-056 platform A/B 与 E-080/E-059 对照。

## 下一步
1. 等用户长按电源约 10 s 强制重启并回复“已重启”。
2. 设备恢复后只读确认设备 serial、pm_test、recovery/boot/vbmeta 三分区哈希与残留 dmesg/pstore。
3. 运行 `scripts/capture-after-reboot-pstore.sh <OUT>`；用 `e083_parse_pm_pstore.py` 判读已有 pstore/marker。
4. clean E-056（不加载 sprdwl_ng.ko、不挂 /vendor）上运行 `scripts/e080_platform_diag_pstore.sh`（nohup 分离）；若 >20 s offline，长按重启后立即抓取并用解析器定位最后 calling。
5. 仍无 pstore 证据再考虑 E-080 diag recovery（sha `f5501f04…`）或 E-059 stock #2 对照（`00fe6cbf…`）；E-079 BT/FM 载入测试放到 suspend A/B 之后。
