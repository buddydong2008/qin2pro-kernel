# NOTES-047 — 展讯 U-Boot 签名校验、SC9863A 刷入先例与 Qin 2 Pro 低风险路线检索

- 实验 ID：E-045（预研，仅检索/本地静态分析；未构建、未刷写、未操作设备）
- 日期：2026-12-22
- 当前 commit：1260eff（main，E-042/E-043/E-044 后）
- 状态：研究完成；下一步为离线实现与 RAM-only 验证，设备写入需另行确认

## 1. 目的与检索式

用户 m12470 要求广泛检索展讯 U-Boot 签名校验与自定义刷入先例，覆盖修改→刷入→校验全流程，尽量降低一次刷入永久变砖的风险。

本轮使用检索式（中英）：
- `Spreadtrum U-Boot signature verification DHTB`
- `Unisoc U-Boot signature check custom uboot flash`
- `spd_dump write uboot partition sc9863a`
- `sc9863a uboot source github sharkl3`
- `CVE-2022-38694 unlock bootloader sc9863a uboot signature`
- `sprd uboot bootcount altbootcmd`
- `Spreadtrum DHTB header signature format`
- `unisoc uboot secure boot verify signature bypass`
- `"u-boot15" sharkl3` / `"s9863a1h10" uboot source`
- 站点限定：`site:github.com`、`site:lkml.org`、`site:review.lineageos.org`、`site:bbs.16rd.com`

## 2. Qin 2 Pro 本地静态证据（2026-12-22）

对象：`qin2pro-local/rescue/q2p-intl/extracted/` 中国际版 build 12117 的 `u-boot-sign.bin`、`u-boot-spl-16k-sign.bin`、`fdl2-sign.bin`、`s9863a1h10.xml`。

### 2.1 镜像头与签名区

| 对象 | 大小 | SHA-256 | 结构 |
|---|---:|---|---|
| `u-boot-sign.bin` | 508,100 B | `bb88da21…` | DHTB header 0x200；payload 0x200..0x7be10（mImgSize 0x7bc10）；footer @0x7be10（0x60）；cert @0x7be70（0x254） |
| `u-boot-spl-16k-sign.bin` | 53,652 B | `cf9839ed…` | DHTB header 0x200；payload 0x200..0xcee0（mImgSize 0xcce0）；footer @0xcee0；cert @0xcf40（0x254） |
| `fdl2-sign.bin` | 508,100 B | `bb88da21…` | 与 `u-boot-sign.bin` 逐字节相同 |

- 头 magic：`DHTB`（u32 0x42544844，文档中亦称 BTHD）。
- footer qwords（U-Boot）：`0, 0, 0x7bc10, 0x200, 0x254, 0x7be70`。
- SPL footer qwords：`0, 0, 0xcce0, 0x200, 0x254, 0xcf40`。
- cert 大小均为 0x254；cert 内 +0x10c 处为 payload SHA-256（U-Boot `f94b1f97…`，SPL `1e8e15dc…`）。
- payload 首指令为 AArch64：`0a000014`（b）、`1f2003d5`（nop）；U-Boot 与 SPL 均为 AArch64。
- U-Boot payload 起始附近 qword @0x208 为 `0x9f000000`，并有 `0x7b4b8`、`0x888b8`、`0x23e000` 等常量。结合 PAC XML：FDL2 加载地址 0x9EFFFE00（header 起点），payload 位于 0x9F000000；magic64/difftool 的 load_addr 参数应填 payload 运行时地址 `0x9F000000`（工具帮助明确写 `don't use addr end with e00`）。

### 2.2 字符串与功能线索

U-Boot 含：
`U-Boot 2015.07 (Mar 24 2020 - 11:01:37 +0800)sharkl3`、`SPRD4:AutoD`、`sprd_verify_cert`、`sprd_verify_img`、`sprd_get_vboot_key`、`sprd_secure_check`、`sprd_dl_check`、`sprd_dl_vboot_verify`、`sprd_fb_secure_vboot_verify`、`sprd_dl_verify`、`sprd_fb_secure_verify`、`sprd_fb_secure_vboot_prepare`、`sprd_anti_rollback`、`sprd_rsa_verify`。

未发现 `bootcount` / `altbootcmd`；当前 stock U-Boot 不具备 U-Boot 级启动计数 fallback（C-110）。

## 3. 公开先例与结论

### 3.1 信任链与两层校验

公开资料一致表明展讯（Unisoc/Spreadtrum）安全启动链为：
`BOOTROM → SPL/FDL1 → (TOS) → U-BOOT/FDL2 → KERNEL`

存在两类“墙”：
1. **写时校验**：签名 FDL2 在 `write_part` 时校验待写镜像签名，直接写未签名/改动镜像会被拒绝（nec093/uis7861-uboot-avb-bypass 对 UMS9230 的记录；spd_dump 的 `w`/`write_part` 命令说明）。
2. **启动时校验**：SPL/FDL1 在启动链中校验 U-Boot（以及 SML/TrustOS 等）的 DHTB/SIMGHDR 签名；直接字节修改 U-Boot 后，即使绕过写时校验，stock SPL 仍会拒绝启动（TheGammaSqueeze/UnisocBypass、nec093、ZTE Blade A51 记录）。

### 3.2 已公开的 SC9863A 先例

| 先例 | 设备/SoC | 方法 | 结果/备注 | 采用判断 |
|---|---|---|---|---|
| TomKing062/CVE-2022-38694_unlock_bootloader | 多 SoC，含 sc9863a/A8581 | BootROM 栈溢出/函数指针覆写；`spd_dump exec_addr <addr> fdl fdl1-dl.bin 0x5000 fdl fdl2-dl.bin 0x9efffe00 exec ...` 运行时绕过 FDL1/FDL2 签名；`gen_spl-unlock-legacy.c`（Android 9/10）或 `gen_spl-unlock.c`（Android 11+）扫描并 NOP SPL 内 verify 调用，保留 DHTB 头；`gen_fdl1-dl.c` 处理 FDL1 | 仅运行时（断电失效）；SC9863A 的 FDL1 0x5000、FDL2 0x9efffe00、eMMC 已在 wiki 表确认；SC9863A 的 persistent patcher cfg 尚未提供（“affected but code has not been written yet”） | **采用为写时校验绕过与 SPL 研究参考**；不直接套用其他 SoC 的 exec_addr |
| ripper121/ulefoneNote22Root | Ulefone Note 22，SC9863A (`s9863a1h10_go`)，Android 16 | BootROM SPRD3 不强制 SPL 的 RSA/SIMGHDR；用 DHTB SHA-256 重算的 hash-fixed patched SPL（verify 调用 NOP）经 `spd_dump fdl <spl> 0x5000` chainload；SPL 从 boot_b 加载 staged patched U-Boot（fdl2-cboot）；patched boot path 调 `set_lock_status(1)` 写 miscdata unlock marker；最后恢复 stock SPL/boot_b 并逐项回读 SHA-256 | 2026-12-19 实测解锁成功；警告 SPL 恢复失败会留实验 SPL 导致约 73 s 重启循环；设备专属哈希/尺寸不可套用 | **采用为 SC9863A SPL hash-only 与恢复流程先例**；Qin 是否同属 Android 9/legacy 分支需先验证 |
| FOXXD A67L SC9863A 教程 | FOXXD A67L，SC9863A | `spd_dump --wait 300 exec_addr 0x4ee8 fdl fdl1-dl.bin 0x5000 fdl fdl2-dl.bin 0x9efffe00 exec r splloader r uboot e splloader e splloader_bak reset`；`./gen_spl-unlock splloader.bin` 生成 hash-fixed SPL；`chsize uboot.bin`；刷 fdl2-cboot.bin 到 uboot；读 miscdata 8192/64 验证解锁；最后写回 stock splloader + uboot_bak | 同 SoC，使用 Android 11+ gen_spl-unlock；`exec_addr 0x4ee8` 为该教程参数，不可假定 Qin 相同 | **采用为流程参考**；Qin 需先确认架构分支与 exec_addr 配置 |
| TheGammaSqueeze/UnisocBypass | UMS512(T618)、T820 | UMS512 BootROM 只校验 SPL DHTB SHA256，不验 SIMGHDR RSA；SPL 对 sml/trustos/uboot 做 RSA-2048 校验；T820 fused 不能改 SPL，须 stock SPL + magic64 保留签名 patch U-Boot；`tools/patch_uboot_unlock_ums9620.py` 示例 | T820 的 magic64/difftool 签名保持法 CONFIRMED WORKING；输出须截断到分区大小 | **采用为 magic64 路线依据**；不同 SoC 偏移/基址不可直接套用 |
| TomKing062/unisoc_chipram_signcheck_exploit | 多 SoC（BSP v1–v3） | Patch-Post-Verification：`magic64 uboot_arm64` 保留原 payload/签名，在 payload 后追加 0x10 jump + 0x70 shellcode + 0x80 patch_data；`difftool <patched_bin> <original_magic_processed_bin> 0x9F000000 [out]` 自动生成 patch entries 并扩展 add_length；另有 Patch-Pre-Verification（`bsp_sign_fxxker_for_uboot`）修改证书链 | magic64 初始容量 add_length=0x100（patch data 128 B），可由 difftool 扩展；适用于 sml/uboot，不适用于 trustos；T820 实测 CONFIRMED WORKING | **首选的低风险修改路线**：不改 SPL，stock SPL 仍验过原签名；运行时 shellcode 打补丁 |
| nec093/uis7861-uboot-avb-bypass | UMS9230/QOGIRL6 | 用 CVE-2022-38694 运行时加载 unsigned FDL1/FDL2 绕过写时校验；U-Boot 用 magic64/difftool 保留签名并运行时绕过 root_of_trust/AVB；其 U-Boot 含 `sprd_verify_cert`、`set_root_of_trust`、`avb_slot_verify` | 与 Qin U-Boot 字符串高度相似；但偏移/基址必须按 Qin 自身二进制重算 | **采用为双墙模型与工具链参考** |
| mgd34msu/k70-pro-unlock | UMS512/T610，Android 16 | 物理按键进 BROM；spd_dump + 对应 FDL1/FDL2；备份两槽 SPL/U-Boot/init_boot/vbmeta/misc/miscdata；NOP SPL 5 个下游校验点 + persistent patcher；patch U-Boot 一条指令使 unlocked 分支生效；重算 SPL/U-Boot DHTB hash；BROM loader 刷写并全量回读比对；Magisk patch init_boot | 成功；强调保留 stock vbmeta/TrustOS/SML/kernel/system；FDL2 写入两个副本 | **采用为备份/回读/SHA-256 校验纪律参考** |
| ZTE Blade A51 wiki | ZTE Blade A51，SC9863A，U-Boot 2015.07 sharkl3 | 同 SoC；记录 bootloader unlocked 后 Unisoc U-Boot 仍运行 `avb_slot_verify`，`--disable-verity` 被忽略；可读 `uboot_log` 分区；fastboot 写 vbmeta 不稳定，fastbootd 更可靠；BootROM（spd_dump，VOL+/- 关机进入）是最后恢复路径 | 无串口/无 panic 日志，诊断依赖 `uboot_log` | **采用为 AVB 行为与诊断参考**；不可假定 Qin 完全一致，需本地验证 |
| Hackaday Jasper Station | SC9863A，Android 9 | BROM+spd_dump 全量 33 分区备份/哈希；教训：spd_dump 写入时在工作目录留下 staged copies，看似 readback 但非设备回读，必须显式 `read_part` 验证；Unisoc vbmeta 最后块有 DHTB trailer | 全量备份/回读方法可复用 | **采用为回读验证纪律** |
| TomKing062/CVE-2022-38691_38692 | 多 SoC | persistent unsigned FDL1/SPL：先移除 FDL1/SPL 启动链校验（Android 9/10 用 `gen_spl-unlock-legacy`，11+ 用 `gen_spl-unlock`），再用 `patcher <cfg> <unsigned_fdl1_spl>` | SC9863A 标注 affected but cfg not written yet | **仅作 SPL 路线背景**；不直接套用 |
| Android U-Boot README.bootcount | 上游 U-Boot | `bootcount`/`bootlimit`/`altbootcmd` 机制 | Qin U-Boot 字符串未见 bootcount/altbootcmd | **暂不采用**；需重编/改 U-Boot，风险高于当前目标 |

### 3.3 关键结论

1. **不能直接 hex 改 U-Boot 后写回**：即使 TWRP/root dd 绕过 FDL2 写时校验，stock SPL 仍会做启动时签名校验，直接改动会失败；Qin U-Boot 含 `sprd_verify_cert`/`sprd_verify_img` 等字符串，支持这一判断（但具体校验路径仍需反汇编确认）。
2. **最保守的可逆路线是 magic64/difftool**：保持 stock SPL 不变，U-Boot 原始 payload 与签名保持不变，只在 payload 后追加运行时 patch framework；stock SPL 验签通过后，shellcode 在运行时打补丁。该路线在 T820 fused 设备上已有 CONFIRMED WORKING 先例，且与 nec093/UMS9230 的 U-Boot 结构相似。
3. **SPL 路线（gen_spl-unlock）风险更高**：需要重算 DHTB SHA-256 并依赖 BootROM 只验 hash；SC9863A 有成功先例（Ulefone Note 22），但 Qin 为 Android 9 / 2020 构建，必须先用本地 SPL 反汇编/静态核对，且一旦 SPL 写坏恢复成本高（约 73 s 重启循环/需 BROM 救砖）。
4. **写时校验可绕过**：CVE-2022-38694 的 `exec_addr` + unsigned FDL 可在 BROM 会话内绕过；但 Qin 的 exec_addr 参数需从 TomKing062 的 sc9863a 配置核对，不能直接套用 FOXXD 的 0x4ee8。另一条写路径是 TWRP/root `dd`（绕过 FDL2 写时校验，但仍有启动时校验）。
5. **最终救砖**：Pi 上的国际版 build 12117 完整 PAC（sha `f3ad3d4e…`）与本地解包件/ResearchDownload 是最后恢复路径；不要混用国内 build 251 的 U-Boot/SPL 文件（C-111）。
6. **Qin 当前 U-Boot 为 AArch64，load 基址 payload 0x9F000000（header 0x9EFFFE00）**；magic64/difftool 必须用 `0x9F000000` 作为 load_addr，不能填 0x9EFFFE00。

## 4. 推荐的分阶段低风险方案（尚未执行任何设备写入）

### Phase 0：恢复链与备份（只读）
- 设备处于 TWRP（E-042，ADB 在线）时，先只读备份：`splloader`、`splloader_bak`、`uboot`、`uboot_bak`、`uboot_log`、`misc`、`miscdata`、`vbmeta`、`boot`、`recovery`，每份记录大小与 SHA-256。
- 记录各分区大小（至少确认 `uboot` 分区容量 > magic64 输出大小，约 508 KiB + 扩展）。
- 在 Pi 上保留完整 build 12117 PAC（`/home/pi/spd-tools/q2p-intl/q2p/s9863a1h10_Natv-user-gms_SHARKL3_9863A_9.pac`），并确认 ResearchDownload 可识别设备/加载 PAC（可离线准备，不写设备）。
- 确认 BROM 进入方式（关机后 VOL+/- 或对应组合）与 Windows/Pi 驱动；仅做连接探测时也应先得到用户确认。

### Phase 1：离线生成 magic64 输出（不写设备）
1. 从 PAC 取 `u-boot-sign.bin`（508,100 B，sha `bb88da21…`）。
2. 用 TomKing062 仓库的 Windows 预编译工具（`magic64.exe` + 同目录 `aarch64-linux-android-{as,ld,objcopy}.exe`）或自行编译 Linux 版处理原始 U-Boot：
   - `magic64 u-boot-sign.bin`（具体输出名按工具实际行为；保留原件）。
3. 记录 magic64 输出的 DHTB/footer/cert 字段变化：mImgSize 应增加 add_length（默认 0x100），payload_offset=0x210，footer/cert 后移；原始 payload 字节应保持逐字节一致。
4. 用 `difftool` 生成最小补丁（示例，具体 patch 目标待 Phase 2 确定）：
   `difftool patched_mod.bin original_magic.bin 0x9F000000 u-boot-magic-patched.bin`
5. 校验输出：
   - 文件大小 ≤ `uboot` 分区容量；
   - DHTB 头 magic/版本/cert 偏移/大小合法；
   - payload SHA-256（cert 内 +0x10c）仍等于原始 `f94b1f97…`（magic64 不改原始 payload）；
   - `difftool` 生成的 patch entries 地址 = 0x9F000000 + 原始 payload 内偏移，长度/数据与目标修改一致；
   - 用 Python 模拟 shellcode 应用 patch 后，与 `patched_mod.bin` 的目标 payload 逐字节一致。

### Phase 2：定位 Qin U-Boot 的最小补丁点（离线反汇编）
- 目标建议按优先级：
  1. **先做“零补丁” magic64 兼容性验证**：`magic64` 输出不注入任何 patch（patch_data 全零），作为 FDL2 经 BROM RAM-only 加载，验证 BootROM 接受 magic64 布局且 shellcode 能跳回原 payload；
  2. 再选一个最小、可静态验证的 U-Boot 补丁（例如跳过某个 `sprd_verify_cert`/AVB 检查分支，或修改解锁状态判断；具体地址必须从 Qin U-Boot 反汇编确认，禁止套用其他机型偏移）。
- 由于 U-Boot 与 `fdl2-sign.bin` 字节相同，**RAM-only 验证**非常关键：
  `spd_dump --wait 300 fdl fdl1-sign.bin 0x5000 fdl u-boot-magic.bin 0x9efffe00 exec`
  预期进入 `FDL2>` 提示。该操作只向设备 RAM 加载并执行，不写闪存；若成功，证明 magic64 输出仍通过 BootROM 校验并可执行。若失败，停止，不进行任何闪存写入。
- 注意：`spd_dump` 的 `fdl` 加载地址 FDL2 为 0x9EFFFE00；这是 header 起点，与 `difftool` 的 payload 地址 0x9F000000 不同。

### Phase 3：写 U-Boot（仅在 Phase 1/2 全通过且用户明确批准后）
- 首选写路径：TWRP/root `dd` 直接写 `/dev/block/by-name/uboot`（绕过 FDL2 写时校验），只写主 `uboot`，**不写 `uboot_bak`、`splloader`、`splloader_bak`**，保留 stock 回退副本。
- 写前：`uboot` 备份 SHA-256 与设备回读一致；目标镜像 SHA-256、大小、分区容量核对；电量充足、USB 稳定。
- 写后：`sync`，立刻从设备 `dd` 回读 `uboot` 前 N 字节并 SHA-256 比对（注意不要被 spd_dump 的 staged copy 欺骗，必须显式 readback）；再重启。
- 验证：
  - 重启进入 Android/TWRP（boot/recovery 未动）；
  - 读取 `uboot_log`（若可读）与 dmesg/串口（若有）；
  - 确认补丁效果（例如 AVB/verify 行为变化），并记录失败标准。
- 回退：
  - 若 U-Boot 启动失败，用 BROM + spd_dump/ResearchDownload 恢复 stock `uboot`（及必要时 `uboot_bak`）；
  - 若 FDL2 写时校验拒绝 stock 镜像，改用完整 build 12117 PAC 走 ResearchDownload，或用 CVE-2022-38694 运行时 unsigned FDL2 写入；
  - 保留 E-042 recovery（已验证自动 ADB）作为可达性基线。

### Phase 4：只有 magic64 路线失败才考虑 SPL 路线
- 先静态核对 Qin SPL 的 AArch64 指令模式与 verify 调用点，确认 Android 9/10 legacy 分支；
- 使用 TomKing062 `gen_spl-unlock-legacy`（或经核对适用版本）生成 hash-fixed SPL，重算 DHTB SHA-256；
- 同样先在 BROM RAM-only chainload 测试（`spd_dump fdl <spl> 0x5000`），确认能启动到 U-Boot/FDL2 后再考虑写 `splloader`；
- 必须同时准备 `splloader_bak` 恢复与 BROM 救砖流程；该路线风险显著高于 magic64。

## 5. 风险门槛（必须全部满足才允许写设备）
1. 用户明确批准写入目标（分区/镜像 SHA-256/实验 ID）；
2. 完整备份与 SHA-256 已登记，且至少一份在设备外；
3. BROM/ResearchDownload 救砖路径已确认（不是仅“理论可用”）；
4. magic64 输出静态校验通过，且 RAM-only FDL2 验证通过（零补丁与目标补丁至少各一次）；
5. 目标镜像大小 ≤ 分区容量，回读校验脚本已准备；
6. 不涉及 `splloader`/`splloader_bak`/`uboot_bak`/TrustOS/SML/vbmeta/boot/recovery 的额外写入；
7. 设备电量充足、连接稳定、写入窗口内不中断。

## 6. 未完成 / NOT_TESTED
- 未运行 magic64/difftool；未生成任何 Qin U-Boot 修改镜像；
- 未反汇编定位 Qin U-Boot 的具体 patch 点；
- 未做 BROM RAM-only 验证；未写任何分区；未重启设备；
- 未验证 Qin BootROM 对 magic64 输出的接受性；
- 未验证 Qin SPL 的 Android 9/10 legacy 分支与 hash-only 行为。

## 7. 来源 URL
- https://github.com/TomKing062/CVE-2022-38694_unlock_bootloader/wiki/AddSupportToModel
- https://github.com/TomKing062/CVE-2022-38694_unlock_bootloader
- https://github.com/TomKing062/CVE-2022-38691_38692
- https://github.com/TomKing062/spreadtrum_flash/blob/main/README_zh.md
- https://github.com/TomKing062/unisoc_chipram_signcheck_exploit
- https://github.com/TomKing062/unisoc_chipram_signcheck_exploit/blob/main/Patch-Post-Verification/diff_tool/difftool.c
- https://github.com/TheGammaSqueeze/UnisocBypass
- https://github.com/TheGammaSqueeze/UnisocBypass/blob/main/docs/UMS9620_PORT.md
- https://github.com/ripper121/ulefoneNote22Root
- https://github.com/nec093/uis7861-uboot-avb-bypass
- https://github.com/mgd34msu/k70-pro-unlock
- https://xdaforums.com/t/guide-ulefone-note-22-bootloader-unlock-root-sc9863a.4813782/
- https://xdaforums.com/t/guide-unlock-root-gsi-foxxd-a67l-sc9863a-gen2.4790920/
- https://github-wiki-see.page/m/Vicemi/zte-blade-a51-revival/wiki/2-El-Dispositivo
- https://bbs.kanxue.com/thread-292318.htm
- https://gist.github.com/TomKing062/9e6a21ff6eea334c20d31a1aa4252d81
- https://android.googlesource.com/platform/external/u-boot/+/d339d1921a2dfdef9718cc93aef40e1cf53de9e1/doc/README.bootcount
