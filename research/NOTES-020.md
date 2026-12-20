# NOTES-020 — Pi 4 VL805 xHCI 崩溃与 USB 过流诊断（E-020）

- 实验 ID：E-020（基础设施事故诊断，不是内核构建实验）
- 日期：2026-12-20 00:04–00:10 UTC（Pi 本地 08:04–08:10 CST）
- 当前 commit：`d2d09d150f0549691dc678be3c1bdfa522164e42`（E-019）
- 设备：Raspberry Pi 4 Model B Rev 1.4（`10.144.144.2`），kernel `6.18.33+rpt-rpi-v8 #1 SMP PREEMPT Debian 1:6.18.33-1+rpt1 (2026-06-01) aarch64`；USB 控制器 `0000:01:00.0 VIA VL805/806 xHCI`（`xhci_hcd`）
- 当前阶段：P3 恢复链/实机验证准备；Qin 未写入、未刷写、未重启；仅重启 Pi 一次。

## 主假设及可证伪条件
- 假设：2026-12-19 约 18:30 UTC 起 Qin USB/fastboot 在 Pi 上不可见，是 VL805 xHCI 控制器因 USB 端口过流/供电条件崩溃（HSE→命令环 abort 超时→HC died），不是 adb server 或 Qin 内核问题。
- 可证伪条件：重启 Pi 后控制器仍不恢复；或 dmesg 无 `Host System Error`/`over-current`；或日志显示 usbfs/adb 请求先造成控制器故障；或换用单台设备/独立供电后 over-current 仍原样出现。

## 对照组及已知状态
- 事故前 Pi 已连续运行 12 天 23 小时（00:04:41 UTC `uptime` 12 days 23:08）；重启前 `lsusb` 只有 root hub（无 VIA hub、无任何下游设备），`adb devices` 无 Qin，`ping 192.168.1.147` 失败。
- 软重启前 `vcgencmd get_throttled` = `0x0`（无 SoC 欠压标志；该值不覆盖 USB VBUS 端口过流）。
- 硬件拓扑（重启后 00:06:17 UTC）：Bus 001 root_hub 1p → 内部 `2109:3431 VIA Labs Hub` 4p；Bus 002 root_hub 4p。Qin 与 Redmi 9T 曾分别挂在 `1-1.1` 与 `1-1.2`。

## 唯一因果变量/操作
- 唯一主动操作：00:05:49 UTC 执行 `sudo -n systemctl reboot`（用户 m05323 同意）重启 Pi。
- 未改 `/boot/firmware/config.txt`、未改内核参数、未拔插或改接 USB 物理拓扑、未写 Qin、未刷写任何分区。
- 构建/镜像：无；本轮不产生镜像。

## 操作与真实设备身份/分区
- 只读 SSH 到 Pi；重启后 14 s SSH 恢复，内核启动 FIRST ENTRY = 00:05:49 UTC。
- USB 观察不涉及分区写入；Qin 依据 `adb` 的 `product:treble_arm64_bvN`、`usb:1-1.1` 与无线地址 192.168.1.147 识别。设备序列号已从证据文件删除。

## 实际观察与完整日志
- 原始（脱敏）证据：`research/evidence/2026-12-20/e020_pi_vl805_crash.txt`；本机未入库的完整重启前 dmesg 在 `qin2pro-local/work/pi-xhci-2026-12-20/preboot-full.txt`（2012 行，含其他设备序列号，禁止提交）。
- **重启前（崩溃时刻）**：
  - 1099959.002351 `xhci_hcd 0000:01:00.0: WARNING: Host System Error`。
  - 1099963.931673–1099968.890759 `usb 1-1.2: usbfs: usb_submit_urb returned -19`（共 11 行，全部晚于 HSE）。
  - 1099977.757067 `Abort failed to stop command ring: -110`；随后 `xHCI host controller not responding, assume dead`、`HC died; cleaning up`，所有 USB 设备断开。
  - 崩溃前 1092800–1092832 s：`usb 1-1-port2` 反复 `Cannot enable. Maybe the USB cable is bad?`、`attempt power cycle`、`unable to enumerate USB device`；随后 `usb 1-1.2: new high-speed USB device number 127`（设备号达到 127）。
  - 1098480.763365 s（约 2026-12-19 18:04:41 UTC）Qin 以 `18d1:0fff` `fastboot Gadget` 枚举；19 日 18:29:20 UTC 左右发生 HSE（由 uptime 与 dmesg 秒数推算）。
  - 1097309.704528 s Qin `1-1.1` 断开（此前为 Android ADB `18d1:4ee7`）。
- **重启后**：
  - 00:06:17 UTC：控制器恢复，`lsusb` 可见内部 VIA hub 与 Redmi；Qin 启动早期短暂出现 `18d1:0fff` fastboot（`can't set config #1, error -71`）、`1782:4d00 Gadget Serial`（`spreadtrum with musb-hdrc`），随后断开。
  - 88.678511 s 起，8 个端口（`usb2-port1..4` 与 `1-1-port1..4`）反复报 `over-current change`；截至 00:10:10 UTC 共 **265** 行，最后一次 burst 在 146–147 s，之后计数不再增加。
  - 96–147 s 间 Qin 与 Redmi 不断断开/重枚举（Redmi 在 89 s 断开一次；Qin 在 98.9 s 以 `18d1:4ee7` 重新枚举；147 s 再次枚举）。
  - 00:08:52 UTC：`adb devices -l` 同时出现 Qin USB（`(no serial number) usb:1-1.1 product:treble_arm64_bvN`）与 Redmi USB。
  - 208.509393 s：`usb 1-1.1: USB disconnect, device number 36`；00:09:26 UTC Qin USB 从 adb 消失。
  - 00:10:10 UTC：`ping 192.168.1.147` 成功，`adb connect 192.168.1.147:5555` 返回 connected；`adb devices -l` 显示 Qin 无线 `192.168.1.147:5555 product:treble_arm64_bvN`。

## 结论：INCONCLUSIVE（机制已观察；具体故障部件未隔离）
- **已证实（OBSERVED）**：重启前 VL805 xHC 出现 `Host System Error`，命令环 abort 超时 `-110`，控制器被内核判定死亡；所有 `usbfs ... -19` 都在 HSE 之后，故不是 adb 请求先触发 HSE。重启 Pi 可恢复控制器；Qin 的无线 ADB 已恢复可用。
- **已证实（OBSERVED）**：重启后在两台 USB 设备接入时出现跨内部 VIA hub 端口与 VL805 USB2 root hub 端口的 over-current change（265 行）及设备反复断开/重枚举；这符合 USB 端口供电/过流条件，而不是纯软件错误。
- **与负载一致（INFERRED）**：内部 hub 描述符 `MaxPower=100mA`，Redmi `bMaxPower=500mA`，Qin 在 fastboot/ADB 同时接入；Pi 4 USB 端口共享供电预算下两台手机（加 hub）接近/超过可用电流。`throttled=0x0` 不能排除 VBUS 端口过流（SoC 欠压标志与 USB 端口限流是不同监测路径）。
- **未隔离（UNKNOWN）**：具体触发点是两台手机合计负载、单根线缆/接口、Pi 电源适配器、还是内部 hub/VL805 硬件或固件退化；没有做替换法，故不写死为单一部件故障。

## 替代解释 / 局限
- 过度枚举/设备号达到 127、`usb_submit_urb -19` 可能是控制器故障前后的伴生现象；目前日志顺序支持先 HSE 后 usbfs 错误。
- 重启后的 over-current burst 也可能是同一电气问题的复发，不能排除 VL805/内部 hub 的硬件退化；需通过单变量物理替换复现。
- 未保存重启前的完整 syslog/journal（重启前 `journalctl --list-boots` 仅有一个 boot，无持久旧日志）；完整 dmesg 已保存为私有文件。
- 无任何证据表明此次故障与 Qin 自编内核或 TWRP 候选有关；Qin 未写入、未重刷、未重启。

## 回退结果
- Pi 已正常重启；VL805 xHCI 控制器重新上线；内部 hub、Redmi 与 Qin 早期 fastboot/ADB 均重新枚举过。
- Qin 保持原系统；无线 ADB 在 192.168.1.147:5555 恢复连接。

## 下一步
1. 刷写任何分区前先检查 Pi `dmesg | grep -c 'over-current change'` 与 `lsusb -t`：一旦有 over-current 或设备反复断开，停止刷写（避免写到一半 USB 控制器死亡）。
2. 最小物理替换验证（需要用户操作）：仅保留 Qin 直连 Pi（先拔 Redmi）、换短而确定良好的数据线、使用足够的 Pi 4 电源（官方 3A 或更高规格）；重启/重插后观察 5 分钟 `dmesg` 是否仍出现 over-current。
3. 若单 Qin 直连仍出现过流，改同时只接一台设备 / 使用带外部供电的 USB hub（注意不要把外部 5V 反向灌入 Pi 端口）或更换 Pi 单独验证。
4. 在 USB 稳定前，继续用无线 ADB `adb -s 192.168.1.147:5555 ...` 做 Qin 只读采集；需要 fastboot/刷写时优先修复物理链路。
5. 若后续 USB 稳定，再回到 P3 的 AVB 约束路径（Plan B vbmeta+recovery 重签需用户明确授权；或用户提供 64ed81bb 私钥）。

## 后续复查（2026-12-20 11:50:55 UTC，只读）
- Pi uptime 11:45；`lsusb -t` 显示 VIA Labs 4 端口 hub 仍以 `Bus 001 Port 001 Dev 002`（`2109:3431`，`hub/4p`）枚举，但 hub 下没有任何下游设备；`lsusb` 仅 root hub + VIA Hub。
- `over-current change` 计数已从开机初段的 265 增至 1215；最后一次计数时间 `42085.952538`，随后 `42104–42112 s` 端口 `1-1-port2` 反复 `Cannot enable. Maybe the USB cable is bad?` / `attempt power cycle` / `unable to enumerate USB device`。本次启动至复查时未在 dmesg 找到新的 `Host System Error` / `HC died` / `Abort failed` 行。
- Qin USB 仍不在线；`adb devices -l` 仅见 Redmi 无线 `10.144.144.11:5555`。
- 结论：hub 自身的枚举/驱动路径在线，但下游端口供电/过流问题持续存在，hub 下游不可视为正常工作；具体坏件仍未隔离。证据：`research/evidence/2026-12-20/e020_usb_hub_status_1150utc.txt`。

## 单 Redmi 复查（2026-12-20 12:13:57–12:15:16 UTC，只读）
- 用户单独插入 Redmi 9T。12:13:57 UTC 首次查询：Hub 下游 Port002 已枚举 `Dev 068`（`18d1:4ee7`，`usbfs`，480M）；但 dmesg `43635–43640 s` 显示端口2插入时多次 `Cannot enable` / `attempt power cycle` / `unable to enumerate USB device`，到 `43644.242` 才成功枚举为 high-speed device 68。
- `over-current change` 当前可检索计数 573（低于 11:50 的 1215；最后过流时间戳仍为 42085.952538，旧行被 dmesg 环形缓冲区覆盖，不是故障改善）。本次开机未出现新的 `Host System Error` / `HC died` / `Abort failed`。
- 12:15:16 UTC 复查：`lsusb -t` 仍为同一 `Dev 068`，dmesg 未新增，Redmi USB ADB online（`usb:1-1.2`）；Qin 无线 `192.168.1.147:5555` 也 online。
- 结论：单 Redmi 条件下最终枚举成功并在约 79 s 复查窗口内保持稳定、无新过流；但插入初期多次失败，仍需更长观察，不能据此判定 Hub 整体健康。下一步应做 Qin-only 对照（及换线/电源隔离）。证据：`research/evidence/2026-12-20/e020_single_redmi_status_1215utc.txt`。

## 单 Redmi 长时复查（2026-12-20 13:31:20 UTC，只读）
- 此时 Pi uptime 13:25（约 48,300 s），距 12:13:44 s 左右的枚举已约 4,656 s（77.6 分钟）。
- `lsusb -t` 仍为 Bus001 Port001 Dev002 VIA Labs Hub -> Port002 Dev068（`18d1:4ee7`，usbfs，480M）；adb 仍见 Redmi USB（`usb:1-1.2`）、Redmi 无线和 Qin 无线 `192.168.1.147:5555` online；Qin ping 1/1 0% loss（127.876 ms）。
- 43644.332821 s 之后 dmesg 无新的 USB 断开/重枚举；最后一行是无关的 `ieee80211 phy0: brcmf_p2p_send_action_frame`（44741.94 s）。`over-current change` 可检索计数 572（12:15 为 573，环缓覆盖旧行），最后时间戳仍为 42085.952538 s；`Host System Error|HC died|Abort failed` 计数 0。
- 结论：单 Redmi 条件下，除了插入初期 43615–43640 s 的重试外，约 77.6 分钟保持同一 Dev068 无新增过流或 xHCI 错误，弱化了“Redmi 负载是 Hub 过流唯一原因”的假设；仍需同口同线 Qin-only 对照。证据：`research/evidence/2026-12-20/e020_single_redmi_soak_1331utc.txt`。

## 单 Qin 同口同线对照（2026-12-20 14:03:55–14:04:17 UTC，只读）
- 用户按要求拔掉 Redmi、在同一 USB 口和同一根线上只插 Qin。
- 14:03:55 UTC：Pi 的 VIA Hub 下无下游设备；`lsusb` 仅 root hub ×2 与 VIA Hub（Dev002）；`adb` 只剩 Redmi 无线与 Qin 无线 `192.168.1.147:5555`。
- Qin 无线侧只读属性：`sys.usb.config=adb`、`sys.usb.state=adb`、`persist.sys.usb.config=adb`、`sys.usb.controller=musb-hdrc.0.auto`、`sys.usb.ffs.ready=1`、`init.svc.adbd=running`（`cat /sys/class/udc/*/state` 无输出，未作解释）。
- Pi dmesg 50235–50303 s 持续出现 `usb 1-1-port2: Cannot enable` / `attempt power cycle` / `unable to enumerate USB device`；其中 50257.534826 s 短暂出现 `usb 1-1.2: new high-speed USB device number 28`，随后继续失败。
- `over-current change` 可检索计数 449（旧行环缓覆盖，最后时间戳仍 42085.952538 s），无新过流；`Host System Error|HC died|Abort failed` 计数 0；Qin ping 1/1，0% loss，171.588 ms。
- 结论：同口同线下单 Redmi 可枚举且稳定 77.6 分钟，单 Qin 停留在端口2重试，故障跟随 Qin 设备/线缆/接口组合，而非 Redmi 负载或 hub 过流；下一步隔离直接插 Pi 端口、换已知良好线、其他 Qin USB 模式。证据：`research/evidence/2026-12-20/e020_single_qin_status_1404utc.txt`。

## Qin 换线复查（2026-12-20 14:11:44 / 14:13:35 UTC，只读）
- 用户换了一根线缆后，14:11:44 UTC 首次查询：Hub 下游 Port002 枚举出 Dev004（`18d1:4ee7`，usbfs，480M）；dmesg 在 50693.708833 s 记录 `new high-speed USB device number 4`，`bcdDevice=4.04`，Product `Spreadtrum Phone`，Manufacturer `Spreadtrum`；此前 50643–50672 s 仍有端口2 `Cannot enable`/`attempt power cycle`/`unable to enumerate` 重试。
- adb 出现 Qin USB `(no serial number) usb:1-1.2 product:treble_arm64_bvN model:Phh_Treble_vanilla`，Redmi/Qin 无线也 online。
- 14:13:35 UTC 复查（sleep 60 后）：仍为同一 Dev004，dmesg 尾部未新增 USB 错误，adb Qin USB 仍 online；uptime 14:07（约 50,820 s）距 50,693.8 s 枚举约 126 s（2.1 分钟）。
- 过流计数 163（旧行环缓覆盖，最后时间戳仍 42085.952538 s）；`Host System Error|HC died|Abort failed` 计数 0；Qin 无线 ping 1/1，0% loss，204.183 ms。
- 结论：换线后 Qin USB 枚举成功并至少稳定约 2.1 分钟，旧线缆/接头路径是此前单 Qin 失败的直接变量，而非 Qin 数据路径或 hub 单独问题；仍需更长 soak 再判 USB 稳定。证据：`research/evidence/2026-12-20/e020_qin_new_cable_status_1413utc.txt`。
