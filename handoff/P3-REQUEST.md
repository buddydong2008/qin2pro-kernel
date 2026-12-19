# P3 最小启动请求与恢复链确认（2026-12-19，E-012/E-015）

## 现状
- **P2 已完成的静态/构建产物**：Qin 板级 DTS/DTBO（E-008）、FTS V3 触摸 bringup、AW87339 主/副驱动与 SPRD board hook（E-010，GCC 4.9 构建 0 warning），stock 12117 与 251 的 AW87339/hook 指令级语义等价已静态确认（E-011）；E-013 clean replay/确定性构建通过，E-014 单变量验证 `LDFLAGS_BUILD_ID=` 后跨 O Image/Image.gz 逐字节一致。
- **当前设备**：Qin 2 Pro（s9863a1h10，SC9863A/SharkL3），无线 ADB 已持久化；当前运行 GSI Android 11 + Magisk 22，bootloader unlocked/orange；active vbmeta flags=2（verification disabled）；当前内核为原厂 4.4.147 #2（2020-11-07）。
- **E-015 当前候选（仅 boot，E-012 为前身）**：`C:/Users/drq-b/dsh/qin2pro-local/E-015/boot/boot-qin2pro-e015-e010kernel-unsigned.img`，36,700,160 B，sha256 `6946c6ef1d80f814d95971fa5ccf8d8af46fe98096a4c6c6210218f12b1b857a`。
  - 模板 = 设备当前 boot 分区只读镜像 `boot-current-readonly.img`（36,700,160 B，sha256 `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`），保留当前 Magisk ramdisk（sha `05a40aad…`）与 recovery_dtbo（sha `67523e7b…`）。
  - 相对 E-012（`109eb4b1…`）唯一差异：E-012 的 header id 为模板 stock id `1d93e6c3…`（不符合 AOSP 公式，stale）；E-015 按 Android 9 AOSP mkbootimg 公式重算为 `641aa9fbe1ff76e9d64dff9516ad59b44bf32068000000000000000000000000`。E-012/E-015 `cmp` 仅 20 B 不同（1-based 577..596）。
  - kernel 为 E-010 Image（17,304,800 B，sha256 `a9e0c502ec498bd22e6a38dd216e1fc95cf93b3bd7a67416ac1debbf333e9c1d`）；因 kernel_size 变化，按 boot v1 重算 ramdisk/recovery_dtbo 偏移；移除尾部嵌入 vbmeta/AVB footer；header 相对模板 diff [8,9,576..595,1637]，其余字段相同。
  - 静态验证：输出 36,700,160 B；kernel/ramdisk/recovery_dtbo 哈希逐项核对；`bootimg_inspect.py` 解析一致；`bootimg_id_check.py` E-015 match=True（4 个 stock/设备参考镜像也全部 match）；同输入重封 sha 一致；无 AVB footer/AVB0。
- **证据**：`research/NOTES-012.md`、`research/NOTES-015.md`、`research/evidence/2026-12-19/e012_*`、`e015_*`；E-014 见 `research/NOTES-014.md` 与 `logs/E-014/`。

## 关键规则（当前默认只读）
- AGENTS 默认只读：未经用户明确授权，不写任何分区、不重启设备、不修改安全策略。
- 用户 2026-12-19 已授权云端构建（johnsmith gcloud 账号），但**该授权不包含实机写/重启**。
- 恢复资产已保存：`boot-current-readonly.img` 同时在本机 `C:/Users/drq-b/dsh/qin2pro-local/device-backup/` 与 Pi `/home/pi/spd-tools/qin2pro/device-backup/`，sha256 一致。

## 尚待确认的恢复链（阻塞 P3 实机写入）
1. 设备是否支持 fastboot？可用按键/重启进入 bootloader 后 `fastboot devices` 是否识别（当前未测）；是否有 A/B 槽位（从现有分区表看是单 boot 分区，未发现 _a/_b；仍以现场 fastboot getvar 为准）。
2. 若自编 boot 无法启动，如何回写原 boot？候选路径：fastboot flash boot、SPRD 下载模式/ResearchDownload、或 recovery 通道；哪条已在本机验证可用尚 UNKNOWN。
3. ResearchDownload 整包会涉及重分区/NV 风险，未验证前不采用；不写 bootloader/分区表/super/userdata/preloader/NV。
4. 证据采集：启动成功后需取证 `uname -a`、`/proc/version`、dmesg（冷启动早期）、显示/触摸/音频/ADB；若无法启动，需要串口/pstore/USB 枚举/恢复工具证据。

## 请求用户选择（最小动作）
- **A（推荐，先探测再写）**：授权我重启设备进入 bootloader，执行只读探测（`fastboot devices`/`fastboot getvar`）确认恢复通道；不写分区。探测完成后向你报告，再请求仅写 boot 的授权。
- **B（直接 P3 单变量测试）**：明确授权“仅写 boot 分区（`/dev/block/by-name/boot`，36,700,160 B 容量核对）为 E-015 候选（sha `6946c6ef…`）并重启”，且指定/确认你已知可用的救砖方式（例如 fastboot 或下载模式）；我按最小步骤执行并在启动后取证。
- **C（暂不操作实机）**：保持只读，我继续离线准备 P3 取证脚本、失败日志比对与恢复材料。

## 操作边界（若获授权）
- 仅允许写 `boot` 分区（必须核对目标分区大小/哈希与备份），不写 bootloader/分区表/recovery/super/userdata/preloader/NV。
- 写入前再次校验候选镜像 sha256 与当前 boot 备份；写入后立即读取回校验或按 bootstrap 校验（若采用 dd/分区写工具）；重启后先尝试 `adb devices` 与无线 ADB（`persist.adb.tcp.port=5555`），再采 `uname`/dmesg。
- 若启动失败，按用户确认的恢复方式回写 `boot-current-readonly.img`（sha `e0a0a46c…`）。

## 备注
- 本文件只是请求与操作边界，不代表已获授权；在你明确回复前不会执行重启或写入。
- E-015 仅静态封装/公式核验：header id 不是签名，无 AVB footer 的 unsigned boot 是否被 bootloader 接受 UNKNOWN；未刷写/未重启/未启动。
- 设备当前无线 ADB 持久化，不依赖 USB；重启用 `adb -s <无线地址>:5555 reboot` 即可，但无线地址由 DHCP 分配，重启后 IP 可能变化。
