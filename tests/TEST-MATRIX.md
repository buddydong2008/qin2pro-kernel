# TEST-MATRIX.md — 测试矩阵

状态：PASS / FAIL / INCONCLUSIVE / NOT_TESTED / BLOCKED。首次建立 2026-12-19；2026-12-19 E-007 更新构建/静态项；2026-12-19 E-008 更新 DTS/DTBO、FTS V3 构建、unsigned boot.img 静态项；2026-12-19 E-009 更新 AW87339 主驱动构建/静态与设备 sysfs 观测；2026-12-19 E-010 更新 AW87339 主/副驱动与 board hook 反汇编还原构建；2026-12-19 E-011 更新 stock 12117/251 函数级指令等价对照（静态，仍无实机写/启动授权）；2026-12-19 E-012 更新 P3 候选 boot 静态封装（仅静态，未刷写/未启动）；2026-12-19 E-013 更新补丁 clean replay 与确定性构建（构建/静态，runtime NOT_TESTED）；2026-12-19 E-014 更新跨 O build-id 单变量实验；2026-12-19 E-015 更新 boot header id 静态重算（未刷写/未启动）；2026-12-19 E-016 更新设备 built-in 符号 oracle 与 FTS/AW87339/SPIDEV 缺口（静态，runtime NOT_TESTED）；2026-12-19 E-017 更新 AW87339 链式固件回调构建/静态验证（runtime NOT_TESTED）；2026-12-20 E-018 更新 recovery-only 签名/AVB 恢复链阻塞（静态，未写设备/未重启）；2026-12-20 E-019 更新 TWRP 设备树与 ConfigFS USB 静态候选；E-020 更新 Pi VL805/供电诊断；E-021 更新 Windows ADB 空序列号根因、scheme B 签名 recovery+vbmeta 静态候选与 DHTB trailer（静态/运行时主机侧，未写设备/未重启/未进 fastboot）；2026-12-21 E-022 更新 FTS V2_2 血统构建/反汇编对比（E-008 V3 选型被取代，runtime NOT_TESTED）；2026-12-21 E-023 静态定位 V2_2 缺失 8 个 FTS 符号的来源（未构建补齐/未运行）；2026-12-21 E-024 仅开启 FTS_AUTO_LIC_UPGRADE_EN 单变量构建（补 1 符号仍缺 7、反汇编非全等、runtime NOT_TESTED）。

| 项 | 判据 | 状态 |
|---|---|---|
| 原厂对照启动 | 原厂 boot 冷启动到 Android 且 adb/串口可取证 | NOT_TESTED |
| 候选 A 可重复构建 | 固定工具链 + O= 独立目录产出 Image/DTB/模块，哈希记录 | PASS（构建/静态；E-007 Image+2 模块 + E-008 Qin DTB/DTBO、bringup Image+2 模块、unsigned boot.img；启动 NOT_TESTED） |
| GCC 4.9 离线构建（Image+2 模块） | exit 0、0 warning、release=4.4.147、vermagic 匹配 | PASS（仅构建；启动 NOT_TESTED） |
| 补丁系列 clean replay（E-013） | clean baseline 0001+0002+0003(LF-only) 全部 clean apply，T3=T2，config/符号不变 | PASS（E-013：2,111 行 LF 0003 sha `94c7e137…`；四次构建 RC=0、0 warning/error；config 3314/1194 sha `2758461e…` 与 E-010 同；C-050/H-024） |
| 构建确定性（E-013） | 固定 env/固定 O 路径两次清洁构建逐字节一致；跨 O 路径记录差异 | PASS（同 O 路径：Image 17,304,800 B sha `d32d0096…`、Image.gz `e189e293…`、vmlinux `5c22b4d6…` 两轮全同）；跨 O 路径仅 20 B GNU build-id note 差异（.text/.rodata/.data 同） ⇒ 不声称跨路径逐字节一致 |
| 跨 O build-id 单变量（E-014） | 仅 make 命令行 `LDFLAGS_BUILD_ID=`，两个全新 O 目录 Image/Image.gz 逐字节一致，readelf Build ID 行 0，strip-debug 后 vmlinux/模块一致 | PASS（构建/静态；Image 17,304,800 B sha `46e4ddbd…`、Image.gz 6,998,063 B sha `4dd463a0…`；vmlinux/模块未 strip 仍因 DWARF O 路径不同；C-051/H-025） |
| GCC 11.4 构建对照 | 同树同配置可构建 | FAIL（-Werror=array-bounds/stringop-overflow；归因工具链过新，未采用） |
| Image 静态核验 | arm64 magic、version、IKCONFIG 与 build .config 一致 | PASS（E-007 及 E-008：magic ARMd@0x38、release 4.4.147、嵌入 config 与 .config 相同、0 warning） |
| Qin native DTB 语义对照 | 与设备 dev_dtb.fdt real_diffs=0（忽略 phandle 编号） | PASS（E-008：653 nodes/467 phandles/3421 props/real_diffs=0；4 phandle-only；C-037） |
| Qin overlay DTBO 语义对照 | 与设备 dev_dtbo.fdt real_diffs=0 | PASS（E-008：32 nodes/5 phandles/84 props/real_diffs=0；runtime 差异为 bootloader 动态数据；C-038） |
| FTS V3 bringup 配置构建 | 关闭 adaptive、ZTE_TOUCHSCREEN+FTS_V3+firmware_default；V3-only 符号出现 | PASS（静态/构建；E-008：exit 0、0 warning、fts_crc16_calc_host/fts_ft8006p_* 有、ats_probe 无；但 E-016 完整符号集与设备不一致：device 82/candidate 155/common 56/missing 26/extra 99，H-010 降级 INCONCLUSIVE/PARTIAL；**E-022：V3 选型被 V2_2 取代，H-010 的 V3 血统部分 SUPERSEDED**；C-039/C-054/C-069） |
| FTS V2_2 血统构建/静态对照（E-022） | V2_2 配置构建成功；设备/stock 82 个 fts_* 符号核心命名属 V2_2；关键函数反汇编与 stock 对照；记录 8 个缺失符号 | PASS（构建/静态：clean 0001..0004 + `qin2pro_fts_v22_defconfig`，GCC 4.9 0 warning，Image `ce276591…`；V2_2 149 fts_*，缺 8/多 75；`fts_i2c_read_reg` 54/54 助记符相同，其余函数非全等；运行时 NOT_TESTED；C-069/C-070/H-034） |
| 设备 built-in 符号 oracle 与候选覆盖（E-016） | stock 12117 nm == 设备 built-in kallsyms 文本符号集合；候选缺失可分类；关键子系统符号/源码交叉核对 | PASS（静态 oracle：双向差集 0；候选 E-010 缺 220/多 3,056，clone-suffix 20 + base-absent 200；FTS 26、MIR3DA 56、STK 65、SPIDEV 12、IR 9、F2FS 6、NSA 4、HEADSET 4、I2C 4、AW87339 3、VMA 2、未分类 9）；功能等价 INCONCLUSIVE（仅名字集合/启发式，未运行；C-053..C-056） |
| unsigned boot.img 静态封装 | 模板 header v1/page 2048/1648；仅 kernel_size 变；载荷一致；无 AVB footer | PASS（静态；E-008：36,700,160 B sha 20a3b350…；stock id 保留，AVB 签名/启动 NOT_TESTED；C-040） |
| P3 候选 boot.img（当前 boot 模板 + E-010 Image） | 保留当前 ramdisk/recovery_dtbo，仅替换 kernel、重算 v1 偏移并去除 AVB footer；静态解析自洽；header id 按 AOSP mkbootimg 公式重算 | PASS（静态；E-015 当前候选：36,700,160 B sha `6946c6ef…`，header id stored=calculated `641aa9fb…`，相对 E-012 `109eb4b1…` 仅 20 B 不同；kernel `a9e0c502…`，ramdisk `05a40aad…`/dtbo `67523e7b…` 保持；C-049/C-052/H-023 静态，运行时 OPEN） |
| aw87339 音频 PA 主驱动 | 源码/符号/DT 节点匹配并可编译 | PASS（构建/静态；E-009：MTK 4.14 v1.3.2 候选入树，GCC 4.9 0 warning，Image 5da4d8bc…，主驱动符号全套；设备 5-0059 已绑定 aw87339_pa；运行时/固件 NOT_TESTED；C-041/C-042） |
| aw87339 副驱动/board hook（静态重建） | 按 stock 反汇编还原 receiver 与 board hook，构建符号齐全且配置不漂移 | PASS（构建/静态；E-010：Image 17,304,800 B sha `a9e0c502…`，0 warning；receiver 5 函数/双 ready flag/双 initcall/hook 符号存在；config 与 E-009 一致；C-044/C-045） |
| stock 12117/251 AW87339+hook 反汇编对照 | 三区间指令级语义等价，默认表/关键字符串一致 | PASS（静态；E-011：main 1773/receiver 1757/hook 699 条，归一化差异 0；默认表 sha `49e77ed8…`；C-047/H-022） |
| AW87339 链式固件回调（E-017） | 恢复 stock 的 rcvspk/abrcv/drcv 三回调与固件名路径，build 0 warning，符号齐全 | PASS（构建/静态；E-017：clean replay 0001..0004，Image 17,304,800 B sha `a0310ac0…`、Image.gz `d2281861…`；8 个 aw87339_*_cfg_loaded 符号+4 固件名；C-057/C-058/H-028；runtime NOT_TESTED） |
| aw87339 音频运行时（P4） | 实机 probe/GPIO/I2C/固件加载/扬声器与听筒实际通路 | NOT_TESTED（E-017 已恢复 0002 的 aw87339_abrcv/drcv/rcvspk_cfg_loaded 回调并构建；仍无实机运行；H-021 runtime OPEN） |
| 原厂/设备/实验 IKCONFIG 对照 | 三处配置文本一致 | PASS（E-007：PAC 251、国际版 12117、设备 /proc/config.gz 文本 sha `d5cd8a5c…` 一致；gzip `aaec4b21…`） |
| 自编内核启动（P3） | 自编译 Image + 当前 ramdisk/DTB 启动，dmesg/ADB 可取 | NOT_TESTED（E-015 候选已备，E-012 为前身；恢复链与用户授权未确认，见 handoff/P3-REQUEST.md） |
| 存储/分区/USB/ADB | 挂载、读写、ADB 重连 | NOT_TESTED |
| 显示/背光/触摸/按键 | 实际输出、坐标、重复输入 | NOT_TESTED |
| Wi-Fi/蓝牙/音频/传感器/基带/摄像头 | 实际数据通路 | NOT_TESTED |
| 休眠/唤醒/温控稳定性 | 多轮真实 suspend/resume | NOT_TESTED |
| recovery-only 签名/AVB 恢复链（E-018） | 仅写 recovery 且现 vbmeta 不变时，recovery 需匹配 recovery chain 公钥 64ed81bb…；否则需用户选择 vbmeta+recovery 重签或 trustos dis_avb | BLOCKED（sign.pem = AOSP testkey_rsa4096，仅匹配顶层 vbmeta 7728e30f…，不匹配 recovery chain 64ed81bb…；未找到对应私钥；dis_avb 工具链就绪未实机验证；未写设备/未重启；C-059/C-060/H-029） |

| TWRP 设备树溯源（E-019） | 当前 recovery kernel/dtbo/fstab 与公开 Qin/qin2pro 树匹配，文本 overlay 可组装 | PASS（静态；kernel/dtbo 逐字节相同、fstab 仅 CRLF/空白差异；C-062） |
| TWRP ConfigFS USB 修复（E-019/E-021） | 新 init 创建 configfs gadget/ffs.adb，ffs.ready 后绑定 UDC `musb-hdrc.0.auto`；init 自带 serialnumber `qin2pro`；候选静态解包一致并完成 AVB 签名 | PASS（静态候选：unsigned `dd55fa68…` → signed recovery `80a13671…` + new vbmeta `b8e0bf43…`，C-066/C-067）；NOT_TESTED（实机 USB/ADB、bootloader 接受性、写入恢复链；C-063/H-030/H-033） |

| Windows ADB 空 USB 序列号（E-021） | MTP/ADB interface PnP 正常但 adb 为空；gadget serialnumber 为空；写入非空 serialnumber 后 Windows 弹授权并上线 | PASS（运行时根因 CONFIRMED：trace `cannot get serial number... (87)`→cleanup；serialnumber 1 B→写 `ro.serialno` 后 20 B 并上线；Linux adb 容忍显示 `(no serial number)`；重启后持久性 NOT_TESTED；C-065/H-032） |
| scheme B 签名 recovery+vbmeta（E-021） | sign.pem 签 E-019 recovery；vbmeta 仅 recovery chain 公钥变化、其余 10 descriptor 不变、flags=2/rollback=0/重建 DHTB；verify_image + 链校验通过 | PASS（静态：signed recovery 41,943,040 B sha `80a13671…`；vbmeta 1,048,576 B sha `b8e0bf43…`；11/11 chain descriptor 匹配，verify RC=0；DHTB hash `9f1bd24b…`；C-067/C-068/H-033）；NOT_TESTED（展讯 bootloader 接受性、写 vbmeta 对 boot 实际影响、实机写入恢复链；boot 不写） |
| FTS V2_2 缺失 8 符号来源定位（E-023） | 8 个符号逐一归因且可复现；对照 stock/V2_2/V3 函数大小与调用图；记录限制 | PASS（静态来源定位：`fts_lic_upgrade` 被 `FTS_AUTO_LIC_UPGRADE_EN=0` 编译掉；5 个 `fts_ft8006p_*` 为 V2_2 不存在的 FT8006P 支持；`fts_crc16_calc_host` 与 V2_2 static ECC helper 同族仅 INFERRED；`fts_resume_work` 为不同 GPIO 复位实现；stock get_hlic_ver 44/44 指令、归一化 42 同，仅 #2/#3 交换；未改源码/未构建补齐/未运行；C-072/C-073/H-035） |
| FTS V2_2 缺失 8 符号补齐（E-024） | 仅开启 `FTS_AUTO_LIC_UPGRADE_EN=1`（补丁 0005）单变量构建；`fts_*` 符号差异/缺 8→7；`fts_lic_upgrade` 反汇编对照 stock；记录非等价边界 | PASS（构建/静态符号：clean 0001..0005 + `qin2pro_fts_v22_defconfig`，GCC 4.9 0 warning/0 error，config 同 E-022；`fts_*` 149→150 仅新增 `fts_lic_upgrade`，缺 8→7/多 75；stock vs E-024 202/215 ins、助记符 68、归一化 58（loose 59），非等价；runtime NOT_TESTED；C-074/H-036） |
| FTS V2_2 FT8006P + CRC 符号补齐（E-025） | clean 0001..0006 构建；`fts_*` 150→156 新增 6 符号；设备缺失 7→1；6 函数反汇编对照 stock；记录 pramboot 数据差与非等价边界 | PASS（构建/静态符号：0 warning/0 error，config 同 E-024；`fts_*` 156，缺 1=`fts_resume_work`/多 75；5 函数指令数/助记符同 stock 但 normalized 28–115/117，`upgrade_mode` 679/696 ins、mnemonic 93、normalized 23，非等价；pramboot 3682 vs 3576 B 未对齐；runtime/触摸/升级 NOT_TESTED；C-075/H-037） |
风险：在恢复链确认且用户明确授权前，不进行任何实机写操作（见 AGENTS.md §0/§3）。
