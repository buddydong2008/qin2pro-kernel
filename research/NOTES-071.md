# E-070 — WCN（Wi-Fi/BT/FM）只读盘点与 stock vendor 模块 modversions CRC 静态核对（盘点 PASS；直接加载 stock 模块 REFUTED 静态）

实验 ID / 日期 / 当前 commit: E-070（只读设备盘点 + 静态分析） / 2026-12-24 / 项目 HEAD `9560d153f52b10784eee3ad320fc8d9fc66b6730`（E-069 已提交）。设备 E-056 TWRP，recovery bd31e489…、boot e0a0a46c…、vbmeta b8e0bf43…；未刷写/未重启/未加载模块。

## 主假设及可证伪条件
- 假设 H-077：E-056 自研 4.4.147 内核可在 CONFIG_MODVERSIONS=y 条件下直接把 stock vendor WCN 模块（sprdwl_ng.ko、sprdbt_tty.ko、sprd_fm.ko）insmod 并运行。
- 可证伪条件：模块的 __versions CRC 与 E-056 Module.symvers 存在任何不匹配，或缺少导入符号；或 stock 内核 Image 不包含这些 CRC / 运行时不加载这些模块。

## 对照组及已知状态
- stock #2 内核（Image d8fd3603…，2020-11-07 构建）：Android 运行证据 `research/evidence/2026-12-19/device_modules.txt` 显示已加载 sprdwl_ng、sprd_fm、sprdbt_tty；stock Image 包含三者全部 CRC。
- E-056 自研内核（Image 249b9929…，2026-12-23 06:00 UTC）：WCN 相关符号名在 /proc/kallsyms 存在；未加载 vendor 模块（TWRP /proc/modules 为空）。

## 唯一因果变量 / 其余组件是否哈希相同
- 无因果实验；本轮为只读盘点 + 本地静态解析。未改变内核/DTB/ramdisk/mixer/分区，未 insmod，未操作设备状态。
- 对比对象：E-056 Module.symvers 与三个 vendor .ko 的 .modinfo __versions；E-056 Image 与 stock #2 Image 的 CRC 字节存在性。

## 原厂/实验镜像 SHA-256 与大小
- stock #2 Image: 17,357,464 B，sha256 `d8fd3603e968d222fa4d557b5f95a6a36a5c9ed8db5aa07e44b32ac96a53ab39`（来源 E-059/stock/stock-boot-Image；设备 boot 分区 e0a0a46c…）。
- E-056 Image: 17,306,720 B，sha256 `249b9929ade296a19c2d4185d8aca1932c2302ebe5dadcfa379a8a9b8e6c9785`；E-056 signed recovery bd31e489…（41,943,040 B）。
- vendor 模块（本地私有，不入库）: sprdwl_ng.ko 4,511,368 B sha `b4e2c86c…`；sprdbt_tty.ko 732,384 B sha `8e1bc5db…`；sprd_fm.ko 659,112 B sha `354201f4…`。

## 构建环境、命令、退出码
- 无构建。主机本地 2026-12-24 00:09–00:41 UTC+0800。
- adb 只读命令（`-s qin2pro`）：读取 /sys/class/net、/sys/bus/sdio/devices、/proc/modules、/sys/class/rfkill、/sys/bus/platform/devices/*、/proc/config.gz、/proc/kallsyms；`adb -s qin2pro exec-out 'cat /tmp/vendor/lib/modules/*.ko' > local.ko`。
- 本地分析: `python qin2pro-local/work/inspect_ko.py`（ko_inspect.txt）；`python .../cfg_key_diff.py`（cfg_diff_e056_vs_stock.txt）；`python .../check_ko_crc.py`（ko_crc_check.txt）；`python .../crc_presence.py`（ko_crc_image_presence.txt）；`python .../scan_crc_bytes.py`（crc_image_scan.txt）；从 VM 经 cloud-idle/project-build.sh 只读抓回 Module.symvers。

## 操作与真实设备身份/分区（脱敏）
- 设备：qin2pro recovery（transport_id=2），uname `Linux localhost 4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC aarch64`；E-056 TWRP。
- 只读盘点 /sys、/proc、DT；/tmp/vendor 为只读 ext4 挂载（mmcblk0p32）；未写设备、未加载模块、未重启。

## 预期结果
- 设备无 wlan0、无 SDIO 设备、无已加载模块、无 rfkill，但 DT 中 WCN/SIPC 节点存在（cpwcn_btwf 绑定 wcn_integrate_platform，wcn_wifi_cmd/data0/data1 绑定 swcnblk，sprd-wlan/wcn_bt/wcn_fm 无驱动）。
- vendor 模块 vermagic 与 4.4.147 一致，但 __versions 中大量 CRC 将与 E-056 Module.symvers 不一致。

## 实际观察与完整日志链接
- 设备盘点: 无 wlan0（net 仅 dummy0/ip6_vti0/ip6tnl0/ip_vti0/lo/seth_lte0..7/sit0）；/sys/bus/sdio/devices 空；/proc/modules 空；/sys/class/rfkill 空。platform: sprd-wlan/wcn_bt/wcn_fm NO_DRIVER；wcn_wifi_cmd/data0/data1 绑定 swcnblk；88000000.cpwcn_btwf 绑定 wcn_integrate_platform；20400000.sdio 绑定 sprd_sdhcr11；sipc@88180000 绑定 sipc。
- DT: dev_runtime.dts L5761 cpwcn_btwf（compatible sprd,integrate_marlin, reg 0x88000000 size 0x180000, wcnmodem 0x178000）；L5845/L5856/L5867 swcnblk channels 0x07/0x08/0x09；L5878 ttyBT ch4；L5887 fm；L6001 sprd-wlan compatible sprd,sp9863a。
- 配置: E-056 3317 keys vs stock 3296 keys，共 27 个 key 差异（列表见证据文件），无 WCN/module/modversions/lock 项差异；共同 CONFIG_MODVERSIONS=y, MODULE_UNLOAD=y, SMP=y, PREEMPT=y, SLUB=y, TRACEPOINTS=y, FTRACE=y, KALLSYMS=y 等。
- vendor 模块元数据: 三者 ELF64 AArch64，vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`，license GPL；sprdwl_ng 164 __versions / 163 未定义，sprdbt_tty 70/69，sprd_fm 55/54；WCN 相关导入符号齐全。
- CRC 核对（E-056 Module.symvers 8,272 entries，module_layout=0xe76c9f7d）: sprdwl_ng 164/0 missing/82 mismatch；sprdbt_tty 70/0/40；sprd_fm 55/0/24。典型 mismatch: module_layout (vendor 0xbcfc8bf4), kmalloc_caches (0x362cdeed), mutex_unlock (0xfed450d3), __mutex_init, mutex_lock, wakeup_source_*, __pm_* 等。
- Image CRC 字节扫描: stock #2 Image 含 sprdwl_ng 164/164、sprdbt_tty 70/70、sprd_fm 55/55；E-056 Image 仅 82/164、30/70、31/55，且无任何上述 vendor CRC 值（E-056 有 0xe76c9f7d 等自身 CRC）。
- 完整日志: `research/evidence/2026-12-24/e070_wcn_abi_inventory.txt`（汇总）、`e070_ko_crc_check.txt`、`e070_ko_crc_image_presence.txt`、`e070_crc_image_scan.txt`、`e070_device_wcn_survey.txt`、`e070_ko_inspect.txt`、`e070_cfg_diff_e056_vs_stock.txt`。

## 结论: PASS（WCN 只读盘点）；H-077 REFUTED（静态，stock vendor 模块与 E-056 的 CRC 不兼容）
- 盘点方面：设备侧 WCN 控制/数据通道节点与 SIPC/swcnblk 驱动存在，但用户态无线接口未出现（无 wlan0、无 SDIO、无模块、无 rfkill）；vendor 模块文件存在于只读 /vendor。
- 直接加载 stock vendor 模块的假设被 CRC 静态核对反证：所有符号名均存在但 82/40/24 个 CRC 不一致（含 module_layout），CONFIG_MODVERSIONS 会拒绝加载。本轮未执行 insmod，未污染内核。
- stock #2 内核 Image 含全部模块 CRC 且运行时已加载这些模块；E-056 基线/config 不含模块与锁相关差异 → 根因指向源码树基础 ABI/头文件布局（INFERRED）。

## 替代解释 / 局限
- 未在 E-056 上实际执行 insmod 观察内核报错（仅有静态 CRC 证据；不冒险污染/挂起设备）；CRC 不一致的具体 struct 来源未逐项定位（module_layout、kmalloc_caches、mutex、wakeup_source、tty、netdevice、cfg80211 等）。
- 字节扫描 CRC 存在性为概率性证据（4 字节模式），已结合 stock 运行时 /proc/modules 与 .mod.c 路径字符串；不构成绝对映射证明。
- 未运行 Android 环境（仅 TWRP）验证 WCN 服务/HAL；未评估蓝牙/FM 固件加载路径；未碰 wcnmodem 分区或固件文件。

## 回退结果
- 无设备写入，无需回退；设备仍在线 E-056 TWRP（qin2pro recovery）。

## 下一步
- WCN 路线：寻找与 stock #2 ABI 更一致的 4.4.147 源码树或对齐关键结构/配置；或基于 E-056 源码自研 WCN 模块并使其依赖的 CRC 与自研内核一致；不要 force-load 或关闭 modversions。
- 继续其他 P4 子系统离线盘点；E-069 物理按键需用户说“开始”后抓 `getevent -lt /dev/input/event1`；音频出声测试仅本地 10:00–12:00/19:00–23:00。