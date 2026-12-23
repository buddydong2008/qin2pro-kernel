# E-073 — 公开 sprdwl_ng 源码自建 WCN 模块：真机 probe、wlan0 控制与 2.4GHz 扫描（PASS，部分功能）

实验 ID / 日期 / 当前 commit: E-073（隔离构建 + E-056 TWRP 真机模块测试，只读网络配置，无分区写入） / 2026-12-24 / 项目 HEAD `2e11e62397b9497e388605ae42515f60eacf84ac`（E-071）

## 主假设及可证伪条件
- 假设（H-080）：在 E-072 证明 stock config 无法对齐 vendor 模块 CRC 后，可用公开 Marlin2 SIPC `sprdwl_ng` 源码针对 E-056 4.4.147 内核自建 out-of-tree 模块；在 TWRP 中挂载 /vendor 并提供 WCN 配置后，模块可启动 WCN 固件、注册 wlan0/phy3，并完成 ifconfig up/down 与 2.4GHz 扫描。
- 可证伪条件：模块无法编译/加载；WCN 启动失败；无 wlan0/phy3；ifconfig up/down 失败；或扫描无 BSS 结果进入 cfg80211 缓存。

## 对照组及已知状态
- 对照：E-070/E-072 已证明 stock vendor sprdwl_ng.ko 因 modversions CRC（82/164 mismatch）不可直接加载；E-056 TWRP 原先无 wlan0、无 rfkill、WCN 平台节点 NO_DRIVER（E-070）。
- E-056 TWRP 在线（recovery `bd31e489…`，uname 4.4.147 #1 SMP PREEMPT 2026-12-23 06:00:00 UTC aarch64）；boot `e0a0a46c…`、vbmeta `b8e0bf43…` 未改。
- 设备使用 stock #2 启动时 Android 下 WCN 模块可加载（E-059/E-060 背景），说明 WCN 硬件/固件可用，但本轮未在 Android 下重测。

## 唯一因果变量 / 其余组件是否哈希相同
- 变量：新增自建 out-of-tree `sprdwl_ng.ko`（KGVHub/sprdwl_ng main，Marlin2 SIPC 驱动），并在 TWRP 运行时挂载 `/vendor` 提供 `connectivity_configure.ini`/`connectivity_calibration.ini`；未改内核镜像、未改分区、未刷写。
- `/system` 未挂载；挂载 `/vendor` 只读（mmcblk0p32）。

## 原厂/实验镜像 SHA-256 与大小
- 未改设备分区：recovery `bd31e489b3341414989464c9985c6280ba0c36f8cb4e62ee32456cb642b5f65f`，boot `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`，vbmeta `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`。
- 自建模块：`sprdwl_ng.ko` 4,502,840 B sha256 `143276d3f555331c694defc11004b491e1bb53d84e59fae8d81a6e11ed1b149d`（模块私有二进制未入库）；源码归档 `sprdwl_ng.tar.gz` 90,833 B sha256 `6de7ffa487742bf342e07f14399fc80da112993627c1e57b4c881deccf49af7d`。
- 自建 iw：`iw_static` 1,788,720 B sha256 `51a156c32a8c5b401a22d4cb3828f53b7cff212d6fde98ff39813d205feed1c3`（ELF64 AArch64 static，iw 6.9 + libnl 3.9.0）。

## 构建环境、命令、退出码
- VM los-b1，E-056 构建树 `out-e056/build-gcc49`，GCC 4.9 工具链；out-of-tree 编译 `sprdwl_ng.ko` 成功，build log `qin2pro-local/E-073/build-attempt1.log`（sha256 `5a62cb98620900c4556487260bce5bc340c045378b1b2886fcd879f227807c8f`，22 行，MODPOST 1 modules）。
- iw 6.9 静态构建：libnl 3.9.0（`--host=aarch64-linux-gnu --enable-static --disable-shared --disable-cli`）；iw `NO_PKG_CONFIG=1`，include `prefix/include/libnl3`，`LDFLAGS=-static`，IW_BUILD_RC=0（见证据）。

## 操作与真实设备身份/分区（脱敏）
- 设备：`qin2pro recovery`（ADB `-s qin2pro`），E-056 TWRP；所有操作在本轮 TWRP 运行时内存/文件系统，未刷写/未重启。
- 挂载 `/vendor`：`mount -t ext4 -o ro /dev/block/by-name/vendor /vendor` rc=0；`/vendor/etc/connectivity_configure.ini` 7,481 B（conf_version = 3，2020-03-23），`/vendor/etc/connectivity_calibration.ini` 13,530 B。
- 模块加载/复位：`rmmod sprdwl_ng` rc=0；`echo rebootwcn > /proc/mdbg/at_cmd` rc=0；`insmod /data/local/tmp/sprdwl_ng.ko` rc=0。
- 网络控制：`ifconfig wlan0 up` rc=0、`ifconfig wlan0 down` rc=0；`iw_static dev wlan0 scan trigger` rc=0、`iw_static dev wlan0 scan dump` rc=0。

## 预期结果
- insmod 后 WCN 启动（finish OK、WIFI:4），phy3/wlan0 注册；ifconfig up 进入 RUNNING 并收发控制命令；scan trigger 后 scan dump 有 BSS。

## 实际观察与完整日志链接
- 第一次 insmod 失败：找不到 `/system/etc/connectivity_configure.ini` 与 `/vendor/etc/connectivity_configure.ini`，CP 报 `WCN: mdbg_assert_read:WCN Assert in wifi_configuration.c line 731, The version of connectivity_configure.ini is wrong !,puh->len 98`，随后 `MARLIN boot cp timeout`、`err, driver is not ok`。raw log `qin2pro-local/E-073/logs/runtime1_wnclog.txt`（sha `eb08ba38…`）。
- 挂载 /vendor 后直接重载仍失败：`WCN_ERR: in dump status subsys=2!` → `sprdwl sipc:sprdwl_intf_init start wcn err` → `err, driver is not ok`；原因是首次 CP 断言遗留 carddump 状态。读 `wcn_procfs.c:730-740` 确认 `rebootwcn` 分支会 `set_carddump_status(false)` + `wcn_device_poweroff()`；执行 `rmmod` + `echo rebootwcn > /proc/mdbg/at_cmd` 后重新 insmod 成功。raw `runtime3_full.txt`（sha `6b934d58…`）。
- 成功 probe（`runtime4_reset_insmod.txt`，sha `10f5cb2a…`）：BTWF magic 0x5a5a5a5a→0x23456789→0x45678901→0x56789012，wait_count 12；`WCN: finish OK!`；`after start2 ... WIFI:4`；`WIFI_CMD_GET_INFO` 回 `chip_model:0x2332, chip_ver:0x1050000, fw_ver:28887, fw_std:0x7f, fw_capa:0x1ffe`；`WIFI_CMD_SET_REGDOM`/`WIFI_CMD_OPEN` 有响应；`iface 'wlan0' ... type 2 added`；`cali_save_file(), open error!` 为非致命（/mnt/vendor/wcn 未挂载）。
- probe 后状态（`runtime4_after_state.txt`，sha `17ba5741…`）：`/sys/class/net/wlan0`、`/sys/class/ieee80211/phy3` 出现，`/sys/bus/platform/devices/sprd-wlan/driver -> .../drivers/wlan`，lsmod `sprdwl_ng 155648 0`，rfkill0 phy3 state=1。
- ifconfig 控制（`runtime4_ifconfig_updown.txt`，sha `7dc457ed…`）：up rc=0，2 s 后 `UP BROADCAST RUNNING MULTICAST MTU:1500`；dmesg `sprdwl_open` 及 `WIFI_CMD_MULTICAST_FILTER`/`WIFI_CMD_POWER_SAVE`/`WIFI_CMD_NOTIFY_IP_ACQUIRED` send/recv rsp；down rc=0、state=down。
- iw（`iw_dev.txt`，sha `cbe6aa75…`）：`iw --version` 6.9；`iw dev` 显示 `phy#3 Interface wlan0 ifindex 15 wdev 0x300000001 type managed`；`iw list` 显示 Wiphy phy3、2.4GHz ch1..14、managed/AP/P2P、scan/connect/disconnect 支持。
- 扫描：合并命令 `iw dev wlan0 scan` 阻塞直至 50 s 超时，但 dmesg 已在 0.78 s 内显示 `sprdwl_cfg80211_scan n_channels 14`、`WIFI_EVENT_SCAN_DONE`、`sprdwl_event_scan_done got 49 BSSes`；iw 6.9 源码 `scan.c` 的 `handle_scan_combined` 自带注释说明『发送 trigger 后才开始监听 NEW_SCAN_RESULTS，可能错过事件』（race）。改用拆分命令后成功：`iw dev wlan0 scan trigger` rc=0；2 s 后 `iw dev wlan0 scan dump` rc=0，36,716 B，解析出 21 个 BSS；日志 `iw_trigger_diag.txt`（sha `8c9fef77…`）显示 `sprdwl_event_scan_done got 34 BSSes`（34 帧经 cfg80211 去重/入库后为 21 BSS）。SSID/BSSID/MAC 不入库；原始 `iw_dump2.txt` 仅本地保留。
- 结论：H-080 CONFIRMED（运行）；C-142 OBSERVED。

## 结论: PASS（probe/控制/扫描）；关联、数据面与 Android HAL NOT_TESTED

## 替代解释 / 局限
- 仅 TWRP 环境下的 out-of-tree 模块；`/vendor` 手动只读挂载，重启/冷启动后不自动存在；未测试关联/认证/DHCP/数据吞吐（需 wpa_supplicant 或手工连接安全网络，本轮未接网络）、AP 模式、5GHz、suspend/resume、Android HAL/wpa_supplicant、BT/FM。
- `iw scan` 合并命令挂起解释为 iw 自身事件监听 race（有源码注释支持），未用抓包/内核打点进一步验证；拆分 trigger/dump 已获得实际 BSS 结果。
- 未修改设备分区，未验证模块随 Android 启动自动加载；自建模块与 vendor 模块的固件/校准兼容性仍需对比验证。

## 回退结果
- 测试结束 `ifconfig wlan0 down` rc=0；模块仍可 rmmod；`/vendor` 为 ro 挂载；未刷写，分区哈希与 E-056 一致。

## 下一步
- 在 Android GSI（原厂 #2）或后续自研 boot 上验证自建模块与 vendor wpa_supplicant/HAL 配合，尝试扫描+关联开放/测试 AP 与数据吞吐；同时继续 P4 其他子系统（BT/FM、相机/ modem、suspend-resume）与 P5 集成；物理按键等待人工『开始』采集。