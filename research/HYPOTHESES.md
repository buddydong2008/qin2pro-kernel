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
| H-009 | aw87339 音频 PA 驱动可从其他 SPRD 4.4/4.9 内核树取得（Hadenix 缺失） | 中 | Sourcegraph/GitHub 检索 +`awinic,aw87339_pa` / aw87339_* 符号 | 无公开源码 ⇒ 需从二进制逆向/自研 | **OPEN（E-009 部分）**：未找到 SPRD 专用 aw87339 源，但找到 MTK 4.14 AWINIC v1.3.2 同函数族主驱动候选，4.4.147 构建通过（C-041）；设备副驱动 `aw87339_pa_receiver` 与 SPRD board hook 公开源 0 命中（C-043/H-020/H-021）；主驱动运行时/固件加载 NOT_TESTED |
| H-010 | 设备 fts_ts 与 Hadenix focaltech_touch_V2_2 或 v3 同一实现；其一可编译后与设备符号/行为一致 | 高 | 差异符号、固件版本（FT5x46 bin）、反汇编 | 两者皆不匹配 ⇒ 需原厂驱动 | **E-016 降级：INCONCLUSIVE / PARTIAL（原“CONFIRMED V3”仅保留 V3 特征子集）**：设备/候选共有 V3-only 符号 `fts_crc16_calc_host`、`fts_ft8006p_*`，但完整 FTS 文本符号集不匹配：device 82 / candidate 155 / common 56 / missing 26 / extra 99（C-054）。缺失含 `fts_ts_interrupt`、`fts_i2c_*`、`fts_gesture_*`、`fts_fwupg_*`；候选代码为 `fts_irq_handler` 等命名，V2_2 才用 `fts_ts_interrupt`/`fts_i2c_read`，说明 stock 为含 FT8006P 代码的更老/不同厂商实现；仅开 `FTS_GESTURE_EN` 不足；运行时未测，见 NOTES-016/C-039/C-054；**E-022 修订：设备属 V2_2 血统（C-069），V3 选型 SUPERSEDED，V2_2 构建仍缺 8 符号（C-070）** |
| H-011 | 以设备 config 为目标、在 Hadenix 树上做最小适配（触摸映射、去除 ZTE 专属项、选设备 DTB）可离线编译出可打包内核 | 高 | P2 隔离构建 | 编译失败且根因指向 BSP 不兼容 | **部分支持（构建/静态；E-007/E-008，OPEN）**：E-007 以原厂 config 拷贝构建 Image+2 模块成功、0 warning；E-008 已补 Qin DTS/DTBO 语义 0 diff、FTS V3 配置构建（Image 04d68891…、0 warning）与 unsigned boot.img 静态封装（20a3b350…）；触摸运行时/启动/AVB 签名 NOT_TESTED |
| H-012 | 设备运行内核（#2 Nov 7 2020）比 PAC 内核（#1 Nov 6 2020）更接近原厂 Android 9 | 低 | 比对原厂固件 | 原厂版本与 PAC 一致 | **内容层面：PAC 为原厂构建 251（2020-11-06，C-023）；#2（2020-11-07）与设备 vendor build 12117 的来源关系 UNKNOWN** |
| H-013 | ResearchDownload 可在本机 eMMC 上按 PAC XML 重分区到 system 4GB/logo 20MB 并保留/备份 NV | 高 | 版本匹配工具离线配置/文档/日志验证；实机前不建议写 | 工具拒绝 eMMC 或无法重分区/覆盖 NV 无备份 | **UNKNOWN（E-006 静态线索增加）**：FDL2 含 eMMC 字符串，XML 有 NAND 标签与 NVBackup 块（C-025/C-026）；国际版 XML 的 IMEI BackupFlag 同样 use=0；国际版 ZIP 内 INI `Repartition=1`/`EraseAll=0`/`[NV] SaveToLocalFlag=0`，exe/BMPlatform9.dll 有 EMMC/`CheckEmmcPartition`/`Repartition`/`EraseFlash` 字串（C-033）；未运行工具；eMMC 重分区/NV 保留仍 UNKNOWN |
| H-014 | 用户提供的 q2p 国际版 zip 是 s9863a1h10 的完整生产签名 Android 9 固件（build 12117，SPRD/s9863a1h10_Natv，2020-03-23），与当前设备 vendor/product、dtb/dtbo/vbmeta、l_modem 同代际 | 高 | 三层 build.prop、AVB 校验、分区尺寸、与设备哈希/展树比对 | 含 GSI/Magisk/root、指纹不一致、分区结构不符或镜像自校验失败 | **CONFIRMED（内容与设备匹配；E-005）**：三层指纹一致、user/release-keys、AVB 自校验通过、dtb/dtbo/vbmeta/l_modem 与设备逐字节相同、vendor/product 内容相同（vendor 仅用户改动）；“DuoQin 官方国际版”来源 UNKNOWN；详见 NOTES-005/C-027/C-028；E-006：11/11 chain 公钥与子镜像匹配（C-032），但 full-chain 在 l_modem digest 失败（C-030/C-031），OEM 根 UNKNOWN |
| H-015 | q2p 国际版包可补齐国内 PAC（build 251）缺少的 build 12117 stock boot/recovery/system/工具，且不改变 build 251 的原厂身份 | 高 | 逐组件身份/哈希/内容与设备对照 | 镜像不是 12117、组件缺失、或与设备分区/内容不符 | **CONFIRMED（静态材料层面；E-005）**：补齐 12117 stock boot/recovery（kernel 9b3e411b…）、3GB system、vendor/product、dtb/dtbo/vbmeta、ResearchDownload R23.19.3301+XML；不能补 251 组件/逐机 NV/官方来源证明；能否直刷仍是 H-013/C-026 UNKNOWN |
| H-016 | 用户听说的“IMEI 无法识别”bug 由全量刷写该国际版时 NV/IMEI 未备份/未恢复导致 | 中 | ResearchDownload 文档/配置/受控实验；设备 NV 备份恢复演练 | 工具可靠备份恢复 NV，或 use=0 不导致 NV 丢失；或 bug 由其它原因造成 | **OPEN（静态风险增强，未验证）**：两版 XML 均 IMEI BackupFlag use=0、校准 use=1；包内无逐机 l_fixnv/runtimenv；通用 VSIM NV 不能替代设备唯一 IMEI；E-006：国际版 INI `Repartition=1`/`EraseAll=0`/`SaveToLocalFlag=0`，exe 明确警告未备份 IMEI 将被擦除（C-033）；但未运行工具、未反汇编调用路径、未刷写、未复现，因果仍 UNKNOWN；见 C-029/C-033 |
| H-017 | 设备 base DTB 与 DTBO overlay 可由 Hadenix 4.4.147 树经 Qin 板级 DTS/overlay 精确重建 | 高 | FDT 语义差分（忽略 phandle 数值重编号）对比设备 dev_dtb/dev_dtbo | real_diffs>0 或节点/属性缺失 | **CONFIRMED（静态，E-008）**：native nodes 653/653、phandles 467/467、props 3421、real_diffs=0（4 phandle-only）；overlay nodes 32/32、props 84、real_diffs=0；runtime merged 差异仅为 bootloader 动态数据（7 个 scproc 子节点、bootargs/initrd、memory/scproc reg）；见 C-037/C-038 |
| H-018 | Qin bringup defconfig（关闭 adaptive、ZTE_TOUCHSCREEN=y、FTS_V3=y、TS_FIRMWARE=firmware_default）可编译出与设备 V3 符号一致且不含 adaptive 的触摸实现 | 高 | 云端 GCC 4.9 构建 + vmlinux 符号检查 + Image 静态核验 | 构建失败、缺 V3-only 符号或 `ats_probe` 出现 | **PARTIAL（E-016 修订）**：E-008 构建 exit 0、0 warning、V3-only 特征符号存在、`ats_probe` 未命中；“与设备完整符号集一致”不成立（缺 26/多 99，C-054）；运行时 probe/IRQ/坐标未测；见 C-039/C-054；**E-022：V3 选型 SUPERSEDED，当前 bringup 配置应改为 qin2pro_fts_v22_defconfig（C-069/C-070）** |
| H-019 | MTK 4.14 公开 AW87339 v1.3.2 主驱动候选在 Hadenix 4.4.147 树上可编译且与设备主驱动 `aw87339_pa` 符号/属性匹配 | 高 | 候选入树 GCC 4.9 构建 + vmlinux 符号 + 设备 sysfs 对照 | 编译失败、符号/属性不匹配或缺失关键 probe 行为 | **CONFIRMED（构建/静态，E-009）**：`qin2pro_aw87339_defconfig` 构建 exit 0、0 warning，Image `5da4d8bc…`，符号含主驱动全套；设备 5-0059 绑定 `aw87339_pa` 且 sysfs 属性一致（C-041/C-042）；未运行/未验证 probe/音频/固件加载 |
| H-020 | 设备 `aw87339_pa_receiver`（i2c 5-0058）与 SPRD board hook（`board_ext_hook`/`select_mode`/`hook_spk_aw87xx` 及 `[ASoC:BOARD]` 日志）可由 stock 内核反汇编/二进制补齐或公开 SPRD 源码取得 | 高 | 反汇编 stock `board_ext_hook`/`hook_spk_aw87xx`/`aw87339_*_receiver` 调用点；检索精确字符串/符号 | 反汇编证明无独立调用或公开源找到完整实现 | **CONFIRMED（静态反汇编/构建；E-010）**：stock 251 反汇编还原 receiver 独立实例、main/receiver ready flag（`0x11439f4`/`0x1143a18`）、hook 直接调用 AW87339 与 GPIO fallback；按此重写后 E-010 构建 0 warning，双驱动/双 initcall/hook 符号齐全（C-044/C-045）；12117 已函数级静态等价（E-011，H-022）；运行时 NOT_TESTED |
| H-021 | 缺少 aw87339 主/副驱动及 board hook 是当前自编内核恢复音频的缺口；仅补主驱动不足以恢复扬声器/听筒路径 | 高 | 对比 stock 与自编构建的 vmlinux 符号/调用图；P4 实机音频测试 | 自编主驱动已足够或音频由其它路径承担 | **部分支持（静态；E-010，OPEN；E-016 风险；E-017 静态修复回调链）**：stock 251 hook 直接调用主/receiver audio 函数，Hadenix 通用 hook 仅 GPIO；E-010 已补 receiver+hook 并构建（C-044/C-045），但 E-016 发现 0003 删除了 0002 中 `aw87339_abrcv/drcv/rcvspk_cfg_loaded` 三个 firmware override 回调（C-055），与 stock 符号/固件加载路径存在差异；E-017 追加 0004 已恢复 main+receiver 四阶段链式回调并构建（C-057/C-058，8 回调/4 固件名，0 warning，config 同 E-013；stock 全局 BSS 写/日志差异未复刻）；音频运行时仍 NOT_TESTED，待 P3/P4 验证 |
| H-022 | stock 12117 与 stock 251 的 AW87339 主/副驱动与 board hook 在指令级语义等价（仅 rodata/data 重定位差异） | 中 | 两版内核符号化反汇编 + 归一化逐指令比较 + 默认表/关键字符串对照 | 出现除数据指针立即数外的指令差异、调用目标不同或默认表不同 | **CONFIRMED（静态，E-011）**：main 1773/1773、receiver 1757/1757、hook 699/699 条指令，归一化差异 0；默认表 sha256 相同 `49e77ed8…`；关键符号地址一致（C-047）；运行时 NOT_TESTED |
| H-023 | 以设备当前 boot（有效 gzip ramdisk + recovery_dtbo）为模板，仅替换为 E-010 Image 并按 boot v1 重排偏移、去除嵌入 vbmeta/AVB footer 后，可得到结构自洽的 P3 单变量候选 boot.img；active vbmeta flags=2/解锁 bootloader 下可能被接受启动 | 高 | 静态封装校验；获用户授权与恢复链确认后仅写 boot + 重启，读取 uname/dmesg/ADB/触摸/音频日志 | 封装校验失败；或 bootloader 拒绝 unsigned boot/header id、启动挂起/无法取证 | **静态封装 PASS（E-012，C-049）；运行时 OPEN**：候选 36,700,160 B sha `109eb4b1…`，kernel 替换为 E-010 Image `a9e0c502…`，ramdisk/dtbo 保留；未刷写/未重启/未启动；恢复链与用户授权待确认（`handoff/P3-REQUEST.md`） |
| H-024 | E-013：LF-only 补丁 0001–0003 可从 clean baseline 干净重放并复现规范化 E-010 树，固定环境下构建 0 warning、配置/符号不变，且同 O 路径清洁构建逐字节可复现；跨 O 路径预期为一致性待证子项 | 高 | clean worktree 应用三步 + 四次构建（跨 O 两目录 / 同 O 两轮）+ resolved config/符号/哈希对比 | 任一补丁失败、树/配置/符号不一致、构建失败或 warning、同路径哈希不一致 | **CONFIRMED（clean replay + 构建 + 同路径逐字节复现）；跨 O 路径子项部分否证**：三步 CLEAN APPLY，T3=T2；config 与 E-010 相同；同 O 两次全哈希一致（Image `d32d0096…`）；跨 O 仅 20 B GNU build-id 差异（.text/.rodata/.data 同）；运行时 NOT_TESTED（C-050，NOTES-013） |

| H-025 | E-014：E-013 跨 O 目录 Image 的 20 B 差异来自 GNU build-id note；仅传 `LDFLAGS_BUILD_ID=` 即可令两个全新 O 目录的 Image/Image.gz 逐字节一致，vmlinux/模块剩余差异仅为调试信息 O 路径（strip-debug 后一致） | 高 | 同一 clean-e013 源树/配置/工具链，仅 make 命令行加 LDFLAGS_BUILD_ID=，两个全新 O 目录构建并比对字节/分节/strip-debug | Image 或 Image.gz 仍不同，或 readelf 仍有 Build ID，或 strip-debug 后仍不一致 | **CONFIRMED（构建/静态）**：Image 17,304,800 B sha `46e4ddbd…`、Image.gz 6,998,063 B sha `4dd463a0…` 跨 O 逐字节一致；readelf Build ID 行=0；strip-debug 后 vmlinux/模块一致；runtime NOT_TESTED（C-051，NOTES-014） |
| H-026 | E-015：Android 9 boot v1 header id 按 AOSP mkbootimg 公式（SHA1 + 4 段 size 小端，20 B digest 右侧补零到 32 B，offset 576）；E-012 旧 id 是模板 stock id，按公式重算得到单变量 E-015 候选 | 高 | 对四个 stock/设备参考 boot/recovery 验证 stored==calculated；重算 E-015 并 cmp E-012/E-015；同输入重封复现 | 任一参考镜像不匹配、E-015 stored!=calculated、差异超出 id 字段或重封哈希不同 | **静态 PASS（公式/单变量）；运行时 OPEN**：4/4 参考匹配；E-012 match=False；E-015 36,700,160 B sha `6946c6ef…`，仅 header id 20 B 不同；无 AVB footer，bootloader 接受性 UNKNOWN（C-052，NOTES-015；P3 待授权） |
| H-027 | E-016：stock 12117 vmlinux.nm 文本符号集合等于设备 built-in kallsyms 文本符号集合，可作为设备 built-in 符号 oracle；候选 E-010 的缺失 220 可分类为编译器 clone 后缀（20）与 base 缺失（200，按子系统启发式分组），并据此定位 FTS/AW87339/SPIDEV 等差异 | 中 | scripts/symbol_coverage.py 以三份输入生成确定性报告并记录 sha；分组/关键符号与源码交叉核对 | stock 与设备 built-in 符号集合不等、缺失去向不可分类或与设备/源码对照矛盾 | **PASS（静态）**：双向差集 0；missing 220=clone 20+base 200；200 分组 FTS 26/MIR3DA 56/STK 65/SPIDEV 12/IR 9/F2FS 6/NSA 4/HEADSET 4/I2C 4/AW87339 3/VMA 2/未分类 9；FTS 缺 26 多 99、AW 缺 3 回调、SPIDEV 配置符号矛盾（C-053..C-056，NOTES-016）；分组为启发式，运行时 NOT_TESTED |
| H-028 | E-017：在 0001–0003 基础上追加 0004，恢复 AW87339 main+receiver kspk→drcv→abrcv→rcvspk 固件回调链，可在固定 GCC 4.9 环境/配置下 0 warning 构建且不改变 resolved config；vmlinux 应含 main+receiver 共 8 回调与 4 固件名 | 高 | clean-e017 应用 0001–0004 + GCC 4.9 构建 + config/symbols/source hash 检查 | 补丁应用失败、构建 error/warning、config 漂移、回调/固件名缺失 | **CONFIRMED（构建/静态；C-057/C-058，NOTES-017）**：0001–0004 全 APPLIED；BUILD_RC=0 WARNINGS=0 ERRORS=0；config 与 E-013 相同（diff 0 B）；8 回调+4 固件名，Image `a0310ac0…`；stock 全局 BSS 写/日志差异未复刻，runtime NOT_TESTED |
| H-029 | E-018：用户提供的 sign.pem 是 current vbmeta recovery chain 对应私钥，可仅写 recovery 签名并保持现 vbmeta 不变 | 高 | 计算 sign.pem 的 AVB RSA public key blob SHA-256 与 active vbmeta 顶层/chain descriptor 公钥比较；与 AOSP testkey 比对 | 公钥哈希不匹配 recovery chain 64ed81bb…，或文件等同公开 testkey | **REFUTED / FAIL**：sign.pem 的 AVB pubkey sha256 `7728e30f…` 仅匹配顶层 vbmeta，不匹配 recovery chain `64ed81bb…`；与 AOSP `testkey_rsa4096.pem` 逐字节相同；未找到 64ed81bb 私钥（C-059，NOTES-018） |
| H-030 | E-019：当前 TWRP USB 完全不工作源于 device tree 的 legacy android_usb init（无 legacy 内核驱动）；改成 ConfigFS gadget init（g1/ffs.adb，ffs.ready 后绑定 `musb-hdrc.0.auto` UDC）后，USB ADB gadget 路径可成立 | 中高 | 当前 init 与 stock kernel config 对照；新 init/候选静态解包与 ConfigFS 序列核对；待实机 TWRP 启动后 `lsusb`/adb 观察 | 内核已启用 legacy android_usb，或新 init 缺少 configfs/FFS/UDC 路径且静态不可解释，或实机启动后仍无 gadget | **静态 PASS；runtime NOT_TESTED**：stock config 有 CONFIG_USB_CONFIGFS=y、无 CONFIG_USB_ANDROID/CONFIG_USB_G_ANDROID；当前 init 仅写 legacy sysfs 且 adbd 路径错；新 init/候选静态 INIT_MATCH/PROP_MATCH（C-063，NOTES-019）；未刷写/未实机 |
| H-031 | E-020：Pi 的 Qin USB/fastboot 不可见源于 VL805 xHCI 因 USB 过流/供电条件触发 Host System Error，重启 Pi 可恢复，后续 over-current 日志可复现 | 中 | 重启 Pi；检查重启前后 dmesg 的 HSE、command ring abort、HC died、over-current 与设备枚举 | 重启后控制器不恢复，或无 HSE/over-current，或错误顺序显示 usbfs 先于 HSE，或单设备/独立供电后 over-current 仍原样出现 | **机制 OBSERVED；具体部件 INCONCLUSIVE**：重启前 HSE→abort -110→HC died；重启后恢复但 8 端口 265 行 over-current、Qin/Redmi 重枚举；未做负载/线缆/PSU/hub 替换隔离（C-064，NOTES-020）；未写/重启 Qin |
| H-032 | E-021：Windows adb 因 Qin USB gadget 序列号为空而丢弃 ADB interface；写入非空 serialnumber 后 Windows adb 恢复 | 高 | Windows adb trace + 设备 configfs serialnumber 长度/内容 + 写入前后行为 | serial 非空仍失败，或 serial 为空时 Windows adb 正常 | **CONFIRMED（运行时）**：serialnumber 1 B newline → trace `cannot get serial number (87)`→cleanup；root 写 ro.serialno 后长度 20 B，Windows 弹授权并上线；Linux adb 容忍并显示 `(no serial number)`；持久化/重启后行为未验证（C-065，NOTES-021） |
| H-033 | E-021：以 sign.pem 重签 E-019 recovery，并以原 10 个 chain 公钥 + sign.pem recovery 公钥、flags=2、rollback=0 生成 vbmeta 和 DHTB trailer，可得 AVB 静态自洽的 scheme B 候选；展讯 bootloader 是否接受待实机 | 高 | add_hash_footer/make_vbmeta_image + 结构差分 + verify_image 全链 + 实机写入/重启 | 签名验证失败、非 recovery descriptor 变化、DHTB 重建失败；或实机 bootloader 拒绝/启动异常 | **静态 PASS；runtime NOT_TESTED**：signed recovery sha `80a13671…`、vbmeta sha `b8e0bf43…`；11/11 descriptor 匹配，除 recovery 公钥外 10 个 raw-equal；verify RC=0；DHTB trailer 重建；未写/刷写/重启（C-066/C-067/C-068，NOTES-021） |
| H-034 | E-022：设备/stock 12117 的 FTS 核心属 `focaltech_touch_V2_2` legacy 血统（非 V3）；V2_2 配置构建应接近设备 82 个 `fts_*` 文本符号，且核心函数（至少 `fts_i2c_read_reg`）与 stock 反汇编高度一致 | 高 | 设备 kallsyms/stock nm 符号集合 + V2_2 隔离构建 + stock/V2_2/V3 反汇编助记符对比 | V2_2 缺设备核心命名，或 `fts_i2c_read_reg` 反汇编无对应；或设备/stock 实际含 V3 `fts_irq_handler`/`fts_bus_*` | **PARTIAL / CONFIRMED（核心血统，构建/静态）**：设备/stock 82 符号双向差集 0，含 V2_2 `fts_ts_interrupt`/`fts_i2c_*`；V2_2 构建 149 符号，`fts_i2c_read_reg` 54/54 mnemonic_equal=54；仍缺 8/多 75，其余函数差异大；运行时 NOT_TESTED（C-069/C-070，NOTES-022） |
| H-035 | E-023：V2_2 缺失的 8 个 FTS 符号可静态归因（lic 配置关闭、5 个 ft8006p IC 支持缺失、crc helper、不同 resume 实现），stock FT8006P 遵循 V2_2 client API 模型而非 V3 无 client 版本 | 中高 | `scripts/fts_gap_compare.py` 对 stock ELF 与 E-022 Image/nm 生成符号大小/调用图/归一化指令 diff，并与 V2_2/V3 源码行号交叉核对 | 任一符号无法归因，或 stock FT8006P 与 V2_2 模型不同、或 get_hlic_ver 归一化差异不在预期字节序/偏移处 | **静态定位 PASS；等价性/构建/运行时未证**：8/8 分类；get_hlic_ver 44/44 指令、归一化 42 同，仅 #2/#3 交换；stock 679 ins client 模型 vs V3 751 ins 全局模型；lic 源码受 FTS_AUTO_LIC_UPGRADE_EN=0 关闭；crc 同族仅 INFERRED；resume 实现不同；C-072/C-073（NOTES-023） |
| H-036 | E-024：仅将 V2_2 `FTS_AUTO_LIC_UPGRADE_EN` 0→1，可在不改变其余 `fts_*` 名称集合与 resolved config 的前提下补齐 `fts_lic_upgrade`（missing 8→7）；不预设与 stock 指令等价 | 高 | E-022 同源/配置/工具链下只改 `focaltech_config.h:204`；clean worktree GCC 4.9 构建；`fts_symbol_diff.py` 与 stock/device 82 符号集合比较；`disasm_text_diff.py` 对比 `fts_lic_upgrade` | 构建失败、`fts_lic_upgrade` 未出现、其他名称变化或 config 漂移；或据此宣称与 stock 等价 | **CONFIRMED（构建/静态符号）；等价性/运行时 NOT_TESTED**：0 warning/0 error、config 与 E-022 相同、150 个 `fts_*` 仅新增 `fts_lic_upgrade`、missing 8→7/extra 75；stock 202 ins vs E-024 215 ins、mnemonic 68、归一化 58（loose 59），额外 printk/偏移差，非指令等价；C-074（NOTES-024） |
| H-037 | E-025：在 E-024 基础上新增补丁 0006（V2_2 client 模型 FT8006P 支持 + 导出 `fts_crc16_calc_host`），可使 `fts_*` 150→156、出现 5 个 `fts_ft8006p_*` 与 `fts_crc16_calc_host`、设备缺失 7→1（仅 `fts_resume_work`），config 不漂移；不预设与 stock 全函数指令等价或 pramboot 一致 | 中高 | clean-e025 @02656cbf + 0001..0006，`qin2pro_fts_v22_defconfig`，GCC 4.9 构建；`fts_symbol_diff.py` 对比 device/stock/candidate；stock ELF 与候选 vmlinux 反汇编 6 函数；pramboot 字节/长度对照 | 构建失败、6 符号未出现、其他 `fts_*` 名称变化或 config 漂移；或据此宣称指令/运行时等价、pramboot 已对齐 | **CONFIRMED（构建/静态符号）**：0 warning/0 error，config 109,171 B sha `281b6eab…` 与 E-024 相同；`fts_*` 156（+6），missing 1（`fts_resume_work`）/extra 75；5 个函数指令数/助记符与 stock 相同但 normalized 28–115/117，`upgrade_mode` 696 vs 679（mnemonic 93）非指令等价；pramboot 3682 B vs stock 3576 B 不一致；runtime/触摸/升级 NOT_TESTED；C-075（NOTES-025） |
| H-038 | E-026：在 0001..0006 上追加补丁 0007（stock 风格 `fts_resume_work` + 关闭 `FTS_DEBUG_EN`/`FTS_PINCTRL_EN`/`FTS_POWER_SOURCE_CUST_EN`），可使设备 82 个 `fts_*` 符号 missing 1→0、构建 0 warning/0 error、resolved config 不漂移，并消除设备 DTS 缺 pinctrl/regulator 节点的 probe 静态风险；不预设与 stock 指令等价或运行时可工作 | 高 | clean-e026 @02656cbf + 0001..0007，`qin2pro_fts_v22_defconfig`，GCC 4.9 构建；`fts_symbol_diff.py`/`symbol_coverage.py`；stock vs candidate `fts_resume_work` 反汇编；feature flags 核对 | 构建失败或 `-Werror=unused-function` 未消除、`fts_resume_work` 未出现、missing 不为 0、config 漂移；或据此宣称指令/运行时等价 | **CONFIRMED（构建/静态符号）**：0 warning/0 error，config 109,171 B sha `281b6eab…` 同 E-025；`fts_*` 153，missing 0/extra 71；`fts_resume_work` 0x160/88 ins，stock 0x160/88 ins、归一化比 0.8864、多 fb 字段写，非指令等价；全量 missing 190 无 FTS 组；runtime/触摸/升级 NOT_TESTED；C-076（NOTES-026） |
| H-039 | E-028：在 E-026 基础上为 V2_2 增加 `_FT8006P` 配置（`0x86220811`）与 mapping type 0x11（`86,22,86,22,86,A2,0,0`）后，FT8006P 的芯片识别/升级选择静态路径可达，构建 0 warning/0 error、resolved config 不漂移；不预设 pramboot 数据一致、指令等价或运行时可用 | 高 | clean baseline + 0001..0007 + 新增 0008，`qin2pro_fts_v22_defconfig`，GCC 4.9 构建；核对 resolved config、`fts_*`/upgrade 符号与常量；必要时反汇编 `fts_get_chip_types`/probe/`fts_fwupg_init`；对照 stock `0x86/0x22 type 0x11`；检查 V2_2 INVALID 路径对 boot-id 0x86A2 的匹配 | 构建失败/config 漂移；或 mapping type 0x11 未进入候选；或据此宣称已通过运行时 probe/触摸/LIC 升级 | **PARTIAL / CONFIRMED（构建/静态）**（E-028：patch 0008 clean apply、构建 0 warning/0 error、config 不漂移、mapping/_FT8006P 行与符号在位；`fts_get_chip_types` 机器码未验，boot-id 0x7f 与 pramboot 差异未验，runtime NOT_TESTED） |


| H-040 | E-029：公开 Volla FT8006P_Pramboot_V1.3 表（3,576 B）与 stock 12117 pramboot 逐字节一致；补丁 0009 替换 V2_2 表后候选 `pb_file_ft8006p` 与 stock 完全相同、构建 0 warning/0 error、config/符号不漂移；`fts_get_chip_types.isra.3` 地址范围反汇编/rodata 可见 type 0x11 mapping；不预设运行时/升级可用 | 高 | 公开表解析与 stock bin 字节比较；clean-e029 @02656cbf + 0001..0009、GCC 4.9 构建；nm -S/提取候选 pramboot 字节；objdump 范围反汇编 `fts_get_chip_types.isra.3` 与 rodata dump | 公开表解析长度/sha 不同、候选 pramboot 与 stock 不同、构建/config/符号漂移、反汇编缺 type 0x11 或 19 项表；或据此宣称已通过实机 probe/触摸/LIC 升级 | **CONFIRMED（构建/静态；runtime NOT_TESTED）**：公开 Volla @e149049 表 18,103 B → 3,576 B sha `c26b1a67…` == stock；E-029 候选 pb_file_ft8006p @ `ffffff8009091e28` size 0xdf8 sha 相同；fts_get_chip_types.isra.3 @ `ffffff8008619418` 显示 mov x2,#0x130/__memcpy/cmp #0x13，rodata entry 0x11 @ `ffffff8008a42af8`=`86 22 86 22 86 a2 00 00`；Image `f8634798…`；fts_* 153、missing 0/extra 71；升级模式/结构差异与硬件 probe/升级未测（C-079/C-080/C-081，NOTES-029） |

| H-041 | E-030：E-029 候选的 5 个 FT8006P 函数在屏蔽地址/立即数后与 stock 12117 指令级一致（upgrade_mode 679/679），候选 mapping 的 VALID/INVALID 接受集合与 stock 的 0x7f 掩码等价；struct bool 偏移差异保留 UNKNOWN，不预设运行时/硬件可用 | 高 | VM GCC 4.9 nm -S + objdump 地址范围反汇编 5 函数；`ft8006p_upgrade_compare.py` 归一化对照；struct 0x88 B dump；V2_2 `fts_get_chip_types` 源码 + mapping 集合枚举 vs stock probe 掩码路径 | 任一函数归一化后指令不相等；VALID/INVALID 集合不相等；struct 存在未解释语义差；或据此宣称硬件 probe/触摸/LIC 升级可用 | **CONFIRMED（静态；runtime NOT_TESTED）**：5 函数 679/52/52/145/44 ins 全等（upgrade/param 各 1 处 struct 页立即数差，mask 后 0 差）；boot-id 集合 VALID {8622}、INVALID {8622,86a2} 均相等；struct stock pramboot_supported@0x46 vs V2_2@0x41（机制 UNKNOWN，候选自洽）；`fts_fwupg_enter_into_boot` 78 vs 57 ins 未深究；C-082/C-083（NOTES-030） |

| H-042 | E-031：`fts_fwupg_enter_into_boot` 78 vs 57 ins 差异来自 stock 额外保护分支（0x44 标志 / pramboot_supported=0 else 分支），FT8006P 默认 pramboot 路径两侧都进入 `fts_pram_write_init`；后者指令/调用序列等价（除数据/struct 偏移），但候选 ECC 完成轮询 msleep(20) vs stock msleep(1) 存在 20× 时序差；不预设升级/硬件可用 | 高 | 私有 stock ELF vs E-029 候选 vmlinux 地址范围反汇编；`upgrade_entry_compare.py` 比较 mnemonic/addr_norm/imm_norm、调用集合、struct hexdump、msleep 参数；核对 V2_2 源码 `focaltech_flash.c:141-152,662-702` | stock 额外调用在 pramboot_supported=1 时仍可达；`fts_pram_write_init` 出现非立即数语义差；msleep 差异不存在/不作用于 ECC 轮询；或据此宣称硬件 pramboot/LIC 升级成功 | **CONFIRMED（静态/源码+反汇编；runtime NOT_TESTED）**：78/57 ins、调用 19/14；stock 独有 `check_state`/`reset_in_boot`，FT8006P byte0x44=0、pramboot_supported=1 两侧走 `fts_pram_write_init`；365/365 mnemonic 全同、68 调用相同，7 处字面差（地址/struct 偏移/msleep）；ECC 轮询 stock 1 ms 候选 20 ms、循环 100 次；仅静态，无构建/无设备操作（C-084/C-085，NOTES-031） |

| H-043 | E-032：在 clean baseline+0001..0009 上仅改 V2_2 `focaltech_flash.c:143` `msleep(20)`→`msleep(1)`（补丁 0010），构建 0 warning、config/符号表与 E-029 不漂移，且 `fts_pram_write_init` 仅一条立即数指令变化、Image 差异仅立即数/路径/build-id；不预设运行时 ECC/pramboot/LIC 或触摸可用 | 高 | clean-e032 + `qin2pro_fts_v22_defconfig`、GCC 4.9 构建；对比 E-029 resolved.config / vmlinux.nm；objdump 地址范围反汇编 `fts_pram_write_init`；cmp -l Image 并分类差异；核对源码单行 diff | 构建失败或 warning/error；config 或符号/地址漂移；出现除 `ffffff800861d1e4` 立即数外的指令差；Image 有未解释字节差；或据此宣称硬件 ECC/升级/触摸成功 | **CONFIRMED（构建/静态；runtime NOT_TESTED）**：0 warning/0 error，config 109,171 B sha `281b6eab…` 同 E-029，93,513 唯一符号 name/address/type 0 差，`fts_*` 153；仅 `52800280`→`52800020`；Image 17,269,088 B sha `7c0c8222…`，cmp 122 B = 2 B 立即数 + 100 B 路径 + 20 B build-id（C-086/C-087，NOTES-032） |

| H-044 | E-033：E-032 设备 built-in 缺失 190 符号（19 clone + 171 base-absent）中，SPIDEV 有基线源码但 CONFIG_SPI_SPIDEV 关闭；其余多为厂商私有驱动缺失、版本/内联/日志字符串差异；不预设可用 | 高 | `missing_source_reconcile.py` 对 E-032 nm、设备 kallsyms、stock nm、resolved config 做符号/源码/配置核对；grep 基线源码与配置 | 任一缺失组找不到源码/配置归因；SPIDEV 配置与符号矛盾被误判为已解释；或据此宣称功能等价 | **INCONCLUSIVE/PARTIAL（静态）**：190=19 clone+171 base-absent；分组 F2FS6/HEADSET4/I2C4/IR9/MIR3DA56/NSA4/SPIDEV12/STK65/UNCLASSIFIED9/VMA2；SPIDEV 源在 `drivers/spi/spidev.c` 但 config n 与 stock/设备含 13/14 `spidev_*` 矛盾 UNKNOWN；IR/MIR3DA/STK/NSA 等基线无源推断厂商私有；未运行（C-088，NOTES-033） |

| H-045 | E-034：仅将 defconfig `CONFIG_SPI_SPIDEV` 置 y，clean 构建 0 warning/0 error，resolved config 仅 1 行变化，SPIDEV 完整符号出现、E-033 的 SPIDEV 缺失组消失；不预设运行时 | 高 | 补丁 0011 clean apply；clean-e034 GCC 4.9 构建；resolved config diff vs E-032；SPIDEV nm 与 E-033 脚本重跑；Image cmp 汇总 | 构建失败/warning；config 多键漂移；SPIDEV 符号缺失或 missing 未下降；或据此宣称 boot/触摸可用 | **CONFIRMED（构建/静态；runtime NOT_TESTED）**：0 warning/0 error，config 单键 1762 行变化，Image 17,269,344 B sha `9d6e0cc8…`，SPIDEV 文本符号 15，symbols added 27/removed 0，missing 190→180（clone 21+base-absent 159）、SPIDEV 组消失；未加载/运行/未重封 boot/未操作设备（C-089，NOTES-034） |

| H-046 | E-035：设备 runtime DT/基线 DTS 无 spidev of_match 节点（rohm/ltc），`spi@70b00000/spi-ir` 为 `Silead,silead_fp`，故 E-034 `CONFIG_SPI_SPIDEV=y` 只编入/注册 spidev 驱动，不会 probe spi-ir、不创建 /dev/spidev、不修复 IR；基线也无 Silead SPI 驱动源码 | 高 | `scripts/spi_spidev_static.py` 只读扫描 dev_runtime.dts、基线 DTS/spidev.c、configs、stock/设备/E-034 nm 与 C/H compatible；输出 `e035_spidev_dts_static.txt` | 发现任一 DT 节点匹配 spidev of_match；或 spi-ir compatible 匹配 spidev；或基线含 Silead SPI 驱动源码；或 E-034 与 stock spidev 符号等价 | **CONFIRMED（静态；runtime NOT_TESTED）**：DT 绑定匹配 NONE、含 spidev compatible 0、基线 DTS 命中 0；`spidev_dt_ids` 仅 rohm/ltc；Silead exact compatible 源命中 0；stock/设备 14 行/13 唯一名，E-034 15 行/14 唯一名多 `spidev_exit`；stock n 与符号矛盾仍 UNKNOWN；无构建、无设备操作（C-090/C-091，NOTES-035） |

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
- 「设备 FTS 与 Hadenix V3 为同一实现（H-010 原 CONFIRMED）」→ E-016 降级为 INCONCLUSIVE/PARTIAL：仅 V3-only 特征符号子集吻合，完整 FTS 文本符号集 82 vs 155、缺 26（含 `fts_ts_interrupt`/`fts_i2c_*`/`fts_gesture_*`）多 99（C-054）；原 H-018 “与设备 V3 符号一致”仅部分成立。
- 「sign.pem 可用于仅写 recovery 并保持当前 vbmeta 不变」→ 否证（C-059）：sign.pem 是 AOSP 公开 testkey_rsa4096，AVB 公钥哈希 7728e30f… 仅匹配顶层 vbmeta，recovery/boot chain 公钥为 64ed81bb…；需要 64ed81bb 私钥、vbmeta+recovery 重签或 trustos dis_avb 路径。
- 「Hadenix FTS V3 是 Qin 触摸 bringup 的正确驱动（E-008 H-010/H-018 的 V3 选择）」→ **被 E-022 取代**：设备/stock 核心符号为 V2_2 命名（`fts_ts_interrupt`/`fts_i2c_*`），V3 缺这些符号；V2_2 `fts_i2c_read_reg` 与 stock 逐助记符一致（C-069/C-070）。V2_2 仍未补齐 8 个 FT8006P/LIC/crc/resume 符号，不能宣称完全等价。
- 「8 个缺失符号只是同一批函数被编译器改名/内联」→ 不成立为整体解释（E-023）：`fts_lic_upgrade` 是配置开关关闭；5 个 `fts_ft8006p_*` 在 V2_2 根本无对应源码；`fts_resume_work` 是不同 GPIO 复位实现；仅 `fts_crc16_calc_host` 的 helper 同族关系仍属 INFERRED。不能靠改符号名补齐。
- 「打开 `FTS_AUTO_LIC_UPGRADE_EN` 后 `fts_lic_upgrade` 与 stock 等价」→ 不成立（E-024）：只补齐同名符号（missing 8→7），反汇编 202 vs 215 ins、助记符相同 68、归一化 58，存在额外 printk/数据偏移差异，运行时等价性未测（C-074）。
- 「补齐 6 个 FT8006P/CRC 符号且助记符与 stock 相同即代表 V2_2 触摸/升级等价」→ 不成立（E-025）：`fts_ft8006p_upgrade_mode` 696 vs 679 ins（mnemonic 93、normalized 23），5 个其余函数 normalized 仅 28–115/117，pramboot 3682 B vs stock 3576 B 不一致，未运行/未测触摸或 LIC 升级（C-075）。
- 「设备 82 个 `fts_*` 符号补齐（missing 0）且 `fts_resume_work` 指令数相同即代表触摸/resume 等价」→ 不成立（E-026）：`fts_resume_work` 88/88 ins 但归一化比 0.8864、候选多写 `fb_tpd_suspend_flag`、container_of/FB 结构偏移不同；未运行/未测触摸 probe/IRQ/坐标/suspend-resume（C-076）。
- 「E-026 的 82/82 `fts_*` 符号覆盖即代表真实 FT8006P 可被识别并进入升级路径」→ 不成立（E-027）：stock probe 硬编码 `0x86/0x22` 与 type 0x11，而 V2_2 `_FT3427` 配置/mapping 无 type 0x11，`fts_get_chip_types` 会 -ENODATA、`upgrade_func_ft8006p` 不可达；stock pramboot 3576 B 也与 V3/V2_2 表不一致（C-077）。
- 「E-028 增加 `_FT8006P` + type 0x11 mapping 后真实 FT8006P 识别/升级及触摸已可用」→ 不成立（E-028）：仅验证构建/静态配置与符号（missing 0）；`fts_get_chip_types` 机器码、硬件 chip-id/boot-id 0x7f 与 pramboot 3576 vs 3682 B 差异未验证，runtime NOT_TESTED（C-078）。
- 「E-029 仍存在 `upgrade_mode` 696 vs 679 ins、boot-id 0x7f 与 mapping 不兼容（E-029 遗留项）」→ E-030 更新：696 是 E-025 未关 `FTS_DEBUG_EN` 前的旧候选读数；E-026（补丁 0007）后的 E-029 候选 5 个 FT8006P 函数归一化后与 stock 指令全等（679/52/52/145/44，C-082）；boot-id 0x7f 的 VALID/INVALID 接受集合静态相等（C-083）。但 stock/V2_2 struct bool 偏移差异（0x46 vs 0x41）仍 UNKNOWN，且整个结论仅静态/反汇编，不代表硬件 probe/触摸/LIC 升级可用（runtime NOT_TESTED）。
- 「E-030 静态指令/boot-id 集合等价即代表 FT8006P 触摸与升级可在 Qin 2 Pro 上工作」→ 不成立为运行时结论：未运行内核/加载模块、未测硬件 chip-id/boot-id、probe/IRQ/坐标/LIC 升级/pramboot 进入；`fts_resume_work` 等其它函数与 `fts_fwupg_enter_into_boot` 仍存差异；需实机验证（C-082/C-083/H-041）。
- 「E-031 的升级入口与 pram_write_init 静态解释/助记符等价即代表 FT8006P pramboot 或 LIC 升级可用」→ 不成立为运行时结论：仅反汇编/源码/hexdump 静态对照，ECC 轮询 msleep(20) vs stock 1 ms 的 20× 时序差未实机验证，stock 额外 bool 字节语义 UNKNOWN，未运行/未加载/未测升级，runtime NOT_TESTED（C-084/C-085/H-042）。
- 「E-032 msleep(1) 静态对齐 stock 且 config/符号/Image 差可归因即代表 ECC/pramboot/LIC 升级或触摸可用」→ 不成立为运行时结论：仅构建/静态/反汇编，未加载/运行/启动、未测硬件 ECC/pramboot/LIC/触摸 probe/IRQ/坐标；`msleep(1)` 是否足够及既有 struct/入口差异的影响均未验证（C-086/C-087/H-043，runtime NOT_TESTED）。
- 「E-032 缺失 190 符号可由单一 config 开关全部补齐」→ 不成立为整体解释：E-033 静态核对显示仅 SPIDEV 组（12）有基线源码且配置关闭，其余多为厂商私有驱动缺失或版本/内联/日志字符串差异；SPIDEV 与 stock 配置矛盾机制 UNKNOWN（C-088/H-044）。
- 「E-034 启用 CONFIG_SPI_SPIDEV=y 即代表 spidev 在 Qin 2 Pro 上可用或 boot/触摸恢复」→ 不成立为运行时结论：仅构建/静态，未加载/未运行、未核对设备树 spidev 节点/实际 probe/传输，未重封 boot/未操作设备，runtime NOT_TESTED（C-089/H-045）。
- 「E-034 的 `CONFIG_SPI_SPIDEV=y` 会让设备实际 SPI 客户端 `spi-ir` 绑定 spidev 或恢复 IR」→ 否证（E-035 静态）：runtime DT/基线 DTS 无 spidev of_match 节点（rohm/ltc），`spi-ir` compatible 为 `Silead,silead_fp`，spidev 不会 probe；基线也无该 compatible 的 SPI 驱动源码（C-090/C-091/H-046）。

## H-047 [CONFIRMED（构建/静态，runtime NOT_TESTED）] E-036：在 spidev 驱动中重建 stock 的 Silead IR/SPI 厂商扩展即可补回 9 个 IR 符号并与 stock spidev 符号集对齐
- 依据：stock spidev ELF 反汇编显示 `Silead,silead_fp` of_match 项、`get_ir_dts_info` GPIO/regulator、test/ir sysfs、`test_ir`/`ir_thread_func`/`ir_suspend`/`ir_resume`、`sileadfp` chardev 与 `silead_fp_dev` 设备名；补丁 0012 精确重建这些符号与逻辑。clean-e036 GCC 4.9 0 warning/0 error；9 个 IR 符号全部出现；spidev 规范化名集合与 stock 相等（14 行/13 唯一名/12 归一化）；missing 180→171、IR 组消失；Image sha `17e6bf01…`。
- 局限/否证条件：runtime NOT_TESTED；候选 `test_ir` 对 kmalloc 失败采用安全早退（与 stock 的 NULL 写不同）；part 后缀不同；未验证 GPIO/regulator 供电与 spi-ir probe/传输、sysfs test/ir 或 suspend/resume；若实机 probe 不触发、供电失败、SPI 传输失败或触摸/IR 不工作则须回到 E-036 边界重新归因。

## H-048 [PARTIAL（静态来源核对；移植/构建/运行时未测）] E-037：公开 GPL-2.0 厂商树可作 MIR3DA/NSA/STK 缺失符号的移植输入，但无单一等价源
- 假设：E-036 后剩余传感器缺失符号可由公开 GPL-2.0 厂商内核源码高覆盖供 E-038/E-039 移植。
- 依据：15 个公开候选文件并集覆盖 MIR3DA 50/56、NSA 4/4、helper 7/8、STK3X3X 18/18、STK 45/47；stock ELF 路径/字符串与基线缺失/config 未设（C-094/C-095）。
- 局限/否证条件：仍缺 6 个 mir3da 步数/休眠符号、`register_step_count_input`、`stk_als_delay_show/store`；无单一源完整重合；未移植/未构建/未加载/未运行/未操作设备，runtime NOT_TESTED；若移植后符号或 stock 反汇编差异不可收敛或构建失败，则假设需降级/拆分。

## H-049 [CONFIRMED（构建/静态，runtime NOT_TESTED）] E-038：SPRD MIR3DA 移植可 clean 构建并补齐 MIR3DA 41/56、NSA 4/4 内置符号，overall built-in missing 171→119
- 假设：把 E-037 定位的 SPRD SC9832E mir3da_core.c/mir3da_cust.c（保留 GPL-2.0 头）适配进 Hadenix 4.4.147 基线并启用 CONFIG_INPUT_MIR3DA_I2C=y，可以在 clean 基线上编译通过、补齐 stock/设备的 MIR3DA/NSA 内置文本符号而不破坏既有 FTS/AW87339/SPIDEV 配置与产物流程。
- 支持证据：补丁 kernel/patches/0013-input-misc-add-sprd-mir3da-accelerometer.patch（113,458 B LF-only/0 CRLF sha 1e4c8522…）在 clean-e038（Hadenix 02656cbf + 0001..0013）全部 APPLIED；GCC 4.9 BUILD_RC=0 WARNINGS=0 ERRORS=0，release 4.4.147；resolved config 109,186 B sha b3fcdd9e… 相对 E-036 仅多 CONFIG_INPUT_MIR3DA_I2C=y；mir3da_* 覆盖 41/56（缺 15）、NSA_* 4/4、helper 7/8（缺 register_step_count_input）、built-in missing 171→119；产物 Image sha a8d2b533…、vmlinux.nm sha 8bc4a311…；见 research/NOTES-038.md、research/evidence/2026-12-21/e038_*、logs/E-038/。
- 反证/局限/否证条件：候选 mir3da_* 额外 9 个名字且缺 15 个，不能宣称与 stock 64 名字集等价或指令/行为等价；DT（dev_runtime.dts）无 mir3da/mir,mir3da 节点与 @26/@27 节点，真实 probe 绑定路径 UNKNOWN；未加载/运行/启动、未测传感器 probe/IRQ/xyz 数据/方向校准/suspend-resume/计步，未重封 boot/未操作设备，runtime NOT_TESTED；若运行时 probe 不绑定或数据异常，需按 DT/i2c detect 路径另立假设排查。
- 影响范围：MIR3DA 传感器驱动、E-038 构建产物、剩余 STK/F2FS/HEADSET/I2C/UNCLASSIFIED/VMA 缺失符号计划。

## E-038 已否证 / 降级
- 「E-038 MIR3DA 符号 41/56 + NSA 4/4 补齐并构建成功即代表加速度计/计步/休眠唤醒可用」→ 不成立为运行时结论：仅构建/静态，DT 无 mir3da 节点、probe 路径 UNKNOWN，未加载/运行/启动/测传感器，runtime NOT_TESTED（C-096/C-097/H-049）。
- 「SPRD SC9832E MIR3DA 源与 stock 是同一实现」→ 不成立：覆盖 41/56、缺 15 个（含步数/休眠/中断 init 等），候选额外 9 个，非指令/行为等价。

## H-050 [CONFIRMED（构建/静态，runtime NOT_TESTED）] E-039：Nubia STK3x3x + stock 反汇编补全的 misc/delay 逻辑适配进 Hadenix 4.4.147 可 clean 构建并补齐 STK/STK3X3X 文本符号
- 假设：把公开 Nubia STK3x3x 驱动（补 sensor_common、ASUS poll_delay 逻辑与按 stock 反汇编补的 misc fops）适配进 Hadenix 4.4.147 基线并启用 CONFIG_INPUT_STK3X3X=y，可以在 clean 基线上编译通过，并补齐 stock/设备的 STK/STK3X3X 内置文本符号。
- 支持证据：补丁 kernel/patches/0014-input-misc-add-stk3x3x-als-ps-driver.patch（5500 行/163,467 B/LF-only/0 CRLF sha 2a6afc4e…）在 clean-e039（Hadenix 02656cbf + 0001..0014）全部 APPLIED；GCC 4.9 BUILD_RC=0 WARNINGS=0 ERRORS=0，release 4.4.147；resolved.config 109,209 B sha 2289553f… 相对 E-038 仅多 CONFIG_INPUT_STK3X3X=y；候选 STK 文本符号 111，基名覆盖 stock/设备 STK 47/47 与 STK3X3X 18/18，raw 缺 6 个均为 clone 后缀变体；built-in missing 119→60；产物 Image sha 5b46a1f8…、vmlinux.nm sha ce7b8088…；见 research/NOTES-039.md、research/evidence/2026-12-21/e039_*、logs/E-039/。
- 反证/局限/否证条件：候选额外基名 STK 34 + STK3X3X 12，非指令/行为等价；未实现 stock delay_store 三个 int 清零（E-040 更正：E-039 还实际用 60 ms 下限，E-040 补齐）；设备 DT 无 STK/als_ps 节点（i2c4 仅 tcs3430 disabled，设备模块 tcs3430 Live），真实 probe 路径 UNKNOWN；未加载/运行/启动、未测 ALS/PS/IRQ/suspend-resume，未重封 boot/未操作设备，runtime NOT_TESTED；若后续实机/DTS 复核显示设备使用其他传感器或无 STK 节点，本移植仍只是符号补齐而非功能恢复。
- 影响范围：STK 传感器驱动、E-039 构建产物、剩余 base-absent 34 与 E-040 计划。

## E-039 已否证 / 降级
- 「E-039 符号 47/47 + 18/18 补齐并构建成功即代表 ALS/PS 传感器可用」→ 不成立为运行时结论：仅构建/静态，DT 无 STK 节点，未加载/运行/测传感器，runtime NOT_TESTED（C-098/C-099/H-050）。
- 「Nubia STK3x3x 源与 stock 是同一实现」→ 不成立：候选额外 46 个基名，misc fops/delay 为 stock 反汇编重建，且 delay_store 缺三字段清零差异，非指令/行为等价。
- 「E-039 的 delay_store 已实现 stock 的 110 ms 下限」→ 被 E-040 反汇编否证：E-039 实际阈值立即数 0x39386ff/0x3938700（60,000,000 ns）且无 FIR 清零；E-040 补丁 0015 才对齐为 0x68e777f/0x68e7780（110,000,000 ns）并清零 fir.sum/number/idx（C-101/H-051）。

## H-051 [CONFIRMED（构建/静态，runtime NOT_TESTED）] E-040：补丁 0015 将 STK delay_store 的 110 ms 下限与 FIR 三字段清零对齐 stock，可 clean 构建
- 假设：在 clean baseline + 0001..0014 上仅追加补丁 0015（stk3x3x_main.c 的 MIN_ALS_POLL_DELAY_NS 60000000→110000000；delay_store 清 fir.sum/number/idx），GCC 4.9 clean 构建应 0 warning/0 error、配置与符号 name/type 不变，且反汇编阈值/FIR 清零与 stock 语义一致。
- 支持证据：clean-e040 全部 apply 0001..0015，BUILD_RC=0 WARNINGS=0 ERRORS=0，release 4.4.147；resolved.config 109,209 B sha 2289553f… 同 E-039（config diff 0 B）；vmlinux.nm 96,060 行 name/type added 0 removed 0，12,812 unique type+name 地址平移；E-040 stk_als_delay_store 阈值 0x68e777f/0x68e7780（110 ms）并写 [x19,#792/#796/#800]（= stock #632/#636/#640 +160）；delay_show 两侧各 23 条指令序列相同；stk_delay_check.py STATIC_CHECK_PASS；research/NOTES-040.md、evidence e040_*、logs/E-040/。
- 反证/局限/否证条件：残余日志差异（stock delay_store 2 次 printk vs E-040 1 次 dev_err，clamp 无日志）、函数 256 vs 248 B、struct 偏移不同；仅构建/静态/反汇编，未加载/运行/启动、未测 ALS/PS/IRQ/suspend-resume，未重封 boot/未操作设备，runtime NOT_TESTED；若运行时 ALS 采样/轮询延迟或 FIR 行为异常，需按 E-041 另立假设。
- 影响范围：E-040 产物、STK 驱动行为对齐、剩余 base-absent 34 符号分析与 E-041。

## H-052 [CONFIRMED（构建/静态，runtime NOT_TESTED）] E-041：补丁 0016 补入 12 个 MIR3DA step/enable 函数可 clean 构建并将 built-in 缺失从 60 降至 48
- 假设：在 clean baseline + 0001..0016 追加 MIR3DA 缺失 step/enable 实现（W250/stock 反汇编重建），GCC 4.9 应 0 warning/0 error 构建，config 不漂移，设备 built-in 缺失从 60 降至 48。
- 支持证据：patch 0016 234 行/7,992 B LF-only sha b9fea2ad…；clean-e041 0 warning/0 error release 4.4.147；resolved.config 109,209 B sha 2289553f… 与 E-040 逐字节同；Image 17,354,848 B sha 34d5774d…、Image.gz 7,022,384 B sha f0aacb27…、vmlinux 193,169,200 B sha e24d345d…、vmlinux.nm 4,061,405 B sha 6b62fce9…；missing 60→48、MIR3DA 剩 3、helper register_step_count_input 仍缺；9/12 函数助记符序列与 stock 一致，3 函数差异已注明；见 research/NOTES-041.md、evidence e041_*、logs/E-041/。
- 反证/局限/否证条件：混源实现非指令/行为等价；无 DT 节点、未加载/运行/测传感器，runtime NOT_TESTED；若实机探测/计步/中断行为不符需另立实验。
- 影响范围：MIR3DA 驱动、E-042 剩余函数/helper 与设备 DT 绑定。

## H-053 [CONFIRMED（运行时，Windows + TWRP）] E-042：init.recovery.usb.rc 匹配 mtp,adb 可持久修复 TWRP USB ADB
- 假设：TWRP 启动后写 `sys.usb.config=mtp,adb`，而 E-021 rc 只在 `sys.usb.config=adb` 时启动 adbd/绑定 UDC；仅增加等价 `mtp,adb` trigger 后，TWRP 应自动启动 adbd、UDC configured、Windows adb 可见。
- 支持证据：E-042 两次 Android→TWRP 循环自动 ADB 上线（约 15/16 s），无需 setprop；设备端 `sys.usb.state=adb`、UDC configured、adbd 运行；dmesg `:42`/`:51` trigger 命中；recovery sha `be7c24f3…`，vbmeta/boot 未变。见 research/NOTES-042.md、evidence e042_twrp_usb_persist.txt。
- 反证/否证条件：仅覆盖当前 TWRP 3.5.0_9-20210125/当前序列号/Windows 主机；若其他主机不识别或 TWRP 版本改变 usb 配置路径需复测；MTP 功能本身未验证。
- 影响范围：TWRP recovery ramdisk、方案 B 同私钥重签流程、后续 recovery 持久化修复。

## H-054 [INCONCLUSIVE（实机未取得运行时证据）] E-043：E-039 自研内核装入 E-042 recovery 后，设备重启进 recovery 无 ADB/USB 枚举
- 假设：把 E-039 自研 4.4.147 内核替换进 E-042 TWRP recovery（ramdisk/DTBO/vbmeta 不变），应能启动到 TWRP 并经 USB ADB 提供 shell。
- 支持证据：E-043 signed 已成功刷入 recovery（Sending OKAY 1.779s / Writing OKAY 1.643s），随后 `fastboot reboot` 能进入 Android（约 31s ADB 在线），证明 boot/vbmeta 未受影响；E-043 signed 静态 AVB verify RC=0，ramdisk/dtbo 哈希与 E-042 相同。
- 反证/局限：`adb reboot recovery` 后 >135s 无 ADB、无 fastboot，Windows PnP 无手机 USB 设备；未取得 dmesg/串口/pstore，无法区分内核早期挂起与 TWRP 未拉起 USB。设备当前不可达，需用户强制重启回 Android。
- 影响范围：P3 自研内核最小启动；需恢复 E-042 recovery 并离线比较 E-039 与 TWRP 内核的启动关键配置/驱动。

## H-055 [HYPOTHESIS / 候选已准备，NOT_RUN] E-044：stock-config 自研内核 E-007 装入 E-042 TWRP recovery 应能启动并自动 ADB
- 假设：E-043 无 ADB 可能由 E-039 的 FTS_V2_2/ZTE touch 或其他新增驱动导致；使用与 stock/TWRP 配置几乎一致（`CONFIG_TOUCHSCREEN_ADAPTIVE=y`、无 FTS_V2_2/STK3X3X/MIR3DA）的 E-007 自研内核替换进同一 TWRP recovery，应能启动到 TWRP 并经 USB ADB 提供 shell。
- 支持证据：TWRP 内核内嵌 IKCONFIG 与 stock 完全一致（108,482 B / 3296 项）；E-007 配置相对 stock diff 0、only_stock 2（disabled 符号）、only_e007 13（disabled 符号），保持 ADAPTIVE focaltech；E-044 signed 已静态打包并 AVB verify RC=0，sha256 `01b96b32…`。
- 反证/否证条件：刷入后 `adb reboot recovery` 180 s 内无 ADB/USB/fastboot，且 Android 重启循环不能回到已授权 Android，则 H-055 被削弱/否证，失败归因转向 E-007 内核本身或 boot header 封装字段。
- 影响范围：P3 自研内核最小启动；设备恢复后执行。

## H-056 [HYPOTHESIS / 静态与离线原型，runtime NOT_TESTED] 可利用 misc BCB 实现启动失败计数后的 recovery fallback
- 假设：Android/Magisk 早期启动脚本在连续 N 次未完成 `sys.boot_completed=1` 后，向 `misc` 写入 Android BCB 命令 `boot-recovery` 并重启，stock U-Boot 的 `get_recovery_message()` 会读取并启动 recovery 分区（E-042 TWRP 自动 ADB）。
- 支持证据：Pi 上 uboot 备份 strings 含 `bootcmd=cboot normal`、`bootdelay=0`、`get_recovery_message`、`set_recovery_message`、`boot-recovery`、模式列表 `recovery, fastboot, dloader, charge, normal, vlx, caliberation.`；设备 misc 首 2 KiB 当前为 0；TWRP `/tmp` 已验证 32 B BCB 块编码回读 `boot-recovery`；离线 Magisk 模块已写（`device/rescue/qin2pro-rescue/`）。
- 反证/否证条件：安装后受控失败启动达到阈值，设备仍进入 Android 或 U-Boot 忽略 `boot-recovery`，则 H-056 被否证。
- 局限：用户态计数覆盖不到内核早期挂起、/data 挂载失败、TWRP 自身挂起；Uboot 备份 strings 未见 `bootcount`/`altbootcmd`，bootloader 级计数需改造 U-Boot 并写 uboot/uboot_bak。
- 影响范围：Qin 2 Pro 启动恢复机制；P3/P4 实验安全网；不修改 boot/recovery/vbmeta。

## H-057 [HYPOTHESIS / NOT_RUN] E-045：magic64/difftool 签名保持法可让 Qin stock SPL 接受补丁后的 U-Boot，并可作为低风险验证路线
- 假设：对 Qin U-Boot（508,100 B sha256 `bb88da21…`）使用 TomKing062 的 magic64 + difftool 保留原 payload 与 DHTB 签名，仅追加运行时 patch shellcode/patch_data 并修正长度/证书结构；stock SPL 的签名校验仍通过，补丁在 U-Boot 运行时生效。
- 支持证据：公开 UMS9620/T820 fused 设备实测 magic64/difftool 在 stock SPL 下 CONFIRMED WORKING；UMS9230 先例用同类方法绕过 root_of_trust/AVB；Qin U-Boot 同样含 `sprd_verify_cert`/`sprd_verify_img`/`sprd_secure_check`/`sprd_dl_verify`/`sprd_rsa_verify` 字符串，DHTB 结构与 magic64 预期一致（mImgSize@0x30、footer/cert 0x254）。
- 反证/否证条件：零补丁 magic64 输出经 BROM 作为 FDL2 RAM-only 加载时不被接受，或 magic64 结构校验报错，或设备端 `sprd_verify_*` 对扩展后长度/证书校验失败，则 H-057 被否证或需改用 bsp_sign_fxxker/SPL 路线。
- 影响范围：U-Boot 自定义/AVB 旁路/开机计数 fallback 的前置；当前仅离线生成，未刷写。

## H-058 [CONFIRMED（运行时，Windows fastboot + TWRP ADB）] E-046：battery-adapt-fun 边界/NULL 保护足以让 stock-config 自研内核启动 recovery
- 假设：E-044 的启动失败由 `sprdbat_probe` 对 `sprdbat_bat_fun[1]` NULL 调用导致；仅增加边界/NULL 保护后，同一 stock-like E-007 配置内核可启动 TWRP 并自动 ADB。
- 支持证据：E-046 Image sha `f71d7d6e…`，config 与 E-007 diff 0；signed recovery `cdb1bb49…` 刷入后 TWRP 3.5.0_9-20210125 启动，adb `qin2pro recovery` 在线；dmesg `[0.928805] unsupported battery-adapt-fun 1, skip`；第二次冷启动成功；见 research/NOTES-048.md、evidence e046_boot.txt。
- 反证/局限：触摸驱动仍因 DT compatible 不匹配（`adaptive-touchscreen` vs `focaltech,fts`）未注册；电池变体识别未恢复；未做完整 P4 功能验证。
- 影响范围：P3 最小启动门槛达成；后续 P4 触摸/电池/电源调试可在 recovery+ADB 上进行。

## H-059 [CONFIRMED（运行时，TWRP ADB + 用户目视）] E-047：启用 FTS V2_2 驱动可恢复 Qin 2 Pro 的 TWRP 触摸
- 假设：E-046 触摸未注册因 `adaptive-ts` 只匹配 `adaptive-touchscreen` 而 stock DT 节点为 `focaltech,fts`；在 E-046 基础上仅启用 stock 血统 FTS V2_2 驱动（补丁 0005..0010）即可 probe 并产生真实触摸事件。
- 支持证据：E-047 Image sha `410891e6…`，config 相对 E-046 仅启用 ZTE_TOUCHSCREEN/TS_FIRMWARE/FTS_DIRECTORY/FTS_V2_2；signed recovery `aa037eef…` 刷入后 TWRP ADB 在线；`/proc/bus/input/devices` 出现 `fts_ts` event0，`fts_driver_info` IC ID `0x8622`；IRQ 67 计数 0→210，`getevent` 392 行含 210 条 ABS_MT_POSITION 与 24 条 BTN_TOUCH，用户目视确认 TWRP 触摸有反应；见 research/NOTES-049.md、evidence e047_touch.txt。
- 反证/局限：仅 recovery/TWRP 验证；Android/HAL 触摸、多点、手势、suspend/resume 未测；固件升级文件缺失（len 0）；`IRQs are inconsistent` 警告仍在但 GPIO IRQ 67 正常触发。
- 影响范围：P4 触摸子系统恢复（recovery 环境）；后续可在 Android 环境验证触摸完整功能，boot 仍未修改。

## H-060 [CONFIRMED（运行时，TWRP ADB）] E-048：补回 battery-adapt-fun weike/tianmao 分支可恢复 stock 电池识别与充电行为
- 假设：E-047 的 `unsupported battery-adapt-fun 1, skip` 是因 `sprdbat_bat_fun[1]` 为空；在 E-047 上仅应用补丁 0018 后，GPIO17=0 的本机应走 tianmao 分支，使用普通 `rint`/`ocv-tab-vol` 并保持正常充电。
- 支持证据：E-048 Image sha `f78b7200…`、signed recovery `cd2b0df9…` 刷入 recovery 后 TWRP ADB 在线；dmesg `[0.933828] this is tianmao battery`、`[0.934201] sprdbat: rint:281`、`[0.934231] ocv_tab_size:21`，无 `unsupported battery-adapt-fun`；`power_supply` capacity=96/status=Charging/health=Good/current_now=107000/voltage_now=4230000/temp=283；见 research/NOTES-050.md、evidence e048_battery.txt。
- 反证/局限：weike 分支（GPIO=1、`rint-weike`/`ocv-tab-vol-weike`）未在实机触发；仅 recovery/TWRP 与短时充电观测；未做长时间充电曲线、JEITA 温控、关机充电、suspend/resume 与 Android HAL 验证。
- 影响范围：P4 电池/电源子系统恢复（recovery 环境）；boot 仍未修改。

## H-061 [CONFIRMED（运行时，TWRP ADB）] E-049：在 E-048 上启用 AW87339 main+receiver 驱动可完成两路 PA probe 并读取 chip id
- 假设：E-048 的 stock-like 配置未启用 `CONFIG_SND_SOC_AW87339`，虽然 I2C 5-0058/5-0059 节点存在但无驱动绑定；追加补丁 0002..0004 并仅增加该配置后，两路 AW87339 应 probe 成功、读出 chip id 0x39，且不破坏 TWRP/ADB/触摸/电池。
- 支持证据：E-049 Image sha `7fcb65c0…`、signed recovery `35461538…` 刷入 recovery 后 TWRP ADB 在线；boot1 dmesg `[0.895121]`/`[0.901462]` 两路 `AW87339 chipid=0x39`，`[1.006268] headset_detect_probe success`，board hook 执行 `aw87339_l/r spk off`/`aw87339_l receiver off`；`5-0058/driver -> aw87339_pa_receiver`、`5-0059/driver -> aw87339_pa`；boot2 冷启动重复成功；见 research/NOTES-051.md、evidence e049_audio.txt。
- 反证/局限：仅 probe/chip-id/绑定，未验证实际出声、音频通路、PA 模式切换、固件加载或 Android HAL；TWRP 无混音/播放工具，功能音频 NOT_TESTED。
- 影响范围：P4 音频子系统 recovery 环境驱动绑定；后续可评估功能测试与 Android HAL；boot 仍未修改。

## H-062 [CONFIRMED（运行时，TWRP ADB）] E-050：把 `CONFIG_LEDS_SPRD_BLTC_RGB` 从 `m` 改为 `y` 可使 BLTC RGB LED 驱动内建并在 TWRP 下注册 6 个 LED class 设备
- 假设：E-049 下 `/sys/class/leds` 为空是因为 stock 配置将 `CONFIG_LEDS_SPRD_BLTC_RGB` 设为 `m` 而仅构建 Image 未载入模块；改为 `=y` 后驱动应内建 probe 并可通过 sysfs brightness 控制，且不破坏既有子系统。
- 支持证据：E-050 Image sha `5bd15b0d…`、signed recovery `4c4aa081…` 刷入 recovery 后 TWRP ADB 在线；`/sys/class/leds/` 出现 red/green/blue/red_bl/green_bl/blue_bl；blue 100→0 与 green 50→0 均回显并触发 dmesg enable/work_for rgb!/disable；boot2 冷启动复现；见 research/NOTES-052.md、evidence e050_led.txt。
- 反证/局限：未目视确认灯珠发光；仅 blue/green 写入；未测闪烁属性与 Android lights HAL；仅 recovery/TWRP；stock 配置原为模块。
- 影响范围：P4 LED/PMIC 子系统 recovery 环境驱动注册与控制路径；后续可做目视确认与 Android HAL；boot 仍未修改。

## H-063 [CONFIRMED（运行时，TWRP ADB）] E-051：E-050 TWRP 下 sensorhub 停在 SHUB_BOOT 是因 PM_SYS CM4 未启动；经 /proc/pmic 加载 pm_sys 并 start 后 SIPC 可用，正确设置无尾换行固件参数并 op_download 可加载 3 路传感器固件，加速度计 IIO 可采到真实样本
- 假设：`mcu_mode=0` 与 `sbuf-6-4 not ready to write` 不是 sensorhub 驱动缺失，而是 PM_SYS CM4 固件未加载/未启动；启动 CM4 并设置固件参数后 `op_download` 可完成，handle 1 启用后 IIO buffer 输出真实加速度。
- 支持证据：E-051 运行时 dmesg（`sprd_cproc_native_arm_start:start over`、SIPC `smsg_ch_open channel 6-22/6-5/6-6/6-4 success`、`CM4 Version ... SV:543`、mc3416/light_stk3339/proximity_stk3339 `init sensor success`），state `mcu_mode=2`、`version=543`；IIO 4×40 B 记录 x/y/z 浮点与 10ms 时间戳（z≈9.83–10.16 m/s²）；见 research/NOTES-053.md、research/evidence/2026-12-23/e051_sensorhub.txt。
- 反证/局限：仅 TWRP；light/prox 数据路径未验证；mag/gyr/prs 未加载；校准数据未加载；重启后运行时配置不保留；未测 Android HAL/suspend-resume。
- 影响范围：P4 sensorhub 子系统 recovery 环境启动链与加速度计数据路径；后续需定位正常启动时的 PM_SYS 启动者/固件加载方式并补测 light/prox/Android HAL；boot 未修改。

## H-064 [CONFIRMED（运行时，TWRP ADB）] E-052：在 TWRP ramdisk 中加入 oneshot 服务脚本即可在每次冷启动自动加载 PM_SYS CM4/sensorhub（无需手工 /proc/pmic 操作）
- 假设：E-051 的 manual 启动步骤可固化为 TWRP ramdisk 的 /sbin/qin2pro_sensorhub.sh 并在 init.recovery.usb.rc 的 on boot 启动；每次冷启动应自动 mcu_mode=2/version=543/传感器固件加载成功，且不影响既有 FTS/AW87339/电池/LED。
- 支持证据：E-052 signed recovery `905fbc87…`（41,943,040 B，AVB verify RC=0）刷入 recovery；两次冷启动 dmesg 809/1269/1285/1306/1315/1358 与 2248/2707/2723/2744/2753/2796 显示 `qin2pro_sensorhub` service 自动 start→CM4 Version SV:543→三路 init sensor success→exit 0；mcu_mode=2、version=543、hwsensor_id acc/prox/light=1；IIO 160 B sha `b80687fd…` z≈9.82–10.13；fts_ts/AW87339/tianmao/LED 回归保持；见 research/NOTES-054.md、evidence e052_sensorhub_autostart.txt。
- 反证/局限：仅 TWRP recovery；light/prox 数据路径未验证；服务 oneshot 无失败重试；未测 Android boot/HAL/suspend-resume。
- 影响范围：P4 sensorhub 启动持久化（recovery）；后续正常 Android 启动路径由 vendor.modem_control 负责，仍需验证；boot 未修改。

## H-065 [CONFIRMED（运行时，TWRP ADB；数据通路）] E-053：E-052 自动启动后 light(handle 5)/prox(handle 8) 的 40 B HAL_SEN_DATA 可进入 IIO buffer
- 假设：E-052 已使 sensorhub 进入 mcu_mode=2/version=543；此时通过 `enable` 启用 handle 5/8，应产生完整 40 B `HAL_SEN_DATA` 事件；配置 IIO trigger/buffer 后应能在 `/dev/iio:device1` 读取 40 B 记录（而非仅 logctl 日志）。
- 支持证据：logctl dump 得到 handle 5/8 的 40 B 事件（`data[0]=129,data[1]=32`；light bytes 8..23 全 0；prox floats 5.0/0.0/9.0/0.0）；设置 trigger=`SPRDSensor-dev1`、length=4、buffer enable=1 后 `dd bs=40` 各得 1 条 40 B：`iio_light_e053.bin` sha `34bdb633…`（ts 1681166000）、`iio_prox_e053.bin` sha `184370c6…`（ts 1707518000），且无 `active_scan_mask = NULL` 警告；见 research/NOTES-055.md、research/evidence/2026-12-23/e053_light_prox.txt。
- 反证/局限：light 值全 0（含 backlight 255 尝试）；prox 数值物理含义未确认；raw_data3/raw_data4 sysfs 不可用；仅 TWRP 运行时，未做物理刺激、持续采样、Android HAL 或 suspend/resume。
- 影响范围：P4 sensorhub light/prox 数据通路（recovery）；修正 E-051 的 light/prox IIO 0 B 为当时读取条件/时机问题，非驱动路径不存在；后续需做物理刺激验证。

## H-066 [CONFIRMED（运行时，TWRP ADB）] E-054：battery_charging_enabled sysfs 可双向停止/恢复充电并驱动 fan54015 reg0 切换
- 假设：在 E-052/E-053 的 TWRP 运行态下，`/sys/class/power_supply/battery/battery_charging_enabled` 可写且双向生效：写 0 使 status 转 `Not charging`、dmesg 出现 `battery charging enabled 0`/`sprdbat_stop_charge`、fan54015 reg0 `208/d0`→`192/c0`；写 1 恢复 `Charging`、dmesg `battery charging enabled 1`/`sprdbat_start_charge`、reg0 恢复 `208/d0`。
- 支持证据：写 0 后 `write0_poll.txt` 15/15 s status=Not charging；`dmesg_charge_events_e054.txt:3-8` 显示 enabled 0 → event 0x12 → stopflags 0x200 → stop_charge；`dmesg_full_e054.txt:464,702` reg0 208/d0→192/c0；写 1 后 `write1_poll.txt` 15/15 s status=Charging；`dmesg_charge_events_e054.txt:18-38` 显示 enabled 1 → event 0x13 → clear_stopflags → start_charge；`dmesg_full_e054.txt:1064` reg0 恢复 208/d0；见 research/NOTES-056.md、research/evidence/2026-12-23/e054_charge_control.txt。
- 反证/局限：仅 TWRP recovery 运行时，未真插拔/长时充电/JEITA/关机充电/Android power HAL/suspend-resume；只测该属性，`charging_enabled` 与 `input_current_limit` 等未测；窗口内 capacity 90→89 受屏幕常亮等影响。
- 影响范围：P4 电池/充电控制路径（recovery）；后续做长时充电与温度边界验证；boot 未修改。
## H-067 [CONFIRMED（运行时，TWRP ADB）] E-055：sprd_backlight pwm_bl brightness 0..255 与 bl_power sysfs 控制路径生效
- 假设：E-052/E-050 TWRP 运行态下，`/sys/class/backlight/sprd_backlight/brightness` 写 0/1/64/128/255 应读回同值且每次 dmesg 出现 `backlight: pwm_bl: brightness = N`；写 256 应钳到 max 255 并 warning；`bl_power` 写 1 应 dmesg brightness=0，写 0 恢复 255。
- 支持证据：E-055 序列 rc 全部 0；brightness 0/1/64/128/255 → actual/brightness 同比且 dmesg `[4678.848623]`/`[4679.119539]`/`[4679.297189]`/`[4679.526216]`/`[4679.764298]` `pwm_bl: brightness = 同值`；256 → `[4680.042111] warning: brightness 256 > max_brightness 255` 并钳 255；bl_power 1 → `[4680.245927] brightness = 0`，0 → `[4680.532066] brightness = 255`；最终恢复 brightness=255/bl_power=0。见 research/NOTES-057.md、research/evidence/2026-12-23/e055_backlight.txt。
- 反证/局限：仅 TWRP 运行时；未目视灯珠/屏幕、未读 PWM 占空（debugfs pwm 不可用）；actual_brightness 无 get_brightness 时返回 props.brightness 非硬件反馈；未测 Android display HAL/suspend-resume。
- 影响范围：P4 display/backlight sysfs 控制路径（recovery）；后续可做目视/PWM 占空与 Android HAL 验证；boot 未修改。
## H-068 [CONFIRMED（运行时，TWRP ADB）] E-056：CONFIG_SPRD_VIBRATOR=y 注册 timed_output、驱动 PMIC 0xeb4 并产生物理振动
- 假设：E-050 基线仅启用 `CONFIG_SPRD_VIBRATOR=y` 后，`sprd_vibrator` 应以 `sprd,sc2721-vibrator` 匹配 runtime DTB `vibrator@eb4`，注册 `/sys/class/timed_output/vibrator/enable`；写毫秒值应清除 PMIC 0xeb4 bit8/bit9（LDO_VIBR_PD/SLP_LDOVIBR_PD_EN）、启动 hrtimer 并到期恢复；马达应产生可由 CM4 加速度计观测的物理振动。
- 支持证据：E-056 signed recovery `bd31e489…` 刷入后 TWRP ADB 在线，节点存在且只有 `enable`；write 2000 → t0_ns=1979048577、t200ms=1736072308、t2300ms=0，write 0 → 0；value probe 500/1000 正比，3000 溢出为负，16000/20000 同为约 2.094e9（clamp 15000）；regmap 0xeb4 `000003b4`→`000000b4`→`000003b4`；手动启动 sensorhub 后 IIO baseline（2000 B）vs 振动（6000 B）最大均值偏差 5.624 m/s²、100ms 窗平均偏差升至 5.32 m/s²；第二次冷启动回归触摸/AW87339/tianmao 电池/LED 保持；见 research/NOTES-058.md、research/evidence/2026-12-23/e056_vibrator.txt。
- 反证/局限：仅 TWRP recovery；get_time 返回 int 对 >2.147s 溢出属既有接口行为；物理振动仅第一次启动手动 sensorhub 后测量；未测 Android HAL/framework、suspend-resume、长时连续振动、电流/功耗；E-056 未包含 E-052 ramdisk 自启。
- 影响范围：P4 vibrator（recovery）；后续可合并 E-052 ramdisk 自启并做 Android HAL/长时稳定性验证；boot 未修改。
## H-069 [REFUTED（E-059 对照，TWRP ADB）] E-057 的 hw_ptr 慢速由 E-056 自研内核改动造成
- 假设：E-057 在 E-056 自研内核上测得 hw_ptr ~2,932 frames/s（48 kHz 6.1%）的慢速，是 E-056 自研内核改动引入的回归；原厂 #2 内核同条件应正常（~48000 frames/s）。
- 支持证据（若成立）：E-057 的 hw_ptr t1..t6 4320/8240/12160/13120/17200/21120，6 s 仍 RUNNING；见 research/NOTES-059.md。
- 反证：E-059 原厂 #2 内核 + 同 E-042 TWRP ramdisk 同 v2 脚本 2,509 frames/s（5.2%），同量级同症状；E-056 vs 设备 config 27 key 差无音频项；见 research/NOTES-060.md、research/evidence/2026-12-23/e057_e059_audio_slow.txt。→ 该假设被 E-059 对照 REFUTED。
- 影响范围：P4 音频/内核 bring-up；后续不再从 E-056 内核差异找根因，转向 TWRP 环境/共享音频栈（clk_audif/DMA/pointer 等）。
## H-070 [CONFIRMED（E-059 对照，TWRP ADB）] 原厂 #2 内核同条件复现同量级 hw_ptr 慢速（非 E-056 内核回归）
- 假设：设备原厂 #2 内核（`d8fd3603…`）+ E-042 TWRP ramdisk（signed `00fe6cbf…`）同条件播放 1 kHz 48 kHz WAV，将复现 E-057 同量级慢速（~2,500–3,000 frames/s）→ 慢速出在 TWRP 环境/共享 stock 音频栈，不是 E-056 自研内核改动。
- 支持证据：E-059 hw_ptr t1..t6 2480/5280/8000/10960/13760/16480，2,509.0 frames/s（48 kHz 5.2%），state 全 RUNNING，dmesg vbc_hw_params/vbc[0].rate=48000/aw87339 spk on；vs E-056 2,931.9 frames/s（6.1%）。见 research/NOTES-060.md。
- 反证/局限：两次同用 E-042 TWRP ramdisk，未换原厂 ramdisk/正常 Android；hw_ptr 非频域测速；17% 差异不能称完全相同；根因未定。
- 影响范围：P4 音频；下一轮查 TWRP 内时钟/DMA/pointer，音频声测仅 10:00–12:00/19:00–23:00。

## H-071 [REFUTED（E-060 对照，Android GSI）] E-057/E-059 的音频 hw_ptr 慢速来自 TWRP 环境/ramdisk
- 假设：E-057/E-059 的 hw_ptr 慢速由 TWRP 环境（E-042 TWRP ramdisk/recovery）引起；正常 Android 11 GSI 原厂 #2 内核（无 TWRP）同条件应恢复正常 ~48,000 frames/s。
- 支持证据（若成立）：E-057 与 E-059 均用同一 E-042 TWRP ramdisk 且都 2–3k frames/s，见 research/NOTES-059.md、NOTES-060.md。
- 反证：E-060-B 正常 Android 11 GSI 原厂 #2 内核（无 TWRP）同条件 hw_ptr 3040→17440/6.20s=2,322.6 frames/s（48k 4.8%），与 E-059 2,509.0（5.2%）同量级 → 假设 REFUTED；见 research/NOTES-061.md。
- 影响范围：P4 音频；不再从 TWRP 环境/ramdisk 找根因，转向共享 stock 4.4.147 音频栈（含时钟门控/DMA、物理寄存器未读）；声测仅 10:00–12:00/19:00–23:00；boot 未改。

## H-072 [INCONCLUSIVE（E-061 中止）] out-of-tree syscon 调试模块可读 AON APB/PMU APB/VBC 寄存器，判定音频时钟门控
- 假设：E-057/E-059/E-060 的 48k PCM 慢速来自运行时音频时钟门控/寄存器状态；用 out-of-tree 只读模块经 syscon regmap 读 AON APB、PMU APB 与 VBC 寄存器可判定。
- 支持证据（若成立）：AON_APB_EB0 的 VBC/AUDIF/AUD_EB 门控位若播放时为 0。
- 反证：E-061 模块构建并 insmod 成功，但 /proc/qin2pro_audioreg 全量读 30s 超时后设备 ADB 失联，无寄存器数据 → 未验证，实验中止；见 research/NOTES-062.md。
- 影响范围：P4 音频；禁止再全范围 regmap dump；恢复后改单寄存器小范围读；声测仅 10:00–12:00/19:00–23:00；boot 未改。
- E-063 静态补充（C-128）：DMA 1-stage 参数、pointer 折算、AUD_DAC_CTL 48k 写值、clk_audif consumer 四条路径均复算自洽，不能解释 ~1/16 慢速；H-072 的 AON APB 门控/寄存器仍为待验证候选。见 research/NOTES-064.md。
- E-064 静态补充（C-129）：E-057 v2 t3 VBC dump 的 VBC_ENABLE_CTRL=0x303、CHN_EN=3、DAC_SRC_CTRL=0、DAC01_FIFO_LVL AF/AE=80/240、FIFO_STS bit18=0 全部符合驱动预期 → 未发现使能位缺位，不改变 H-072 待验证状态。见 research/NOTES-065.md。

## H-073 [REFUTED（E-066 运行对照；保留“无 DMA period 回调”观测）] E-057 音频慢速 = DMA period 回调缺失 + 1Hz /proc status 读的 hw_ptr 刷新/twake 唤醒测量假象
- 假设：E-057/E-059/E-060 音频慢速来自 sprd_pcm_dma_buf_done 从未被调用（无 DMA period 回调）且 1Hz 的 /proc/asound/card0/pcm0p/sub0/status 读调用 snd_pcm_update_hw_ptr 并通过 runtime->twake wake_up 写线程，每次读放行约一个 buffer（4160 帧）→ hw_ptr 曲线是测量副作用。
- 支持证据（若成立）：全部 playback 日志 0 条 `DMA Callback CALL`（SP_AUDIO_DEBUG_BASIC 默认开、首次回调必打、cb_called 每次 hw_params 重置）→ 6s 未回调；pcm_native.c:756-757→pcm_lib.c:228-230→:2057-2059 的唤醒链；E-057 v2 步差 +3920/+3920/+960/+4080/+3920 总 16,800≈4×4160；6s RUNNING/tinyplay.log 0B 与 2s timeout 应 -EIO 矛盾。见 research/NOTES-066.md。
- 可证伪/局限：设备恢复后不读 /proc 播放若仍正常或更快 → 推翻；若 ~2s -EIO 且 /proc/interrupts sprd_dma 0 → 支持。纯离线，无 interrupt 计数/无读对照/未读物理寄存器。
- 影响范围：P4 音频；待设备恢复（用户长按 ~10s）验证；声测仅 10:00–12:00/19:00–23:00；boot 未改。
- E-066 结果（2026-12-23 19:08–19:53，见 research/NOTES-067.md）：run1 不读 status 5 s tinyplay 仍存活（ALIVE_AFTER_5S yes、WAIT_RC=143、tinyplay.log 0 B）→“无 status 读约 2 s -EIO 退出”预测 REFUTED（ALSA 部分写返回 xfer + tinyplay -E 的 pcm_wait(-1)）；hifreq2 ~9–10 Hz 轮询 9,391.4 frames/s；pollbusy 紧轮询 4.000 s WAV 于 4.008 s 播完（47,900.7 frames/s，48 kHz 的 99.79%）。“0 条 DMA Callback CALL、sprd_dma IRQ 0”的运行观测保留，慢速机制改述为缺唤醒下的轮询节流，见 H-074/C-131/C-132。

## H-074 [CONFIRMED（E-066 运行对照）] E-057 系列音频慢速 = 缺 period 唤醒下的外部 /proc status 轮询节流；48 kHz 硬件路径实时正常
- 假设：AON DMA 无 interrupts → DMA 完成回调/period_elapsed 不发生 → ALSA 写端只在外部 status 读更新 hw_ptr 并 twake 唤醒后前进；因此低频 status 轮询表观为 2.3–2.9k frames/s，紧轮询恢复 48 kHz。
- 支持证据：E-066 run1 不读 status 5 s 仍存活（ALIVE_AFTER_5S yes；WAIT_RC=143；原 H-073 的 ~2 s -EIO 预测被反证）；hifreq2 ~9–10 Hz 轮询 9,391.4 frames/s；pollbusy 紧轮询 4.000 s 音频 4.008295 s 播完（47,900.7 frames/s，99.79%）；全程 0 条 DMA Callback CALL、sprd_dma IRQ 0；hw_params 48000/S16_LE/2ch/period 1040/buffer 4160；codec AUD_DAC_CTL=0x03f1。见 research/NOTES-067.md、C-131。
- 反证/局限：无听感/声学测量；AON DMA 无 interrupts 为 DT/驱动源码推断（C-132）；pollbusy 仅测试 workaround；未验证原厂 Android HAL 行为。
- 影响范围：P4 音频；E-057/E-059/E-060 慢速解释；后续查原厂 HAL 或设计不依赖 period 唤醒的客户端/唤醒路径；声测仅 10:00–12:00/19:00–23:00；boot 未改。

## H-075 [CONFIRMED（E-067 静态 + E-068 运行）] 原厂 32-bit Qin 音频 HAL 以 MMAP+NOIRQ 时间戳轮询规避缺 period 唤醒；E-057/E-059/E-060 慢速属于 tinyplay 默认非 MMAP 阻塞写路径
 - 假设：`audio.primary.sp9863a.so` 的 `out_write` 以 `PCM_MMAP|PCM_NOIRQ|PCM_MONOTONIC` 打开 PCM，使用 `pcm_get_htimestamp`/`pcm_set_avail_min`/`usleep`/`pcm_mmap_write` 轮询写入，不依赖 AON DMA 的 period 唤醒；tinyplay 默认 flags=PCM_OUT 且无 NOIRQ，走非 MMAP 阻塞 ioctl，因此受缺唤醒节流。
 - 支持证据：`out_write` 5 处 `pcm_open` 的 r2 均 `0xb`（0x22b5e/0x22c36/0x23312/0x2389e/0x23f2a）；无 `pcm_write`/`pcm_writei`，5 处 `pcm_mmap_write`、1 处 `pcm_get_htimestamp`、3 处 `pcm_set_avail_min`、7 处 `usleep`；`audio_hw.xml` `interrupt_playback_support=false`；tinyalsa `src/pcm.c:460-469` NOIRQ 设置 `SNDRV_PCM_HW_PARAMS_NO_PERIOD_WAKEUP`；tinyplay `-M` 不加 NOIRQ、`-E` 只设 eos；E-066 紧轮询 99.79%。见 `research/NOTES-068.md`、C-133/C-134。E-068 运行确认：自建 tinyalsa 客户端 flags=0xb（PCM_MMAP|PCM_NOIRQ|PCM_MONOTONIC）、avail_min=1024，播放期间不读 /proc/asound/status，在 E-056 TWRP 上 192,000 帧写入 4.034968 s（47,584.0 fps，99.13%；总 4.191714 s），rc=0，无 DMA Callback CALL、sprd_dma IRQ 0；见 `research/NOTES-069.md`、C-135。
 - 反证/局限：静态分析，未运行 vendor HAL；只完整扫描 `out_write`；未观察音频策略最终 PCM 配置/offload 选择；无听感/声学测量。
 - 影响范围：P4 音频；原厂 HAL 已规避 period 唤醒，内核侧无需为该 HAL 增加唤醒路径；TWRP 下播放工具需使用 MMAP+NOIRQ/轮询客户端（修改前另析/授权）。

## H-076 [HYPOTHESIS] gpio-keys 四键的物理按下会在 /dev/input/event1 产生对应 EV_KEY，并能被 TWRP/Android 消费
 - 假设：Power、Voice(KEY_SOUND)、Volume Up、Volume Down 任一实体键按下时，input1/event1 产生与 DTS 键码一致的 EV_KEY press/release；TWRP 及 Android 可在其输入路径中接收/消费。
 - 支持证据：E-069 已确认驱动 probe、input1/event1 注册、`getevent -pl` 四键能力与 DTS 一一对应；四键均 `gpio-key,wakeup`。见 `research/NOTES-070.md`、C-136。
 - 反证条件：按键不产生事件、产生不同键码、事件无法被 `getevent` 读取，或 TWRP/Android 不消费预期键。
 - 影响范围：P4 硬件按键；需人工短按音量加/减、语音键并采集 `getevent -lt /dev/input/event1`；电源键可能改变界面/息屏，单独确认。

## H-077 [REFUTED（E-070 静态 CRC 核对；未执行 insmod）] E-056 可在 CONFIG_MODVERSIONS=y 下直接加载 stock vendor WCN 模块
 - 假设：E-056 自研 4.4.147 内核可直接 insmod stock vendor `sprdwl_ng.ko`、`sprdbt_tty.ko`、`sprd_fm.ko` 并运行。
 - 支持证据（若成立）：三者 vermagic 均为 `4.4.147 SMP preempt mod_unload modversions aarch64`；WCN 相关符号名在 E-056 `/proc/kallsyms` 均存在；E-056 与 stock config 无 module/lock/WCN 差异。
 - 反证：E-056 Module.symvers 与模块 `__versions` 对比，sprdwl_ng 82/164、sprdbt_tty 40/70、sprd_fm 24/55 个 CRC 不一致（含 module_layout），CONFIG_MODVERSIONS 加载必拒绝；stock #2 Image 含全部模块 CRC，E-056 Image 不含这些 CRC。见 C-137/C-138、`research/NOTES-071.md`。
 - 影响范围：P4 Wi-Fi/蓝牙/FM；不能直接把 stock vendor 模块加载到 E-056；不得 force-load/关闭 modversions。下一步需找 ABI 更匹配的 4.4.147 源码树或基于 E-056 自建 WCN 驱动/模块。

## H-078 [CONFIRMED（E-071 接口只读盘点）] E-056 自研内核具备相机与 modem/SIPC 的内核接口（设备节点与驱动绑定层）
 - 假设：E-056 4.4.147 recovery 内核已为相机与 modem/SIPC 建立内核设备接口；反证条件为相机 misc 节点缺失、dcam/jpeg/cpp/vsp 无驱动绑定，或 SIPC 无绑定/无 spipe_lte 与 seth_lte 接口。
 - 支持证据：E-071 只读观测到相机 `/dev/sprd_image`/`sprd_cpp`/`sprd_sensor`/`sprd_jpg`/`sprd_vsp`/`ion` 与 dcam/jpeg/cpp/vsp/iommu 驱动绑定；SIPC 四个平台节点绑定 `sipc`，存在 spipe_lte0..14、spipe_wcn0..15、stty_lte0..31、seth_lte0..7（0/1 down）。见 C-139/C-140、`research/NOTES-072.md`。
 - 反证/局限：这是接口层确认，不等于相机/ISP 实际取帧、modem 固件/驻网/通话/数据可用；这些数据通路仍 NOT_TESTED。
 - 影响范围：P4 相机/modem 的内核入口已具备；下一阶段需在 Android GSI 下做 HAL/硬件数据通路验证。

## H-079 [REFUTED（E-072 构建 + 静态 CRC）] 用 stock #2 提取 config 重建可对齐 vendor WCN 模块 modversions CRC
 - 假设：E-070 中 vendor WCN 模块（sprdwl_ng/sprdbt_tty/sprd_fm）对 E-056 Module.symvers 的 mismatch 是由 E-056 config 与 stock #2 config 的差异造成，改用 stock #2 config 重建即可对齐。
 - 支持证据（若成立）：E-056 与 stock 的 27 个 config key 差异本不含 WCN/module/lock 项；stock #2 Image 含三个模块的全部 CRC；stock #2 正常运行时三模块 Live。
 - 反证：E-072 用 stock #2 config + 必需 `CONFIG_SND_SOC_AW87339=y` 重建成功，其 Module.symvers 与 E-056 共有 8,270 个符号且 crc_diff 0，module_layout 两侧均 0xe76c9f7d；vendor 三模块 mismatch 数完全不变（24/55、40/70、82/164）。见 C-141、`research/NOTES-073.md`、`research/evidence/2026-12-24/e072_stockcfg_crc_compare.txt`。
 - 影响范围：P4 WCN 模块路线；不再以 config 对齐 CRC 为方向；剩余差异指向源码树/核心 ABI 布局（未定位到具体头文件/struct）。

## H-080 [CONFIRMED（E-073 TWRP 运行，probe/控制/扫描）] 公开 sprdwl_ng 源码自建 out-of-tree 模块可在 E-056 TWRP 启动 WCN 固件并注册 wlan0/phy3，完成控制与 2.4GHz 扫描
 - 假设：针对 E-056 4.4.147 构建的 Marlin2 SIPC `sprdwl_ng.ko` 在 TWRP 下挂载 /vendor 并清 carddump 状态后可加载、启动 WCN 固件、注册 wlan0/phy3，并完成 ifconfig up/down 与 scan。
 - 支持证据：E-073 中模块 4,502,840 B sha256 `143276d3…` 加载 rc=0；dmesg `WCN: finish OK!`、`after start2 ... WIFI:4`、GET_INFO chip_model 0x2332/fw_ver 28887、`iface 'wlan0' ... type 2 added`；出现 wlan0、phy3、sprd-wlan 驱动绑定、rfkill0；ifconfig up rc=0 且控制命令有响应、down rc=0；iw 6.9 静态客户端 `scan trigger` + `scan dump` 得 36,716 B / 21 BSS（固件日志 34 BSSes）。见 C-142、`research/NOTES-074.md`、`research/evidence/2026-12-24/e073_wcn_selftest.txt`。
 - 反证/局限：未测关联/认证/DHCP/数据吞吐/AP 模式/5GHz/suspend-resume/Android HAL/wpa_supplicant/BT/FM；仅 TWRP 且 /vendor 手动只读挂载；iw 合并 scan 阻塞按 iw 源码 race 注释解释，未抓包验证；原始 BSS/SSID 不入库。
 - 影响范围：P4 Wi-Fi；下一步 Android GSI/自研 boot 下验证 HAL/wpa_supplicant、关联与数据面，并扩展 BT/FM。


## H-081 [HYPOTHESIS] E-056 TWRP 在 pm_test platform（noirq suspend 后）路径存在 resume 缺陷或 USB/adbd 恢复失败
 - 假设：E-074 中 pm_test platform 触发后 ADB offline、USB bulk 不响应，是因为 platform/noirq suspend-resume 路径（或 USB gadget resume/adbd 恢复）在 E-056 4.4.147 TWRP 上未完成，而不仅是测试工具问题。
 - 支持证据（若成立）：pm_test devices 设备级 suspend/resume 完整成功；platform 测试按 suspend.c:368-369 应在 5 s 后自动 Platform_wake 并恢复 ADB；实测 USB 控制传输仍可用但 bulk 写超时，且无 dmesg。
 - 反证条件：若强制重启后 dmesg 显示 platform test 已自动 resume、adb 失败只是 adbd/USB 功能配置，或安全复测 platform 后 ADB 保持可用，则该假设减弱或被否证。
 - 影响范围：P4 电源管理/suspend-resume 与恢复链；验证需在设备恢复后先读残留 dmesg、pm_test 状态与分区哈希，再考虑串口/受控复测。
- Round 53 静态补充：device-only 测试在 `suspend.c:451-459` 不进入 `suspend_enter`；platform 测试新增 `dpm_suspend_late` → `dpm_suspend_noirq`（`suspend_device_irqs`、I2C v2/v3 noirq、genpd noirq → 首次显示域 `disp_power_off`）→ 5 s → `dpm_resume_noirq`/`dpm_resume_early`。同时期 `sprdwl_ng.ko` 已加载（E-073）为混杂因素；恢复后先抓 `/sys/fs/pstore`（ramoops DT 可用）再用 clean E-056（无模块、不挂 /vendor）A/B platform 测试。
 - Round 62 静态补充：`disp_power_off` 在普通 display runtime suspend 多次成功（dmesg_e052:2352-2357 等），只弱化“display genpd 必然死锁”；新增 PMU APB syscon hwlock 候选（`dev_runtime.dts:163-169` hwlocks=<2 1>，`syscon.c:54-60` 用 ~0U 超时且 sprd relax=ndelay(10)），若 noirq 期间被 remote CP/WCN 持有会在 regmap_update_bits 处 busy-wait；仅静态、无争用现场，详见 C-149。
 - Round 64 更正（E-081）：PMU syscon hwlock busy-wait 候选被静态否证——普通 `regmap_update_bits` 只用 `map->lock`（fast_io 时 spinlock），不调用 `map->hw_lock`；`disp_power_off` 使用普通 `regmap_update_bits`（`disp_pm_domain_sharkl3.c:61-64`），不取 hwlock。显式 `regmap_hwlock_*` 使用者存在于 audio 宏/global_dsi/USB PHY/thermal/sprd_dma，但不在 enabled noirq 回调。H-081 仍为 HYPOTHESIS；剩余候选为 5×r8p0 i2c-sprd-v2 adapter 锁、1×r9p0 i2c-sprd-v3 与 display genpd。
## H-082 [HYPOTHESIS] E-075 的 cmdline `no_console_suspend initcall_debug` 可在 platform/noirq 挂死时保留最后 PM 回调日志
 - 假设：用 E-075 signed recovery（与 E-056 仅 cmdline 不同）启动，`pm_print_times` 打印每个设备 suspend/resume 回调，console 在 suspend 期间保持激活，从而在 `pm_test platform` 挂死点前留下可由 pstore console 读出的最后一条 `calling ...`。
 - 支持证据（若成立）：`console_suspend_enabled` 默认 true、`no_console_suspend` 置 false（printk.c:2137-2145）；`initcall_debug` 使 `pm_print_times_enabled=1`（kernel/power/main.c:278-281,666）；`suspend_console()` 在 dpm_suspend_start 前、`resume_console()` 在 dpm_resume_end 后（suspend.c:449,470）；E-075 镜像产物与 AVB verify 通过（C-144）。
 - 反证条件：若挂死后重启读到的 pstore 已被 boot 日志覆盖、或即使无日志覆盖也无 suspend 回调打印、或 platform 实际已返回仅 ADB offline，则本假设被否证或 INCONCLUSIVE。
 - 影响范围：P4 电源管理/suspend-resume 取证；验证需恢复设备后 A/B（运行时 console_suspend/pm_print_times 优先，必要时刷 E-075）。

## H-083 [HYPOTHESIS] E-056 TWRP 的 pm_test platform 后 ADB offline 属 vendor 基线/TWRP 环境共因，而非 E-056 补丁回归
 - 假设：在 clean E-056（不加载 sprdwl_ng、不挂 /vendor）与 E-059 stock #2 同条件执行 pm_test platform 时，两者会表现相同（均挂死或均仅 USB/adbd 不可达）；E-056 与 stock 的 PM noirq/I2C PM 回调逻辑一致。
 - 支持证据（若成立）：E-076 静态对比 PM noirq 核心与 I2C PM 回调指令逻辑一致（C-145）；E-056 与 stock #2 的 27 个 config key 差异不含 PM/电源管理项；E-074 前 E-056 上尚未做过 stock 对照。
 - 反证条件：若 clean E-056 platform 返回且 ADB 在线，或 stock #2 同条件正常而 clean E-056 挂死，则本假设被否证。
 - 影响范围：P4 电源管理/suspend-resume；验证需设备恢复后 clean E-056 与 stock #2 A/B，配合 marker START/RETURNED 与 pstore。

## H-084 [CONFIRMED（E-079 运行时，2026-12-25）] E-078 自建 BT/FM 模块可在 E-056 上 insmod 并经平台设备 probe 注册接口
 - 假设：设备恢复后，在 E-056 TWRP（clean，不加载 vendor 模块）上 `insmod sprdbt_tty.ko` 与 `sprd_fm.ko` 成功；`wcn_bt`（compatible `sprd,wcn_internal_chip`, `ttyBT`）与 `wcn_fm`（`fm`）平台设备 probe，出现对应的 tty/rfkill 与 `/dev/fm` misc 节点，dmesg 无 ABI/符号错误。
 - 支持证据（若成立）：两模块对 E-056 `Module.symvers` 0 missing/0 mismatch，vermagic 相同，导入符号集合与 vendor 模块一致（C-146）；运行时 DT 已有 `wcn_bt`/`wcn_fm` 节点（dev_runtime.dts L5878-5895）；E-056 配置 CONFIG_RFKILL=y、CONFIG_WCN_PLATFORM=y、CONFIG_WCN_SIPC=y。
 - 反证条件：insmod 返回 unknown symbol/Invalid module format；probe 失败或未创建 rfkill/tty/misc；dmesg 显示 start_marlin/WCN 固件/通道错误。
 - 影响范围：P4 BT/FM；验证需先完成设备恢复与 clean E-056 platform A/B（避免 suspend 失败混杂），再按 E-078 下一步只读挂载 /vendor 后加载自建模块。
- E-079 静态补充：DT 必需属性全部存在；insmod 阶段仅 register notifier/rfkill/misc，不调用 start_marlin；脚本 `scripts/e079_bt_fm_insmod_test.sh`（sha256 `40eaeb51…`，NOT_RUN）已备，详见 C-147。

## H-085 [HYPOTHESIS] 低 loglevel 启动与运行时诊断开关可将 platform/noirq 挂死前的 PM 回调日志保留到 ramoops pstore
 - 假设：刷入仅 cmdline 多出 `loglevel=0 no_console_suspend initcall_debug` 的 E-080 诊断 recovery（kernel/ramdisk/dtbo 与 E-056 哈希相同），运行时先把 `/proc/sys/kernel/printk` 写为 `7 4 1 7` 再执行 `pm_test platform`，挂死后重启进入同一 E-080 recovery；因 boot 只打印 level 0 日志，32 KB ramoops console 不被新 boot 覆盖，可读出最后一条 `calling  <dev>+` 设备回调，定位挂死点。
 - 支持证据（若成立）：E-080 signed recovery 产物与 AVB verify（C-148）；`pm_print_times_enabled` 是 `initcall_debug_start/report` 的实际条件（`drivers/base/power/main.c:194-225,388-396,1331-1338`），运行时可写 `/sys/power/pm_print_times`（`kernel/power/main.c:245-281,666`）；`console_suspend` 可写（`kernel/printk/printk.c:2137-2147`）；E-056 TWRP init/init.rc 静态核查无 printk/loglevel 写入（C-149、Round 62 补充）；ramoops console 32 KB、DT 节点存在。
 - 反证条件：挂死后无法以 E-080 诊断 recovery 启动；重启后 `/sys/fs/pstore` 为空或被覆盖；pstore console 中没有 PM calling/returned 日志（或仅普通 boot 日志）→ 假设被否证/INCONCLUSIVE。
 - 影响范围：P4 suspend/resume；设备恢复后用 clean E-056 runtime marker A/B 优先，若仍挂死再刷 E-080 诊断镜像。
 - Round 62 静态补充：E-056 TWRP init/init.rc 静态不修改 printk/logd level，支持 H-085 的 boot 日志不覆盖 pstore 前提；`loglevel=0` 不阻止 KERN_EMERG(level 0) 写 console，仍有部分覆盖风险；TWRP 运行时 `/proc/sys/kernel/printk` 未上机确认。
 - Round 64 补充（E-081）：`scripts/e080_platform_diag_pstore.sh:42-45` 在 platform 测试前写 `console_suspend=0`、`pm_print_times=1`、printk `7 4 1 7`，因此 `drivers/base/power/main.c:199,218` 的 pr_info `calling/returned` 行应能进入 console/pstore；同时更正 C-149 的 hwlock 误判。仍为 HYPOTHESIS，运行时 NOT_RUN，待设备恢复后用 E-080 pstore 验证。
 - Round 65 静态补充（E-082）：原厂 boot/recovery cmdline 为 loglevel=1，`printk.c:1493,1022` 对 console 输出过滤；`scripts/e080_platform_diag_pstore.sh:42-45` 运行时会写 printk `7 4 1 7` 并设 console_suspend=0/pm_print_times=1，故可先在 clean E-056 上用现有脚本捕获 pstore，E-080 镜像的 cmdline loglevel=0 仅作为回退。watchdog 在 platform 挂死期间仍由 PF_NOFREEZE 的 CPU0 feeder 喂狗（C-151），不会自动复位。详见 `research/NOTES-082.md`、`research/evidence/2026-12-24/e082_platform_test_scope_static.txt`。

## H-086 [HYPOTHESIS] clean E-056 + e080_platform_diag_pstore.sh 运行时诊断可在长按重启后保留最后 PM calling 行（无需先刷 E-080 镜像）
 - 假设：在 clean E-056 TWRP（不加载 sprdwl_ng.ko、不挂 /vendor）上运行 `scripts/e080_platform_diag_pstore.sh`（nohup 分离），其写 console_suspend=0、pm_print_times=1、printk `7 4 1 7` 后执行 `pm_test platform`；若仍挂死，长按电源约 10 s 重启进入 Android GSI（loglevel=1），立即运行 `scripts/capture-after-reboot-pstore.sh`，可在 `/sys/fs/pstore/console-ramoops*` 读到最后一条 `calling/returned <dev>` 及 marker 的 START/ARMED（无 RETURNED），从而定位挂死回调；无需先刷 E-080 诊断镜像。
 - 支持证据（若成立）：C-150 的 platform 增量面；C-151 的解释（不自动 watchdog 复位）；C-152 的 loglevel=1 与 printk/pstore 过滤机制；`scripts/e080_platform_diag_pstore.sh` 已具备运行时开关与恢复逻辑；E-074 挂死现象可重复（待 clean 验证）。
 - 反证条件：clean E-056 platform 测试正常返回（则 E-074 挂死由 sprdwl_ng.ko/其他混杂导致，可另行归因）；e080 脚本无法写运行时 sysfs；挂死重启后 marker 无 START 或 pstore 空/被覆盖；或 watchdog 自动复位而非需长按。
 - 影响范围：P4 suspend/resume/H-081/H-085；若成立，E-080 镜像降级为回退工具，首个实机动作只读采集 + 运行时诊断。
 - Round 65 静态补充（E-082）：已确认原厂 cmdline loglevel=1、printk/pstore console 过滤与 E-080 运行时开关源码；H-086 仍为 HYPOTHESIS，运行时 NOT_RUN。
  - Round 66 补充（E-083）：已新增 `scripts/e083_parse_pm_pstore.py`（9/9 单元测试通过）按 marker+console-ramoops 自动判 RETURNED/HANG_IN_CALLBACK（列出最后未返回 calling 设备）/HANG_BEFORE_FIRST_CALLBACK/HANG_AFTER_TEST_WAIT_BEFORE_RESUME/UNKNOWN_DEBUG_DISABLED/NO_PM_EVIDENCE；`scripts/capture-after-reboot-pstore.sh` 现在复制 `/data/local/tmp` e074/e077/e080 marker 与 e080_run 原值。设备仍 offline，未实测；见 C-153、NOTES-083。
  - Round 67 补充（E-084）：新增 `scripts/e084_platform_diag_selfheal.sh`（4087 B，sha256 `7d0031a8…`，`bash -n` OK，NOT_RUN），按本机 ConfigFS/UDC（`/config/usb_gadget/g1/UDC` + `/sys/class/udc/musb-hdrc.0.auto/state` 小写 `configured`）与 `sysrq-trigger` 源码校准，在 E-080/E-083 marker 基础上增加 `sprd_wdt/info`、`pm_genpd_summary`、USB/adbd 快照及默认关闭的可选 `AUTO_REBOOT_SYSRQ=1`；`capture-after-reboot-pstore.sh` 修复 recovery 自动发现并补抓 E-084 输出。设备仍 offline；见 C-154、NOTES-084。

## H-087 [HYPOTHESIS] GPU/指纹/ALS 的 /vendor 预编译模块在 E-056 上存在与 WCN 同类的 modversions CRC mismatch，需自建/移植驱动或对齐 ABI
 - 假设：`pvrsrvkm.ko`、`microarray_fp.ko`、`tcs3430.ko` 的 vermagic 同为 `4.4.147 SMP preempt mod_unload modversions aarch64`，其 `__versions` 对 E-056 `Module.symvers`（8,272 entries，`module_layout` 0xe76c9f7d）会出现与 E-070 WCN 模块类似的 mismatch（stock #2 Image 含全部 CRC），不能直接 insmod；若成立则恢复路线为源码构建/移植或对齐 ABI，而非直接加载 vendor 模块。
 - 支持证据（若成立）：E-070 对 WCN 三模块的同类实测（C-137/C-138）；E-085 盘点三模块本体不在本地、E-056 无对应源码/配置项。
 - 反证条件：设备恢复后拉取三模块，`check_ko_crc.py` 对 E-056 Module.symvers missing=0 且 mismatch=0 → 假设被否证（可直接 insmod）。
 - 影响范围：P4 GPU/指纹/ALS 路线选择；设备恢复后先做只读拉取与静态 CRC 核对，未验证前不 insmod。

## H-088 [HYPOTHESIS] microarray_fp 与 tcs3430 不依赖 DT `status=okay` 节点实例化，而由模块 init 自建设备或 `/vendor/etc/init` 脚本触发
 - 假设：原厂 Android 9 已加载 `microarray_fp`（SPI+platform，`mas_plat_probe`）与 `tcs3430`（i2c，`tcs3430_probe`），但 runtime DT 对应节点均 `status="disabled"` 且 sysfs 无 `4-0039`/platform 驱动目录；因此两者实例化来自模块自身创建 `platform_device`/`i2c_client`，或由 `/vendor/etc/init` 脚本写 `new_id`/bind 触发，而非标准 DT 探测。
 - 支持证据（若成立）：C-156 的符号与 sysfs/DT 观测；`init.svc.vendor.fps_hal`/`sensors-hal-1-0` 运行；DT 中 `fingerprint@0` 位于根节点无父总线。
 - 反证条件：设备恢复后拉取模块，`strings`/反汇编显示无 `platform_device_register`/`i2c_new_device` 等自建调用且 `/vendor/etc/init` 无相关动作 → 假设被否证；或发现 sysfs 快照不完整、实际有对应驱动目录/设备。
 - 影响范围：P4 指纹/ALS 恢复路线；设备恢复后只读拉取 `microarray_fp.ko`/`tcs3430.ko` 与 `/vendor/etc/init` 验证。

## H-089 [REFUTED（E-100 实机，2026-12-25）] E-074 pm_test platform 挂死（若未返回）发生在 i2c-sprd-v2 noirq 锁路径（adapter rt_mutex / clk prepare_lock）或 musb wakeup IRQ synchronize_irq，而非 display genpd
 - 假设：静态核查表明唯一 genpd（display）的 `disp_power_off/on` 仅 `mdelay(10)+regmap_update_bits`（spinlock、无 hwlock、noirq 无 `genpd->lock`）且无状态等待；若 clean E-056 在 `pm_test platform` 中确实未从 `dpm_suspend_noirq` 返回，更可能的阻塞点是 5×r8p0 `i2c-sprd-v2` 的 `i2c_lock_adapter`/`clk_prepare_lock` 锁争用，或 `suspend_device_irqs()` 对 musb wakeup IRQ 的 `synchronize_irq` 等待。
 - 支持证据（若成立）：C-157 源码行号核验（`domain.c:785-840`、`disp_pm_domain_sharkl3.c:36-68`、`i2c-sprd-v2.c:632-663`、`clk.c:91-98`、`irq/pm.c:74-134`、`manage.c:98-113`、`musb_core.c:2236,2243`）。
 - 反证条件：设备恢复后跑 `e084_platform_diag_selfheal.sh`（或 E-080 诊断镜像）并在 pstore 看到最后未返回的 `calling` 设备落在 display genpd（dispc/dsi/gsp），或 marker 出现 `RETURNED`（说明挂点在 resume 后 USB/adbd 而非 noirq 阻塞），则本假设被否证。
 - 影响范围：P4 suspend-resume（H-081/H-083 细化）；待设备恢复后用 `e083_parse_pm_pstore.py` 判别。

## H-090 [REFUTED（作为一般结论；E-100 实机，2026-12-25）] E-074 platform 测试后设备仍处于 dpm_suspend_noirq/late 段（wakeup IRQ 仍 armed、用户态冻结），而非 suspend 返回后 adbd 崩溃
 - 假设：E-074 后 `GET_DESCRIPTOR` 成功（内核 gadget 响应）但 ADB bulk 超时（adbd 冻结）与 `irq/pm.c:69-105` 的 wakeup IRQ 语义一致；若 pstore 显示最后 `calling` 设备无对应 `returned`，则挂点在 noirq 回调（i2c-sprd-v2 锁 / genpd / musb synchronize_irq 候选，H-089）。
 - 支持证据（若成立）：C-158 第③点；E-074 NOTES-075.md:31,36（GET_DESCRIPTOR 18 B 成功、CNXN bulk [Errno 10060]）；`musb_core.c:2243` enable_irq_wake。
 - 反证条件：设备恢复后 pstore/marker 出现 `RETURNED`（suspend 返回）或最后 `calling` 后紧跟 `returned`，则挂死不在 noirq 段，需转向 adbd/USB gadget resume 方向。
 - 影响范围：P4 suspend-resume；待设备恢复后用 `e083_parse_pm_pstore.py` 判别。

## H-091 [HYPOTHESIS] E-089 quiet-saudio 诊断 recovery（4 处日志降 pr_debug + loglevel=0 no_console_suspend initcall_debug）可在 platform 挂死并延迟长按重启后保留 pstore 中最后 PM calling 行
 - 假设：E-056 的 32 KB ramoops console 环被 saudio/sblock 1 Hz 刷屏约 74 s 覆盖（C-159）；将 `saudio.c:479,1250,1290`、`sblock.c:770` 降为 `pr_debug`（no-op）后，`pm_print_times=1` 的 `calling/returned` 行可在挂死后长时间留存于 `console-ramoops*`，由 `scripts/e083_parse_pm_pstore.py` 给出最后未返回的 `calling <dev>+` 设备。
 - 支持证据（若成立）：C-159（刷屏速率与覆盖时间）、C-160（E-089 构建/签名与配置一致）；E-089 Image 字符串核对 `saudio_wait_monitor_cmd error` 1→0、`sblock_receive dst` 1→0。
 - 反证条件：刷 E-089 并重跑 platform 挂死、长按重启后，`console-ramoops*` 仍无 PM calling/returned 行（日志被其它源覆盖或 pm_print_times 未生效）；或 marker 出现 RETURNED（说明挂点在 resume 之后而非 noirq 阻塞）。
 - 影响范围：P4 suspend-resume（H-081/H-083/H-089/H-090）；待设备恢复（用户长按电源 ~10 s）后按 capture→clean E-056 platform→必要时 E-089 顺序执行。


## H-092 [HYPOTHESIS] 把 PM 进度打印提升为 KERN_ERR 并用 console_loglevel=4，可在任意延迟的重启后仍从 ramoops 读出最后未返回的 PM 回调
 - 假设：E-089 只静音 saudio/sblock，残余深睡检查与电池日志仍约 12 KB/30 s（C-161），32 KB 环约 80 s 覆盖；若将 `main.c:199,218,374` 与 `suspend.c:261,619` 改为 `pr_err`（E-090），并把诊断脚本 console_loglevel 设为 4，则电池/深睡 `pr_info` 被 console 过滤，只有 PM 回调行与其它 KERN_ERR 进入 ramoops，最后一条 `calling  <dev>+` 可在任意延迟的长按重启后读取，由 `scripts/e083_parse_pm_pstore.py` 判为 HANG_IN_CALLBACK 并给出候选设备。
 - 支持证据（若成立）：C-161（残余打印速率）、C-162（E-090 构建/签名、pm-print-err.patch、脚本就绪）；E-090 kernel `792c2693…` 与 E-056 仅差 5 处打印级别。
 - 反证条件：刷入 E-090 并按 `LOGLEVEL=4` 执行 e090 脚本、platform 挂死并长按重启后，`console-ramoops*` 仍无任何 `calling  ` 行，或环内仍是电池/深睡刷屏；或 marker 出现 RETURNED（说明挂点在平台测试返回之后）。
 - 影响范围：P4 suspend-resume（H-081/H-083/H-089/H-090/H-091）；设备恢复后先做 clean E-056 A/B，仍挂死再刷 E-090（`5980ee2c…`，回退 E-056 `bd31e489…`）。

## H-093 [CONFIRMED（静态 E-091 + 运行时 E-068）] VBC 播放的 period 唤醒缺失源自 AON DMA 无 interrupts（而非时钟/codec）；对传统阻塞客户端是设计性限制，对 MMAP+NOIRQ 客户端无影响
 - 假设：AON DMA 节点无 `interrupts` → `drivers/dma/sprd_dma.c:1721-1726,1826-1829` 不 request_irq → `sprd_pcm_dma_buf_done`/`snd_pcm_period_elapsed` 不执行 → 阻塞 RW 客户端无 period 唤醒，只能靠外部轮询 status；MMAP+NOIRQ 客户端不依赖 period 唤醒，故实测 99.13%。
 - 支持证据：C-132（静态链 Quintuple）、C-163（结论）、`research/NOTES-091.md`、`research/evidence/2026-12-24/e091_audio_period_wakeup_irq.txt`；E-068 NOTES-069.md 实测 47,584 fps；E-066 紧轮询 99.79%。
 - 反证条件（若将来推翻）：在 AON DMA 上出现非 0 的 sprd_dma 中断计数、或 dmesg 出现 `DMA Callback CALL`、或阻塞 tinyplay 在无任何 status 读取时仍能以接近 48k 播完。
 - 影响范围：P4 音频验证方法固定为 MMAP+NOIRQ/原厂 HAL 等价客户端；不再追查采样率/时钟/codec；长期可选路线 B（给 AON DMA 补 interrupts）需 SoC 手册证据，禁止试刷未知 SPI 编号。

## H-094 [CONFIRMED（E-095/E-095B 两次独立构建）] 统一 worktree 路径并关闭 GNU build-id 后，本树可达到逐字节可复现的 Image
 - 假设：E-093 观察到的两类非确定项（__FILE__ 绝对路径串、20 字节 `.note.gnu.build-id`）是全部差异来源；在同一 worktree 路径下以 `KBUILD_LDFLAGS`/`LDFLAGS_vmlinux` 追加 `--build-id=none`（或等价的固定 build-id 方案）重新构建，所得 Image sha256 与既有构建一致，且两次独立构建逐字节相同。
 - 支持证据（若成立）：C-165（E-093B vs E-090 仅 20 字节 build-id 不同，其余 17.3 MB 一致）；E-093 同路径构建已消除路径串差异。
 - 反证条件：关闭 build-id 后仍出现除 build-id 外的差异字节；或构建失败/改变代码段（说明链接参数影响布局，须放弃该方案）。
 - 影响范围：P5 复现流程文档；不影响设备镜像（属于离线构建卫生项，优先级低于设备恢复后的 suspend 定位）。
 - Round 80 补充（E-094，C-166）：不重编，对 E-090 与 E-093B 两份 Image 把 .note.gnu.build-id 20 字节清零后 sha256 同为 746e9581… → build-id 是唯一剩余差异；`--build-id=none` 重编仍未做。
 - Round 81 验证（E-095/E-095B，C-167）：同 worktree src-e090 + `LDFLAGS_BUILD_ID=` 两次独立构建 Image 同为 17b6ad94…、Image.gz 同为 4a8f8df3…（逐字节相同）；相对 E-093B 仅 36 字节 note 区清零 + 2 处地址 -0x24 + 1 处 section index 减 1。H-094 CONFIRMED。

## H-095 [CONFIRMED（E-097）] 以 E-056 生产源（@02656cbf + 11 补丁 + defconfig，无诊断补丁）在同一 worktree 加 `LDFLAGS_BUILD_ID=` 两次构建，可得到逐字节相同的最终候选 Image
  - 假设：E-095 已在 E-090 诊断源证明 bit-for-bit 可复现（C-167）；E-056 生产源只差 quiet-saudio/pm-print-err 两个日志级补丁，关闭 build-id 后同样两次构建逐字节一致，可作为 P5 G1 的“最终候选”基线。
  - 支持证据（若成立）：C-167（E-095/E-095B）；E-056 Image 249b9929… 构建记录；defconfig 2c37de91… 与 resolved.config affb55c4… 一致。
  - 反证条件：两次构建 Image sha256 不同；或构建出现 warning/error；或 resolved.config 与 E-056 不一致。
  - 影响范围：P5 G1（最终候选声明与哈希清单）；待 VM los-b1 可用时执行（设备状态无关）。
  - E-097（Round 83）验证：R2/R3（`LDFLAGS_BUILD_ID=`）Image 均 `0cdfa3fb…`、Image.gz 均 `feb81ff6…`，逐字节相同；R1 默认构建与 E-056 `249b9929…` 仅差 20 字节 build-id → 假设成立。见 C-169、`research/NOTES-097.md`。
- E-079 运行时（2026-12-25 01:20 UTC+0800，E-056 TWRP）：BT/FM 两模块 insmod rc=0，`/dev/ttyBT0`、`/dev/fm`、rfkill0 bluetooth 注册成功，ttyBT→wcn_bt、sprd-fm→wcn_fm 绑定；无 start_marlin/download_done。证据 `research/evidence/2026-12-24/e079_bt_fm_runtime.txt`、`research/NOTES-099.md`、C-171。功能面（rfkill 切换/FM open/BT 协议栈）仍 NOT_TESTED。
- E-100（2026-12-25）：干净 E-090（功能同 E-056）上 `pm_test platform` 4 次全部 RETURNED rc=0，完整 dmesg 显示 noirq 段各设备回调 0–70 us，否证 H-089 的 i2c/display genpd 长阻塞，也否证 H-090 把 E-074 挂死归为 noirq 通用缺陷。

## H-096 [REFUTED（E-101/E-102 实机，2026-12-25）] E-074 式挂死由“先 pm_test devices 再 platform”的顺序与 WCN 已启动状态组合触发
  - 预期：WCN 已 boot（chip_model 0x2332 / fw 28887）且 sprdwl_ng 已加载时，单独 `platform` 返回 rc=0（Run D），但先 `devices` 后 `platform` 会挂死（Run E 已复现）；反证条件：marker 显示 devices 阶段就未返回（改指向 devices 路径），或多次不能复现；消元：无 WCN 的 devices→platform、有 WCN 的仅 devices。
- E-102/E-103（2026-12-25）：E-101 marker 显示 devices 与 platform 均 RETURNED rc=0、uptime 连续，故“先 devices 后 platform 就挂死”不成立；ADB 丢失是 FunctionFS gadget unbind（USB 层），与内核 suspend 阶段无关。

## H-097 [CONFIRMED（E-102/E-103 实机，2026-12-25）] platform(noirq) resume 后 FunctionFS gadget 被 unbind 且不自恢复；UDC 重绑或 VBUS 重插可恢复
  - 预期：platform 轮 dmesg 出现 `unbind function 'Function FS Gadget'` + `USB_STATE=DISCONNECTED`，host adb 掉线，但内核 uptime 连续；写 UDC 空串再写回 `musb-hdrc.0.auto` 后 1–3 s 恢复 CONNECTED/CONFIGURED。已全部观察到（E-102 两次 heal 均在数秒内恢复；E-103 20 轮均 heal 成功保持 adb 可用）。
  - 反证条件：若某次 platform 后不 heal 也能自动恢复，或 devices 轮也出现 unbind 且不恢复，则不成立（当前 devices 轮可自恢复 CONNECTED/CONFIGURED）。
## H-098 [HYPOTHESIS（E-107 准备，2026-12-25）] 设备端 udc_adb_guard.sh 单独即可让 ADB 在 devices+platform 循环中每轮自动恢复
  - 预期：每个 platform resume 后 dmesg 出现新的 `unbind function 'Function FS Gadget'`，守护 2 s 内 rebind，host 在 3–5 s 内重新看到 `qin2pro recovery`；guard.log 有对应 rebind 记录。
  - 反证条件：任一轮 resume 后 host `adb devices` 持续 offline >10 s，或 guard.log 无 rebind 记录（漏检/调度问题），或守护自身导致反复断开。
  - 依据：E-102（手工 rebind 1–3 s 恢复）、E-103（20 轮手工 heal 全 RC=0）、E-104（不重绑则 offline ≥60 s 且 reconnect 无效）。
## H-099 [CONFIRMED（E-108，2026-12-25）] pack+avbtool 固定 salt 下可重复产出同一 recovery 镜像
  - 预期：两次运行的 unsigned/signed sha256 完全相同，且等于已刷入候选 `56a63bd4…`；实测如此（CMP_R1R2=0）。
  - 反证条件：任一 sha256 不同即不成立。
## H-100 [HYPOTHESIS（E-109 准备，2026-12-25）] recovery ramdisk 内置守护可在 devices+platform 循环中自动恢复 ADB
  - 预期：刷入 E-109（`3b152d15…`）后 boot 时守护静默、`ps` 可见 udc_adb_guard；每轮 platform resume 后 2 s 内检测 unbind 并重绑，host 3–5 s 内重见 `qin2pro recovery`，guard.log 有 rebind 记录。
  - 反证条件：任一轮 resume 后 ADB 持续 offline >10 s；或 ps 无守护；或 guard.log 无 rebind；或守护导致反复断开。
  - 依据：E-102 手工重绑 1–3 s 恢复、E-103 20 轮手工 heal 全成功、E-104 不重绑则 ≥60 s offline。
## H-101 [HYPOTHESIS（E-110，2026-12-25）] platform resume 后 adbd 的 FunctionFS 端点失效，configfs 仍报 configured 但 adbd 不服务
  - 预期：resume 后 `ps` 有 adbd、`getprop sys.usb.ffs.ready=1`、`/dev/usb-ffs/adb/` 存在，但 host adb offline；执行 UDC disable→enable 后 adbd pid 不变且 ADB 恢复（同一进程收到新的 FUNCTIONFS_ENABLE）。
  - 反证条件：adbd 进程不存在；或 ffs.ready=0；或重绑后 adbd pid 改变（说明是 adbd 重启而非端点恢复）。
  - 依据：E-104（不重绑则 offline≥60 s，UDC/state/ffs 均正常）；E-102（重绑 1–3 s 恢复）；E-104 pyusb 仍能 GET_DESCRIPTOR。
## H-102 [HYPOTHESIS（E-111，2026-12-25）] 以 PM suspend exit 触发 UDC 重绑可在每轮 resume 后自动恢复 ADB
  - 预期：刷 E-111（`f8736ed4…`）后，每轮 platform resume 触发一次 rebind，host 观察到 2–3 s 重枚举后 adb 自动恢复；守护日志有 resume detected / rebind done。
  - 反证条件：任一轮 resume 后 10 s 内 adb 未恢复；或守护日志无 rebind 记录；或守护本身导致持续断开。
  - 依据：E-102 手工重绑 1–3 s 恢复；E-104 不重绑 ≥60 s offline；E-110 表明 suspend 本身不解绑，故以 resume 事件为触发更贴合因果。
## H-103 [HYPOTHESIS（E-112，2026-12-25）] resume 后 adbd 进程不变、仅端点需 re-ENABLE
  - 预期：E-112 marker 中 BEFORE 与 AFTER_RESUME 的 adbd_pid 相同且非空；AFTER_REBIND 的 pid 仍相同，host adb 在 3–5 s 内恢复。
  - 反证条件：AFTER_RESUME 的 adbd_pid 为空（adbd 已死）；或重绑后 pid 改变（说明是重启而非 re-ENABLE）；或 ffs.ready=0。
  - 依据：E-104 不重绑 ≥60 s offline 但 UDC/state 正常；E-102 手工重绑 1–3 s 恢复；E-110 证明 suspend 不解绑。
## H-104 [CONFIRMED（E-113..E-116，2026-12-25）] 守护必须默认只在 resume 触发（unbind 触发会自锁）
  - 主张：守护自身 rebind 会打印 `unbind function 'Function FS Gadget'/0x...`，且指针后缀变化导致字符串比较永远“有变化”，trigger=both 时形成 4 s 周期重绑死循环（E-112/E-113 实测）。默认 trigger=resume、unbind 仅在 COOLDOWN=25 s 外才动作，可消除循环（E-114 十轮无循环）。
  - 反证条件：若某次真实外部 unbind 未被捕获而 adb 未恢复，则需放宽 cooldown。
  - 依据：E-113 日志 486.05/490.36/494.66/498.97/503.27/507.58 每 4 s 一次 unbind→rebind；E-114 十轮 10 次 rebind 全部来自 resume。

## H-087 [CONFIRMED（E-106，2026-12-25）] pvrsrvkm/microarray_fp/tcs3430 在 E-056 有 modversions CRC 失配
  - 实测 29/29/134 条 mismatch、missing 0；module_layout 0xbcfc8bf4。

## H-088 [CONFIRMED（E-106，2026-12-25）] 指纹/ALS 由 vendor init 脚本 insmod，不靠 DT status
  - init.microarray.rc:2、init.tcs3430.rc:2 明写 insmod；DT 中 fingerprint@0/tcs3430@39 仍 disabled。

## H-105 [CONFIRMED（E-118，2026-12-25）] 用户功能的内核需求可由 Android 运行态节点/模块枚举确定
  - 实测 /proc/devices、/dev、/proc/misc、lsmod、driver 绑定目录即可得出指纹/GPU/光感三条硬需求；反证条件未被触发。

## H-106 [CONFIRMED（E-119，2026-12-25）] 指纹在内核侧只需 SPIDEV+DT，无需 vendor 驱动
  - 反证条件（节点由私有驱动提供）未成立；stock Image 含 Silead,silead_fp/silead_fp_dev 字符串，E-097 Image 均无。

## H-076 [CONFIRMED（E-123 实机，2026-12-25）] 物理按键映射假设
- 原假设：sprd-gpio-keys 四个键（power 0x74、voice 0xd5、volup 0x73、voldown 0x72）与 DT 声明一致并可通过 evdev 捕获。
- E-123 实测：音量+/音量−/语音键 DOWN/UP 与键码 115/114/213 全部对上，raw input_event 288B 解码一致，IRQ 计数匹配 gpio124/gpio76/ap-eic15。
- 仍未测：电源键实际按下（会休眠/重启）、长按/组合、Android 语义。

### H-107 [CONFIRMED（E-125 判定层）] P5 门槛可从 1 MET/3 PARTIAL/1 NOT_MET 推进到 3 MET/2 PARTIAL

- 条件：逐条对照 AGENTS.md §3 P5 五条，用仓库既有证据（E-097/E-108 构建与签名可复现、E-103/E-117 多轮 suspend、handoff/*.md 交付文档、全程 4.4.147）判定。
- 结论（E-125）：3 MET / 2 PARTIAL / 0 NOT_MET，成立。
- 反证条件：任一条被证明仍 NOT_MET（例如交付文档缺项或候选镜像仍含诊断补丁）。
- 剩余：G5 ≥1 h soak + 多轮冷启动矩阵；G6 音频声学/相机出帧/BT 配对/modem/电源键。

### H-108 [CONFIRMED（听感，E-127/E-130）] 正确 mixer 路由 + MMAP+NOIRQ 客户端在 TWRP 下可让扬声器发出可听 1 kHz 声

- 条件：E-127 v2 运行（19:09:25–19:09:30）；软件侧已 PASS（aw87339 spk_on=1、4.19 s 播完、mixer 复原）。
- 判据：用户确认听到 1 kHz 蜂鸣 → CONFIRMED；否则 REFUTED 并转查 PA 增益/模拟通道。

### H-109 [CONFIRMED] 自研内核 E-116 recovery 可在 1 小时 153 轮 suspend/resume 中稳定自愈（G5）

- 证据：E-126 SOAK_DONE cycles=153 rc_nonzero=0、guard rebind x153、tz0 27.7–30.4 ℃（C-196）。
- 反证条件：任一轮 rc 非零、或宿主 adb 未恢复、或温度持续上升。

### H-110 [CONFIRMED] soak 后冷启动仍保持 guard 自愈与 pm_test 复位（E-128）

- 证据：C-198（uptime 34.98 s 可登录、guard running、pm_test=[none]、1 轮 rc=0、rebind done）。

### H-111 [CONFIRMED] 3 短 + 1 长节拍模式在 E-130 正确播放（时长维度）

- 证据：E-130 rc=0、156,000 帧 3.44 s、write_fps 47,459.4；听感待用户确认 3 短+1 长。

### H-112 [CONFIRMED] 录音失败与播放慢速同根（AON DMA 无 period 唤醒）

- 支持：E-133/E-134 用并发 hw_ptr 轮询即全速 48 kHz 采集并拾取 996 Hz 声学回环；阻塞客户端才 -EIO。
- 反证条件（未出现）：不轮询也能持续采集到数据。

### H-113 [CONFIRMED] E-116 带守护 recovery 在 1 小时 soak 与冷启动下稳定（P5 门槛②）

- 支持：E-126 153 轮 devices+platform 全 rc=0、guard 153 次重绑、tz0 27.7–30.4 ℃；E-128 冷启动 35 s 回 ADB 并再通过一轮 platform；E-117 20 轮+冷启动。
- 反证条件（未出现）：任一轮 rc 非零、guard 失效或温度异常升高。

### H-114 [CONFIRMED] 44.1 kHz 采集的 adc_src 重配分支在 E-116 上可用（E-136）

- 支持：rc=0、43,603 fps、dmesg 两条 adc_src_rate[48000] 行。反证条件（未出现）：44100 采集失败或静音。

### H-115 [HYPOTHESIS] 旋律粗糙感主因是音符末尾未淡出的瞬态与单扬声器谐波，而非采样/时钟

- 支持：旧文件 16 处 >0.05 跳变，改良文件 0 处；重放 99.4% 速率、无削顶。
- 反证条件：用户听改良文件仍觉粗糙，或录音分析显示强谐波在音符中部。
