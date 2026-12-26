# NOTES-142 — E-152 UART 调试可行性评估（只读探测，未接硬件）

- 日期: 2026-12-26 09:26–09:30 UTC+0800；设备 Qin2ProSM2001021418（Android 11 GSI + stock 4.4.147 #2），adb root 可用。

## 实测证据
- `/proc/cmdline`：`earlycon=sprd_serial,0x70100000,115200n8 console=ttyS1,115200n8 loglevel=1 ... lcd_id=ID67191 lcd_name=lcd_rm67191_edo_mipi_fhd ... androidboot.serialno=Qin2ProSM2001021418`。
- `/proc/consoles`：`ttyS1 -W- (EC )  249:1` 与 `pstore-1 -W- (E p a)` → ttyS1 是当前启用中的内核 console（写使能）。
- `/dev/ttyS0` → `/sys/devices/platform/soc/soc:ap-apb/70000000.serial`（属 bluetooth 组，BT HCI 用）；`/dev/ttyS1` → `70100000.serial`（调试 UART，earlycon 地址一致）。
- `/sys/kernel/debug/pinctrl/402a0000.pinctrl/pinmux-pins` 存在 `UART_INF0..INF10_SYS_SEL` 等 UART 复用引脚定义（当时多为 UNCLAIMED，属 INF 环路测试引脚，不代表 UART1 主引脚状态）。
- dmesg 周期性出现 `BIT_AP_APB_UART0_EB not 0` … `UART4_EB not 0`（每次 5 行、约 30 s 一次），来源是 APB UART 时钟使能检查，非错误。
- dmesg 无 `sprd_serial` probe 行输出（被 loglevel=1 抑制），但 /proc/consoles 已证明 console 生效。

## 评估结论
1. **软件侧已就绪**：内核 cmdline 的 earlycon/console 都指向 APB UART1（0x70100000），115200 8N1；无需改内核即可拿到 preloader→lk→kernel 的早期启动日志。
2. **只差硬件**：需要 UART1 的 TX/GND 测试点（RX 可选）。SPRD AP UART 为 **1.8V 电平**，必须用 1.8V 兼容 USB-TTL 或加电平转换，禁止 3.3V/5V 直连。
3. **交互 shell 可行**：cmdline 无 getty，可在 root 下手动挂：`setsid sh -i </dev/ttyS1 >/dev/ttyS1 2>&1 &`；或写 `echo test > /dev/ttyS1` 验证 TX。
4. **kgdb 需自建内核**：需 CONFIG_KGDB/KGDB_SERIAL_CONSOLE + `kgdboc=ttyS1,115200 kgdbwait`，属专门实验（recovery 分区承载自研内核，boot 不动）。
5. **替代日志**：pstore-1 console 已启用（panic/reboot 日志），可作为无 UART 时的启动取证手段。

## 待用户硬件动作
- 拆后盖寻找 UART1 TX/RX/GND 测试点（常在 SoC 附近/屏蔽罩边），万用表确认 GND 与 1.8V；先只接 TX+GND 收日志，确认后再接 RX。
- 提供 USB-TTL（1.8V 兼容）型号或照片；我给出接线与验证命令（`echo UART1_TEST > /dev/ttyS1`）。
