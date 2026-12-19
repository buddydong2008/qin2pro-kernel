# HYPOTHESES.md — 待验证假设（优先级 / 反证条件）

| ID | 假设 | 优先级 | 验证方法 | 反证条件 | 状态 |
|---|---|---|---|---|---|
| H-001 | 原厂 Qin 2 Pro 内核（4.4.147）与候选 A（Hadenix ZTE SharkL3 4.4.147）共享 Unisoc 4.4.147 BSP 主体，差异集中在板级 DTS/defconfig/驱动补丁 | 高 | 设备 config/符号/DT vs 候选 A | 关键符号/驱动接口不兼容或版本子级不同 | **OPEN→E-003 支持**（config 对称差 29；DSI 188/206、ADF 86/217、fan54015 26/42、focaltech 75/239 命中）；构建/启动未验证 |
| H-002 | PAC v1.1.8 内容为 Qin 2 Pro Android 9 原厂发布构建；能否在本机 eMMC 现网分区下整包刷写待验证 | 高 | 解包 build.prop/AVB/vbmeta/DTB/DTBO 比对；再验证 ResearchDownload eMMC/重分区行为 | 指纹/产品不符或含 GSI/Magisk；eMMC 工具行为不可用 | **内容 CONFIRMED（C-023，build 251 user/release-keys，三层指纹一致，vbmeta 与设备 vbmeta_bak 相同）；整包适配 OPEN（C-026）**：现网 system 3GB/logo 3MB vs XML 4GB/20MB；FDL2 含 eMMC 字符串但工具行为 UNKNOWN（C-025）；E-006 静态：包内工具 INI `Repartition=1`/`EraseAll=0`、exe 有重分区/IMEI 警告字串与 EMMC/CheckEmmcPartition 字串（C-033），运行仍 UNKNOWN |
| H-003 | 历史 `.dbg/qin*` 设备（qin2pro-1418，Android 11 GSI + Magisk 22）即本项目 Qin 2 Pro，已解锁 BL | 中 | 实机 getprop/ro.boot/cmdline | 型号或状态不符 | **CONFIRMED（当前状态）**：实机在线为 GSI Android 11 + Magisk 22 + unlocked/orange（C-012）；是否同一物理机无独立证据 |
| H-004 | boot 分区 36700160 B、recovery 41943040 B，boot header v1、pagesize 2048、base 0、kernel_offset 0x8000、ramdisk_offset 0x05400000、tags 0x100 | 中 | 实机分区表 + 镜像解析 | 大小/字段不符 | **CONFIRMED**（C-012/C-013：raw/small/boot 解析与 sizes.txt 一致） |
| H-005 | 触摸为 FocalTech fts（i2c-3 @0x38，节点 .../3-0038/fts_*） | 中 | sysfs/input/dmesg | 其他 IC/总线/地址 | **CONFIRMED**：driver fts_ts，0x38，input0 fts_ts（C-016） |
| H-006 | 原厂内核 config 可通过 /proc/config.gz 或 boot 内 IKCONFIG 恢复 | 中 | 实机检查 | 两者皆无 | **CONFIRMED**：/proc/config.gz 可读（3296 键，sha d5cd8a5c...，C-015） |
| H-007 | 候选 A 树可离线构建出 aarch64 Image（工具链 GCC 4.9/Clang 9.0.3） | 中 | P2 隔离构建 | 构建失败根因无法解释 | **CONFIRMED（仅构建；E-007）**：LineageOS AOSP GCC 4.9.x 20150123 预编译工具链成功产出 ARM64 Image 17,080,928 B sha `0f83a898…` + 2 个 in-tree 模块，0 warning；Ubuntu GCC 11.4 因 `-Werror=array-bounds/stringop-overflow` 失败；启动/ABI/硬件未验证 |
| H-008 | KevinXu07 4.14.199 的硬件名可指示 Qin 硬件 | 中 | 设备 DTB 对照 | DT compatible 不符 | **部分 CONFIRMED**：focaltech,fts、fan54015、RM67191 576×1440 吻合；kx 的 `sprd,generic-mipi-panel` 与 `SC2703` 与设备（sprd,dsi-controller+panel-drivers、SC2721）不符，不采用 kx 配置 |
| H-009 | aw87339 音频 PA 驱动可从其他 SPRD 4.4/4.9 内核树取得（Hadenix 缺失） | 中 | Sourcegraph/GitHub 检索 +`awinic,aw87339_pa` / aw87339_* 符号 | 无公开源码 ⇒ 需从二进制逆向/自研 | OPEN |
| H-010 | 设备 fts_ts 与 Hadenix focaltech_touch_V2_2 或 v3 同一实现；其一可编译后与设备符号/行为一致 | 高 | 差异符号、固件版本（FT5x46 bin）、反汇编 | 两者皆不匹配 ⇒ 需原厂驱动 | OPEN（E-007 注：Hadenix 另有 `adaptive-ts/vendors/ats_focaltech.c`（FT5x46、focaltech_addrs 0x38），但设备无 ats_* 符号、输入名 fts_ts；仍须用符号/固件/反汇编区分 FTS_V2_2/V3 与 adaptive vendor 实现） |
| H-011 | 以设备 config 为目标、在 Hadenix 树上做最小适配（触摸映射、去除 ZTE 专属项、选设备 DTB）可离线编译出可打包内核 | 高 | P2 隔离构建 | 编译失败且根因指向 BSP 不兼容 | **部分支持（仅构建输入层面；E-007，OPEN）**：以原厂 config 拷贝构建，olddefconfig 唯一 enabled 增量 `CONFIG_SECURITY_SELINUX_POLICYPROC=y`，Image+2 模块成功、0 warning；触摸映射/去除 ZTE 项/设备 DTS/DTBO/boot 打包均未完成，启动 NOT_TESTED |
| H-012 | 设备运行内核（#2 Nov 7 2020）比 PAC 内核（#1 Nov 6 2020）更接近原厂 Android 9 | 低 | 比对原厂固件 | 原厂版本与 PAC 一致 | **内容层面：PAC 为原厂构建 251（2020-11-06，C-023）；#2（2020-11-07）与设备 vendor build 12117 的来源关系 UNKNOWN** |
| H-013 | ResearchDownload 可在本机 eMMC 上按 PAC XML 重分区到 system 4GB/logo 20MB 并保留/备份 NV | 高 | 版本匹配工具离线配置/文档/日志验证；实机前不建议写 | 工具拒绝 eMMC 或无法重分区/覆盖 NV 无备份 | **UNKNOWN（E-006 静态线索增加）**：FDL2 含 eMMC 字符串，XML 有 NAND 标签与 NVBackup 块（C-025/C-026）；国际版 XML 的 IMEI BackupFlag 同样 use=0；国际版 ZIP 内 INI `Repartition=1`/`EraseAll=0`/`[NV] SaveToLocalFlag=0`，exe/BMPlatform9.dll 有 EMMC/`CheckEmmcPartition`/`Repartition`/`EraseFlash` 字串（C-033）；未运行工具；eMMC 重分区/NV 保留仍 UNKNOWN |
| H-014 | 用户提供的 q2p 国际版 zip 是 s9863a1h10 的完整生产签名 Android 9 固件（build 12117，SPRD/s9863a1h10_Natv，2020-03-23），与当前设备 vendor/product、dtb/dtbo/vbmeta、l_modem 同代际 | 高 | 三层 build.prop、AVB 校验、分区尺寸、与设备哈希/展树比对 | 含 GSI/Magisk/root、指纹不一致、分区结构不符或镜像自校验失败 | **CONFIRMED（内容与设备匹配；E-005）**：三层指纹一致、user/release-keys、AVB 自校验通过、dtb/dtbo/vbmeta/l_modem 与设备逐字节相同、vendor/product 内容相同（vendor 仅用户改动）；“DuoQin 官方国际版”来源 UNKNOWN；详见 NOTES-005/C-027/C-028；E-006：11/11 chain 公钥与子镜像匹配（C-032），但 full-chain 在 l_modem digest 失败（C-030/C-031），OEM 根 UNKNOWN |
| H-015 | q2p 国际版包可补齐国内 PAC（build 251）缺少的 build 12117 stock boot/recovery/system/工具，且不改变 build 251 的原厂身份 | 高 | 逐组件身份/哈希/内容与设备对照 | 镜像不是 12117、组件缺失、或与设备分区/内容不符 | **CONFIRMED（静态材料层面；E-005）**：补齐 12117 stock boot/recovery（kernel 9b3e411b…）、3GB system、vendor/product、dtb/dtbo/vbmeta、ResearchDownload R23.19.3301+XML；不能补 251 组件/逐机 NV/官方来源证明；能否直刷仍是 H-013/C-026 UNKNOWN |
| H-016 | 用户听说的“IMEI 无法识别”bug 由全量刷写该国际版时 NV/IMEI 未备份/未恢复导致 | 中 | ResearchDownload 文档/配置/受控实验；设备 NV 备份恢复演练 | 工具可靠备份恢复 NV，或 use=0 不导致 NV 丢失；或 bug 由其它原因造成 | **OPEN（静态风险增强，未验证）**：两版 XML 均 IMEI BackupFlag use=0、校准 use=1；包内无逐机 l_fixnv/runtimenv；通用 VSIM NV 不能替代设备唯一 IMEI；E-006：国际版 INI `Repartition=1`/`EraseAll=0`/`SaveToLocalFlag=0`，exe 明确警告未备份 IMEI 将被擦除（C-033）；但未运行工具、未反汇编调用路径、未刷写、未复现，因果仍 UNKNOWN；见 C-029/C-033 |

## 已否证 / 降级
- 「nos1609/qin2pro_devicetree_recovery 是 Qin 设备树」→ 否证（C-006）。
- 「PAC v1.1.8 为第三方非原厂内容」→ 否证（C-014 改为 REFUTED as stated；C-023 证实为原厂构建 251）。「PAC 可整包直刷」仍为 UNKNOWN（C-026，未验证，不等于否证）。
- 「Hadenix adaptive-ts 驱动 = Qin 触摸」→ 否证（C-016：设备无 ats_* 符号，实际 fts_ts）。
- 「Hadenix rm67191 面板 dtsi 可直接用于 Qin」→ 否证（C-018：分辨率/时序/初始化序列不同）。
- 「KevinXu07 BoardConfig 的 mali-g8mp2 GPU」→ 不采用（C-005 注）。
- 「q2p 国际版包是第三方 GSI/Magisk 包」→ 现有静态扫描未见 GSI/Magisk/su 文件名，且三层为 build 12117 user/release-keys；但“DuoQin 官方国际版”仍未证明（C-027，E-005）。
- 「l_modem 的 AVB hash 不匹配可证明国际版被篡改 / 就是 IMEI bug 原因」→ 不成立为结论：国内 PAC 与现机备份同样不匹配，原因是 UNKNOWN（C-030）。
- 「AVB 子镜像公钥与顶层 chain descriptor 不一致」→ 否证：两包 11/11 `key_match=true`（C-032），但完整链在 l_modem 中止（C-030/C-031）。
- 「XML 的 NAND 标签足以否定工具支持 eMMC」→ 不采用为否定结论：BMPlatform9.dll 含 `CheckEmmcPartition`/`ExecNandInit`/`EraseFlash*` 等字串，但 eMMC 运行行为未验证（C-025/C-033）。
- 「ResearchDownload 静态警告字串证明该包一定擦除 IMEI」→ 不成立为已证结论：字串证明风险提示存在，未反汇编到调用路径、未运行工具、未刷写（C-033；H-016 仍 OPEN）。
