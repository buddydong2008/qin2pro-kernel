# MANIFEST.md — 材料清单（来源 / 版本 / 哈希 / 位置）

更新：2026-12-21（E-035/E-034/E-033：E-035 静态核对 SPIDEV/设备树：runtime DT 唯一 SPI 客户端 `spi@70b00000/spi-ir`（`Silead,silead_fp`）；spidev of_match 仅 `rohm,dh2228fv`/`lineartechnology,ltc2488`，DT 匹配节点 NONE、含 spidev compatible 0、基线 DTS/源码命中 0；E-034 `CONFIG_SPI_SPIDEV=y` 不会 probe `spi-ir` 或创建 `/dev/spidev`；stock/设备 14 行/13 唯一 `spidev_*` 文本名，E-034 15 行/14 唯一名（多 `spidev_exit`），stock config n 与符号矛盾仍 UNKNOWN；新增 `scripts/spi_spidev_static.py`、`NOTES-035.md`、`e035_spidev_dts_static.txt`；无构建/无设备操作，runtime NOT_TESTED（C-090/C-091/H-046）。此前 E-034/E-033：E-033 核对设备 built-in 缺失 190 符号 = clone 19 + base-absent 171，SPIDEV 有基线源码但 CONFIG_SPI_SPIDEV 关闭、stock/设备二进制却含 13/14 spidev_* 且无 spidev.ko（机制 UNKNOWN），IR/MIR3DA/STK/NSA 等多为厂商私有源缺失；E-034 补丁 0011 仅将 qin2pro_aw87339_defconfig 的 CONFIG_SPI_SPIDEV 置 y，clean-e034 GCC 4.9 0 warning/0 error，resolved config 109,160 B sha `9ac7f0b2…` 仅 1 行变化，Image 17,269,344 B sha `9d6e0cc8…`，SPIDEV 文本符号 15，missing 190→180（SPIDEV 组消失）、base-absent 171→159；仅构建/静态，runtime NOT_TESTED，未操作设备。此前 E-029：补丁 0009 将 V2_2 FT8006P pramboot 替换为公开 Volla V1.3 3,576 B 表，与 stock 12117 逐字节一致（sha `c26b1a67…`）；clean-e029 GCC 4.9 0 warning/0 error，resolved config 同 E-026/E-028，Image `f8634798…`；候选 `pb_file_ft8006p` 0xdf8 sha 相同；`fts_get_chip_types.isra.3` 范围反汇编/rodata 验证 type 0x11 mapping；`fts_*` 153、missing 0/extra 71；仅构建/静态，runtime NOT_TESTED，未操作设备。此前 E-025：FTS V2_2 新增补丁 0006（client 模型 FT8006P + 导出 `fts_crc16_calc_host`）构建成功——0 warning/0 error，resolved.config 109,171 B sha `281b6eab…` 与 E-024 相同，`fts_*` 150→156、设备缺失 7→1（仅 `fts_resume_work`）、多 75；5 函数指令数/助记符同 stock 但 normalized 28–115/117，`upgrade_mode` 679/696 ins（mnemonic 93/normalized 23）非等价；pramboot 3682 B vs stock 3576 B 未对齐；Image `b9383078…`、Image.gz `5c6e8007…`、vmlinux `f6d9bf73…`；仅构建/静态，runtime NOT_TESTED，未写/刷写/重启设备。此前记录 E-024：V2_2 单变量开启 `FTS_AUTO_LIC_UPGRADE_EN=1`（补丁 0005）构建成功——0 warning/0 error，config 与 E-022 逐字节一致，`fts_*` 仅新增 `fts_lic_upgrade` 1 个符号，仍缺 7、多 75；stock vs E-024 `fts_lic_upgrade` 反汇编 202/215 ins、助记符相同 68、归一化 58/59，不构成指令等价；仅构建/静态，runtime NOT_TESTED，未写/刷写/重启设备。此前记录：2026-12-21 E-022：FTS 代际重新判定——设备/stock 82 个 `fts_*` 文本符号双向差集 0，核心为 `focaltech_touch_V2_2` legacy 命名，E-008 的 V3 选型 SUPERSEDED；V2_2 隔离构建（clean-e022=baseline+0001..0004，`qin2pro_fts_v22_defconfig`，GCC 4.9，0 warning/0 error）得 149 个 `fts_*` 符号，设备 82 中缺 8（`fts_crc16_calc_host`、`fts_ft8006p_*` 5 个、`fts_lic_upgrade`、`fts_resume_work`）、多 75；`fts_i2c_read_reg` 54/54 助记符相同，其余函数差异大；`TOUCHSCREEN_ADAPTIVE=y` 与运行内核 `fts_*` 符号矛盾机制 UNKNOWN。仅构建/静态/反汇编，runtime NOT_TESTED，未写/刷写/重启设备）。此前 2026-12-20（E-020：Pi 4 VL805 xHCI 发生 HSE/command ring -110/HC died，重启 Pi 后恢复但 8 端口 265 行 over-current、Qin/Redmi 重枚举；机制 OBSERVED、具体部件 INCONCLUSIVE；仅重启 Pi 一次，未写/刷写/重启 Qin。此前 E-019：公开 TWRP 设备树溯源 + ConfigFS USB 修复 overlay/静态 unsigned 候选 `dd55fa68…`，未刷写/未重启、runtime NOT_TESTED；此前 E-018：sign.pem = AOSP testkey_rsa4096（仅匹配顶层 vbmeta 7728e30f…，不匹配 recovery chain 64ed81bb…）；dis_avb 工具链在 Pi 就绪但未实机验证；未写设备/未重启。此前记录：2026-12-19 E-016 后：设备 built-in 文本符号 36,869 与 stock 12117 nm 完全相等（双向差集 0）；候选 E-010 缺 220/多 3,056；FTS 完整符号集不一致（82/155/common 56/missing 26/extra 99，H-010 降级）；0003 删 AW87339 三 cfg_loaded 回调；SPIDEV 12 符号与 config 矛盾；仅离线静态。此前 E-009：AW87339 v1.3.2 主驱动候选入树构建 0 warning、设备双驱动 sysfs 只读观测、stock board hook/receiver 字符串线索；E-008/E-007/E-006 证据保持）。所有已入库文件哈希以 `research/evidence/2026-12-19/SHA256SUMS` 与本文为准；二进制原件保存在本机 `C:/Users/drq-b/dsh/qin2pro-local/`、Pi `/home/pi/spd-tools/qin2pro/` 与 `/home/pi/spd-tools/q2p-intl/`，不入公库（含 IMEI/MAC/序列号/专有二进制）。

## 1. 项目规范
| 材料 | 来源 | 大小 | SHA-256 | 位置 |
|---|---|---|---|---|
| AGENTS.md v1.0（218 行） | 用户附件（2026-12-19） | 17427 B | `f5568fa2c9a406f66f4b407435996813f6888279e45ac8528d0c9b9fb0a2e5f2` | `AGENTS.md` |

## 2. 公开源证据（research/evidence/2026-12-19/）
| 文件 | 来源 | SHA-256 |
|---|---|---|
| hx_Makefile | Hadenix @02656cbf Makefile | `665e25d62a02d4d29514d13f2cc0bb31f7bbe4e0872f35be4c163978820fda31` |
| hx_defconfig_A1_EU | git show HEAD:arch/arm64/configs/sprd_BY_A1_EU_Alpha_sharkl3_defconfig | `7a62ed9d4aa7b668fec53a6750530cca81fb03ee47e9854d3c0721b73239f635` |
| hx_defconfig_sharkl3 | git show HEAD:arch/arm64/configs/sprd_sharkl3_defconfig | `ed1249da40330d83ab7a66b1d92f6c5505cea1ec48188c101550240b61c9c5af` |
| kx_Makefile | KevinXu07 @55ba83c0 Makefile | `f47cacd7bb93e727acec52d0360dea3057877b3297ecf81169986851d80fb836` |
| kx_README_qin.md | KevinXu07 README.qin2pro.md | `8fd2d06761fafa33a6a658a2605e14f803b1889bc9eb7346f84f678390397a87` |
| kx_defconfig | KevinXu07 lineage_qin2pro_defconfig | `9aed3cad58f0fa01d9e4b77dac42a36c9b8bef90309efc1fc5fccfd98098a113` |
| kx_merged-sp9863a-1h10.dts | KevinXu07 qin2pro-dtb | `af8d935c24096343c99af56e3a7cd0cdd4e357e50cfb05e65151b671af87b92f` |
| kxd_BoardConfig.mk | KevinXu07 device BoardConfig.mk | `d391ecaaa4733b6ee5eff0fe10ef8b70d717efaa23f2ef7c4293fae04219d831` |
| kxd_init_rc | KevinXu07 rootdir/init.s9863a1h10.rc | `d5a1621dd4dd478a29ec56f670257a9c94aa0b782852eba07713c83e56e26ec5` |
| kxd_display.md | KevinXu07 docs/display-validation.md | `69ac5ca338cf85fac2c6d99964b205965270c4549a955a9ec5ebab95ca1cc19d` |
| kxd_conn.md | KevinXu07 docs/CONNECTIVITY_AUDIT_20261009.md | `3ee7a6a378bb42b37dc220f3fba0ef7a4da95accdd5b25035e77a907b15beb85` |
| ks_BoardConfig.mk | Kscope BoardConfig.mk | `dedaac3e1fd148df9a746049987af08f59eb6ecb4d1c2300d30cdca4ebe4be32` |
| nos_BoardConfig.mk | nos1609 BoardConfig.mk | `07596b75d74a429b5e8ed6a4fb5eca484095e08c07b6361465a3c2d47715178e` |
| nos_README.md | nos1609 README.md | `9670467cb8420b385c6cf139a9dafc82a673518d14a1a96646aa41398cc723f8` |

## 3. 设备只读取证（文本，已入库；来源为 qin2pro-local/logs 与 work/dts）
| 文件（research/evidence/2026-12-19/ 或 kernel/configs/） | 来源与转换 | 大小 | SHA-256 |
|---|---|---|---|
| `kernel/configs/qin2pro-device-4.4.147.config` | /proc/config.gz（gzip 24515 B）解压；经 Pi adb -d + su 只读采集 | 108482 B | `d5cd8a5c0e3d24513a83f77650dd8690b38d6b047a0450482f700f8931bb0169` |
| dev_dtb.dts | device raw/small/dtb（SPRD 容器，FDT @0x800，150305 B sha 4584d71b...）经 Pi dtc 反编译 | 205123 B | `473c67c6b1022d5c161ccf11b9a48985cbd72875aba6fd7ddf97d6f903666b42` |
| dev_dtbo.dts | device raw/small/dtbo（DTBO table 5933 B，entry FDT 5869 B sha 3560bb2b...）反编译 | 6421 B | `5ff3b4fcfecca5838e9b9871d557dc269260f4c6b69582a0bce2ecd7c340717d` |
| dev_runtime.dts | /sys/firmware/fdt（281377 B sha 629f055a...，DTB+DTBO 合并）反编译；**bootargs 中 `androidboot.serialno=` 值已替换为 `<REDACTED>`（脱敏版）** | 210837 B | `c2a24bb9b6de7704aca576e6509bde80b1d03fa6fe3684c6e4ac01f279c92d7d` |
| pac_dtb.dts | PAC extracted/dtb.img FDT（150337 B sha 97cdb5f3...）反编译 | 205152 B | `6338ba1fca56fe0a6119218484e1797f5d5ef59aa3c08928158529c8e6c181a8` |
| pac_dtbo.dts | PAC extracted/dtbo.img（与 device 前 5933 B 相同） | 6421 B | `5ff3b4fcfecca5838e9b9871d557dc269260f4c6b69582a0bce2ecd7c340717d` |
| uboot_log.printable.txt | raw/small/uboot_log（4194304 B，非零 31602 B，sha cee76cc3...）可打印化 | 32328 B | `6f967ea0c14990aef5b1c75af554ce98b6c43693870c0e9eec2ace89eb8936f8` |
| pstore-console-ramoops-0.txt | /sys/fs/pstore/console-ramoops-0（只读） | 804 B | `7724d09eaa48a3e684f10d02f4e193de5fc34f4ca1da2ba2c740539bda6612ac` |
| device_sizes.txt | device-backup/raw/small/sizes.txt（35 分区大小） | — | `d40c29403a837b513a6a8962fdd4edfb2ed32220106f98bdaee9ebf1c96e1964` |
| device_modules.txt | /proc/modules | — | `bbef1fc12e7559dc6049a09785fd2a237097b0550664e0d4824e2d6ae69eb9ca` |
| device_input_devices.txt | /proc/bus/input/devices | — | `7daa18566ef9a941a46e2bffad2f9f7480c3d0a53ecf174188334befdab2d762` |

E-004/E-005 静态派生证据（同目录，纯文本已入库；无 IMEI 明文）：
| 文件 | 内容 | 大小 | SHA-256 |
|---|---|---|---|
| pac_identity_static.txt | 国内 PAC 身份/分区/XML/FDL 字符串（E-004） | — | `0bb22f5d7989e9f21058359605df8cfe1ae090ed1459d501260ade9593d53bb0` |
| q2p_intl_buildprops.txt | q2p 国际版 ZIP/PAC 哈希、三层 build.prop 摘要、ZIP 时间与内容（E-005） | 2936 B | `228e53ba037874b1b3f69d7b06886ba2fd190f33f5d3dc788c4d4941370a3ff7` |
| q2p_intl_avb_verify.txt | 各镜像哈希/大小、AVB verify_image 结果、vbmeta 顶层/chain/footer/hashtree 参数与局限（E-005） | 5895 B | `2a85b2d1f06c0eda17d20b4e8f1d97fecf33c6b9e41b7fdb7b9069eda709a804` |
| q2p_intl_nv_summary.txt | 设备 NV 分区哈希、l_modem 三处对比、两版 XML NVBackup 差异、通用 NV blob 哈希（E-005） | 2864 B | `458bb49e7353264c7e1c859c927165afc00228485e5667537c5bb32b79f03134` |

未入库的原始只读日志（含序列号/IMEI/MAC）在 `C:/Users/drq-b/dsh/qin2pro-local/logs/device/`：cmdline、getprop、dmesg（200623 B/2374 行）、kallsyms（1906498 B/48960 行？实测 48809 t/T）、interrupts、iomem、partitions、pm_stats、sys_class、vendor_modules、runtime_fdt.bin、pstore-pmsg-ramoops-0.bin（32756 B）等。

## 4. 私有二进制材料（不入公库；本机 qin2pro-local/ 与 Pi /home/pi/spd-tools/qin2pro/）
| 材料 | 大小 (B) | SHA-256 | 说明 |
|---|---|---|---|
| Qin2Pro_Ver1.1.8_by_Sillage.pac | 4,987,432,615 | `04c213ec764d1383580c6ec67bf6f872fccfa51bc6a6505c2476c799e32486d7` | 内容为 Qin 2 Pro Android 9 原厂发布构建 251（2020-11-06，user/release-keys，C-023）；XML 头注释由 Sillage 整理；整包 eMMC 刷写行为未验证（C-026） |
| extracted/system.img | 4,294,967,296 | `8c717ec134938f219b2d76087f97cf2f2d2e661ec202f3436f522892384b1fed` | ext4 原长 4,227,117,056 B + AVB footer；build.prop Android 9 build 251；超现网 system 3,145,728,000 B |
| extracted/vendor.img | 419,430,400 | `f343757f97466c18684e59e78e73f89f1a05731e17b239b2f5471ab9f88ca849` | 原长 412,729,344 B + AVB footer；vendor build 251 Qin 指纹，board sp9863a_1h10 |
| extracted/product.img | 104,857,600 | `5a68e8f10c0b7e84637391de4986a5bd282cca650848c49d4522e00804e0d4f7` | 原长 103,116,800 B + AVB footer；product build 251 |
| extracted/boot.img | 36,700,160 | `ee2bd8c9705755655a80f3047e216863ebd2ed3cbc999146f3c887deac7973b3` | kernel #1 sha 2f176076...，ramdisk_size=0 |
| extracted/recovery.img | 41,943,040 | `c6ab4836e699a3643b4859d4095cf5bfb305d1ce7094234aa7d97d0c88ab3c8e` | ramdisk 6728547 gzip sha 13adda79...，recovery_dtbo_size 5933 |
| extracted/dtb.img | 8,388,608 | `7ef51489d48d03bbde4988775be5dc08e6306977998fb33df540ef1defd2a547` | FDT 150337 B sha 97cdb5f3... |
| extracted/dtbo.img | 8,388,608 | `1c433334bd6e6f01b8aafe882e0592ddb2ded69e4d34748d80913807eb508c4b` | entry FDT 5869 B sha 3560bb2b... |
| extracted/vbmeta.img | 1,048,576 | `bd46dd13b0472115c2a2893d4fd2af87462a940c07736608f8205f178e25072b` | 与设备 vbmeta_bak 一致 |
| extracted/Qin2Pro_Ver1.1.8.xml | 21,317 | `2bd0d675b37b3b651b97ac1b58d7096d433ddad019629b3190fa4d15d273c508` | XML 36 分区 / 34 File / 29 文件 |
| device-backup/q2small.tgz | 57,109,282 | `63ff1f08cd38c36e3b437155c366ed80c78e77c40a4f6ffd113bf84b335b52c5` | 31 分区 + sizes.txt（含 IMEI/NV，私有） |
| raw/small/boot | 36,700,160 | `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a` | 干净备份；kernel sha d8fd3603...；ramdisk 7202610 gzip |
| raw/small/dtb | 8,388,608 | `6367f216993e2fb77bb9837fdfd75ef39eac6fb0cefe4fa438189bded1ec029b` | FDT 150305 B sha 4584d71b... |
| raw/small/dtbo | 8,388,608 | `64387c31b91f80249e9594c34708f7fe562bce7bf67122f16f1547a5edfb80d2` | 前 5933 B 与 PAC 相同 |
| /sys/firmware/fdt（拉取副本） | 281,377 | `629f055a24fcfb85d28c518cef401447c7ce875f7d82148cdf13164d29157607` | 运行时合并 FDT |
| device-backup/raw/small/uboot_log | 4,194,304 | `cee76cc3748d731358f01a3989ffbcd21c5854d74d5b9e407d98d0e3b8fd800f` | U-Boot 日志分区 |
| device-backup/sdcard tgz | 519,968,244 | `3bd081203cfee7e2d0d7bd4939af5a2cf9997df5184b18e850670fbf2df332e7` | /data/media/0 51 文件（私有） |
| boot-active.img（损坏） | 36,781,224 | `6f0f72b6...` | adb exec-out 文本膨胀损坏，禁用 |
| boot-trim.img（损坏） | 36,700,160 | `6358568e...` | 同上，禁用 |
| dtb-active（损坏） | 8,388,836 | `2729180e...` | 禁用 |
| dtb-trim（损坏） | 8,388,608 | `9c6d98ba...` | 禁用 |

## 4a. 私有二进制材料 — q2p 国际版包（E-005；不入公库）
Pi 路径：ZIP `/home/pi/spd-tools/q2p国际版系统.zip`；解压 `/home/pi/spd-tools/q2p-intl/q2p/`；PAC 解包 `/home/pi/spd-tools/q2p-intl/extracted/`（unsparse 子目录）；设备只读镜像 `/home/pi/spd-tools/q2p-intl/device/`。
| 材料 | 大小 (B) | SHA-256 | 说明 |
|---|---|---|---|
| q2p国际版系统.zip | 1,473,412,138 | `5390e2791e25ef4d6e1cdbf6ef32afb3fd196333716222fa6b02edd11abbe243` | 含 PAC、ResearchDownload R23.19.3301、SPRD USB 驱动；私有；2026-12-29 已拷到本机 `D:\Downloads\q2p国际版系统.zip` 并重算一致（完整固件清单见 handoff/FIRMWARE-INVENTORY.md） |
| s9863a1h10_Natv-user-gms_SHARKL3_9863A_9.pac | 3,551,458,525 | `f3ad3d4e509528deaaecf4338442a5c12d27d10ae89f6ff07b83708222b2ce36` | build 12117 内容；XML 含 FlashTypeID=1/NVBackup 等 |
| extracted/system.img | 3,145,728,000 | `b2d2343b98c077b6479e64eb23b56a2240879e6e8ac5fb07d7c94d9905fb124d` | SPRD 12117，Android 9；与现网 system 分区同尺寸 |
| extracted/vendor.img（sparse） | 238,481,640 | `92562f48c58b7a6f108e268ae8c50abf4207322a8d44d16571c8a650f8c21b` | sparse 原始文件 |
| extracted/unsparse/vendor.img | 419,430,400 | `7920e65531b99ee1badd30cbd9a0abf324290549718292f89b3fa5d84619108f` | unsparse；与设备 vendor 内容一致（仅用户改动差异） |
| extracted/product.img（sparse） | 1,740,984 | `9973998b5026fbd2d9d3ec9a77c395db51ad40fa601d4416fd308373e5917ce1` | sparse 原始文件 |
| extracted/unsparse/product.img | 104,857,600 | `6668f4a8aa61bfe026e1532a62769b23d31dd12f75231ea1c4383524c6ecdf98` | unsparse；与设备 product 内容相同 |
| extracted/boot.img | 36,700,160 | `97a1ca7441910e59bc72527c2b046f741c9fe223f6b4eaa4e212d475a5033b8b` | kernel 9b3e411b...#1 Mar 23 2020；ramdisk_size=0 |
| extracted/recovery.img | 41,943,040 | `cf5b8caf3f4d51ba0dfba71e47a55b811016e97d0865110ad671c1bc8157e5a9` | 同 kernel；ramdisk 8,009,714 B gzip sha 158f8bdd... |
| extracted/dtb.img | 8,388,608 | `6367f216993e2fb77bb9837fdfd75ef39eac6fb0cefe4fa438189bded1ec029b` | FDT 153,600 B；与设备 raw/small/dtb 逐字节相同 |
| extracted/dtbo.img | 8,388,608 | `64387c31b91f80249e9594c34708f7fe562bce7bf67122f16f1547a5edfb80d2` | 与设备 raw/small/dtbo 逐字节相同 |
| extracted/vbmeta-sign.img | 1,048,576 | `bd46dd13b0472115c2a2893d4fd2af87462a940c07736608f8205f178e25072b` | 与设备 vbmeta_bak 逐字节相同；11 个 chain descriptors |
| extracted/l_modem 镜像（SC9600_sharkl3_pubcp_VSIM_modem.dat） | — | `92ca9bd86203e91652999b905625956bc814795c4090c66c5a0c3a56b3e9c6fa` | 与设备 l_modem 相同；AVB hash mismatch 三处共有（C-030） |
| device/vendor_dev.img（设备只读） | 419,430,400 | `61eb69148e0bc1ffbff73bcc45b34c428cf22ec4d0d8fa3300fb8677ce95f811` | vendor 整分区哈希；内容=12117+用户改动 |
| device/product_dev.img（设备只读） | 104,857,600 | `b444c253dc1e1c7b15f30d327fcf8150c2d00dc24d58424257e02d91a75cc123` | product 整分区哈希；内容与包一致 |

## 4b. E-006 静态派生证据与工具原件（2026-12-19；工具二进制不入公库）
入库文本证据（`research/evidence/2026-12-19/`，sha256 已追加到同目录 `SHA256SUMS`）：

| 文件 | 内容 | 大小 (B) | SHA-256 |
|---|---|---|---|
| avb_chain_intl.json | 国际版 vbmeta/11 个 chain 子镜像公钥逐字节比较（`scripts/avb_chain_check.py --json`） | 6785 | `1d8718e3c3d4845edc10663c917a448767b50b2929a3353525d14439e63e1d79` |
| avb_chain_domestic.json | 国内 PAC vbmeta/11 个 chain 子镜像公钥比较 | 5795 | `5a59230bac47f924fa99a9e1d745e7d5041249d02a089ece4c72407b5df2100d` |
| chain_intl_verify.log | 国际版 `avbtool verify_image --follow_chain_partitions`（止于 l_modem digest mismatch） | 2614 | `1e8126ae32a7226afe4f9056c746eb764ea06a9b222f8dd8b63c0f3cc297d209` |
| chain_domestic_verify.log | 国内 PAC 同命令日志（止于 l_modem） | 2614 | `6266966bf0ccadb7427dc47b4fc42f6bdbd08be756018b0cc5996625631e057d` |
| chain_domestic_remaining_verify.log | 国内 PAC 剩余 l_ldsp/l_gdsp/pm_sys/dtb 单独 verify（全通过） | 959 | `a90b6e06adbed4ce6b0d5752fd29ddedf35f3aa80a12af68a192f462703fc7ac` |
| rd_ini_excerpt.txt | ResearchDownload.ini 节选（Selection/Options/NV/GUI/Download_Packet；GBK 解码） | 1723 | `5607e1ba0edef2264c713c39d7332fe83b304d975316850d3b2077fcb3e64d72` |
| rd_xml_excerpt.txt | 两包 XML 节选（FlashTypeID/NVBackup/IMEI/Calibration/文件/分区） | 8408 | `37e0b67f814d8df316349cfa1afc8fea330f0378d90435d2cdef5e7444144f40` |
| rd_static_strings.txt | ResearchDownload.exe / BMAFrame9.dll / BMPlatform9.dll 的 PE32 机器与 ASCII/UTF-16LE 关键字串及偏移 | 3998 | `cf1dba8c27ef5016ee572d9da2838fde33c7d250cd230b19270c2fe09d2f05c8` |

私有工具原件（Pi `/home/pi/spd-tools/q2p-intl/q2p/ResearchDownload_R23.19.3301/`；未执行、未入库）：

| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---|---|---|
| ResearchDownload.ini | 22,619 | `74223bff3b6531d651d59a67530337100ed6d518bc5f2b32b3f99a6cfe7103a5` | ZIP 条目 `q2p/ResearchDownload_R23.19.3301/ResearchDownload.ini` 字节相同；CRC32 0x5f5f8636；Repartition=1/EraseAll=0/SaveToLocalFlag=0 |
| ResearchDownload.exe | 1,847,808 | `c324325e72c36178995ddc08109a914b2b842912f3d4a7db949eb52df304fe39` | PE32 x86（machine 0x014c）；IMEI/EraseAll 警告字串 |
| BMAFrame9.dll | 314,368 | `64bbb87baf384d42a3b5243a9a675cac7400f64538ecb37c7a57cd07c4b88843` | PE32；XML 标签 NVBackup/BackupFlag/FlashTypeID |
| BMPlatform9.dll | 306,688 | `5dfafe8d7bf6707fd6c08a3d25ef3252c404298a4d822b9f83569832169ffb85` | PE32；Repartition/EraseFlash/CheckEmmcPartition 等字串 |

生成环境：Pi 10.144.144.2 Python3（只读解析 INI/XML、提取 PE 字串；脚本 `/tmp/gen_e006_evidence.py` 未入库）；AVB 验证用 `/tmp/avbtool.py`（AOSP main avbtool，未入库）与仓库 `scripts/avb_chain_check.py`（已入库）。所有观察均来自静态文件读取，未运行 ResearchDownload/PE 二进制。

## 4c. E-007 构建证据与产物（2026-12-19；P2 构建层面）
- 源：Hadenix `4.4.147` @ `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`；云端 VM（los-b1，Ubuntu 22.04 x86_64，8 vCPU，31GiB，IP 当次 34.30.92.160）工作树 `/home/drq-b/projects/qin2pro/src`（`git clone --depth 1 --branch 4.4.147`，936M，除未跟踪 `arch/arm64/configs/qin2pro_stock_defconfig` 外干净）；输出 `/home/drq-b/projects/qin2pro/out/build-gcc49`。经 `cloud-idle/project-build.sh --project qin2pro`，使用用户授权的 johnsmith gcloud 账号（johnsmith02439xxxx@gmail.com）、项目 cloud-engine-4999、zone us-central1-a，未改默认 gcloud 配置；共享锁 `/tmp/cloud-idle-build.lock`，hold 自动释放。
- 工具链：LineageOS 镜像 `https://github.com/LineageOS/android_prebuilts_gcc_linux-x86_aarch64_aarch64-linux-android-4.9`，branch `lineage-19.1`，commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc`，archive 5e030eafe024784a73cdf47e6936ac0dbfc763dc.tar.gz；解压至 VM `/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9`（74M）；`real-aarch64-linux-android-gcc (GCC) 4.9.x 20150123 (prerelease)`，`-dumpmachine` 为 `aarch64-linux-android`，与两版原厂内嵌内核编译串一致。其 `bin/aarch64-linux-android-gcc` 与 `bin/aarch64-linux-android-g++` 原为 `#!/usr/bin/python` 包装脚本，VM 无 python2 ⇒ 仅将这两文件首行改为 `#!/usr/bin/python3`。Ubuntu GCC 11.4.0 首次构建失败（退出码 2，`logs/E-007/build-gcc11.log`），未采用。
- 构建命令：`export ARCH=arm64; export CROSS_COMPILE=$PROJECT_ROOT/toolchain/aarch64-linux-android-4.9/bin/aarch64-linux-android-; make O=$PROJECT_OUT/build-gcc49 qin2pro_stock_defconfig; make O=... olddefconfig; make O=... LOCALVERSION= -j$(nproc) Image; make O=... LOCALVERSION= -j$(nproc) modules`（`O=` 目录、`LOCALVERSION=` 必须保留，否则浅克隆无 tag 产生 `4.4.147+`）。

入库证据与日志（证据哈希已追加到 `research/evidence/2026-12-19/SHA256SUMS`，12 个日志哈希见 `logs/E-007/SHA256SUMS`）：

| 文件 | 内容 | 大小 (B) | SHA-256 |
|---|---|---|---|
| `research/evidence/2026-12-19/e007_build_summary.txt` | E-007 构建摘要（源/环境/工具链/配置差异/产物/边界） | 8043 | `3196c73e4ace4e2bd4312614ffcec9b95feaca6168268b825c41936dee2bfdac` |
| `research/evidence/2026-12-19/e007_kernel_image_check.txt` | 两版原厂内核 + E-007 Image 的 Image header/IKCONFIG 静态核验输出（已脱敏 `<user>`） | 1914 | `91beaa9fe7bc1a0aaf1305cb871465506a772e8583557270e2db2645678cd587` |
| `kernel/configs/qin2pro_stock_defconfig` | 与 `qin2pro-device-4.4.147.config` 逐字节相同的构建输入 defconfig | 108482 | `d5cd8a5c0e3d24513a83f77650dd8690b38d6b047a0450482f700f8931bb0169` |
| `scripts/kernel_image_check.py` | arm64 Image header/version/IKCONFIG 解析与 `--out-config`（标准库） | 2760 | `e649ab99ce49b4cb25af2576f0d494d3db6e9df8f95f7fb5da39e66439fca047` |
| `logs/E-007/build-gcc11.log` | Ubuntu GCC 11.4.0 失败全量日志（退出码 2） | 19095 | `420c0abf6a020df5d3597ed39872c5a7b92dfa799c7ae348fd500b3e64734299` |
| `logs/E-007/build-gcc49.log` | GCC 4.9 首次全量构建日志（v1，release `4.4.147+`，未采用） | 114581 | `a83219302c0b3852312e4072e945d9d7749cec3652a70a73f32cbcf375e23d5a` |
| `logs/E-007/build-gcc49-v2.log` | `LOCALVERSION=` 重跑（release `4.4.147`，Image sha `0f83a898…`） | 1595 | `f397536bfb77cc6e9a7569cd9e28c6c9834a4206f53f56499f3d5e17c48b2484` |
| `logs/E-007/build-modules-gcc49.log` | GCC 4.9 首次模块构建（v1） | 976 | `1265b30e1d8e4b21db29515f9a691b5565030e58fc43829e8c403715071fefd7` |
| `logs/E-007/build-modules-gcc49-v2.log` | `LOCALVERSION=` 模块重跑（`MODPOST 2 modules`，vermagic `4.4.147`） | 889 | `b3ef39d01277b5e6feef57decf04dff0d8c803262b2136d1ca86d00f6a911a99` |
| `logs/E-007/defconfig-gcc11.log` | GCC 11 defconfig 生成日志 | 715 | `74630b4f2ab3b89277777cd3515bd191b992e7ab571298bad4d4e1332881eb53` |
| `logs/E-007/defconfig-gcc49.log` | GCC 4.9 defconfig 生成日志 | 715 | `3b1b769960a72ffd9343ba6fdf10436a01efd94d3e8a4c48e4ce06ac0ece844d` |
| `logs/E-007/config-after-olddefconfig.diff` | olddefconfig 后 `.config` 对原厂 config 差异（67 行） | 2369 | `55fe1996ba7251b6d6d68e1e818af04cd1db8590a071629eb2016b514c92916f` |
| `logs/E-007/config-after-olddefconfig-gcc49.diff` | 同上的 gcc49 副本 | 2369 | `14d7c40105d5a294555799a92b79532d907b984c78142025a2a0d36d1429c132` |
| `logs/E-007/toolchain-download.log` | 工具链下载日志 | 713 | `a2c7e4c993bee0034f3e24a460283ec16a3817b521e0be0fdae6cac62187753a` |
| `logs/E-007/toolchain-gcc11.txt` | GCC 11 版本输出 | 62 | `d25a46e1a41b25939688a1eec845b324a3de5eefd682d0afbe0908069c272aaa` |
| `logs/E-007/toolchain-gcc49.txt` | GCC 4.9 版本/目标机输出 | 87 | `e96571675e9feb925b99ef24ac28d9469aa13e4bb076478752ffde4967266ab2` |

私有产物（不入公库；本机 `C:/Users/drq-b/dsh/qin2pro-local/E-007/`，VM 保留 `/home/drq-b/projects/qin2pro/out/build-gcc49` 与 E-007-bundle）：
| 材料 | 大小 (B) | SHA-256 | 说明 |
|---|---|---|---|
| `artifacts/Image` | 17,080,928 | `0f83a8988a330546366088abfa7d8c9c8b62d10112b38eda955259277d1a7934` | GCC 4.9，release `4.4.147`，0 warning；非 boot.img、未启动 |
| `artifacts/Image.gz` | 6,906,510 | `741b7c82d58c1203eb7ebbf94d9854b1bc48c0e6ba85858add8d9e9079280d7e` | Image gzip |
| `artifacts/leds-sprd-bltc-rgb.ko` | 266,240 | `7ee91716ed7852268eb96bf70d3fb073d5215cd488f6aaea3031587a4e15d545` | vermagic `4.4.147 SMP preempt mod_unload modversions aarch64` |
| `artifacts/sprd_vibrator.ko` | 234,168 | `df1900ff009878210f58fc9b695d393f3adb9c1eb550134044a05647c4378d7c` | 同上 |
| `config/build-gcc49.config` | 108,866 | `c05ec54a79fc73d2528cd71538a1f6ff5f68b7c11a1853276e0300e29951a80c` | 与 Image 内嵌 config 逐字节相同 |
| `config/embedded.config` | 108,866 | `c05ec54a79fc73d2528cd71538a1f6ff5f68b7c11a1853276e0300e29951a80c` | `kernel_image_check.py --out-config` 导出 |
| `config/compile.h` | 298 | `2f5b54482efb31e95c820c9776667848d5e90903a549b118deb28a2578196354` | `#2 SMP PREEMPT ...`，LINUX_COMPILER GCC 4.9.x 20150123 |

注：E-007 仅构建 raw Image + 2 模块，未构建 boot.img/recovery.img/DTB/DTBO，未改内核源码，未刷写/启动/操作设备；Image 内 UTS_VERSION 含构建时间/用户/主机（公开证据已脱敏），逐字节复现需固定 KBUILD_BUILD_TIMESTAMP/USER/HOST（未做）。

## 4d. E-008 构建/静态证据与产物（2026-12-19；仅构建/静态，未启动/未刷写）
- 源/环境：Hadenix 4.4.147 @02656cbf；los-b1 源树 `/home/drq-b/projects/qin2pro/src`、输出 `out/build-gcc49`（native DTB）与 `out/build-bringup`（bringup 内核）、E-008 中间产物 `out/E-008/`；工具链同 §4c（GCC 4.9.x 20150123 prerelease / GNU Make 4.3 / 8 vCPU）。
- 源码/配置（项目仓库入库）：
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---|---|---|
| `device/dts/sp9863a-1h10-qin2pro-native.dts` | 23,308 | `cb3f07c6a6e446f0dfdfc2a8aac50235c004b39a75090947badbcea83505d525` | 设备 DT 语义重建 native 源 |
| `device/dts/sp9863a-1h10-qin2pro-overlay.dts` | 4,243 | `aebe9fe4ccfc247c7854bcfba5121e0be0117173b8f0390b196e5f6b9a740624` | 设备 DTBO 语义重建 overlay 源 |
| `kernel/configs/qin2pro_bringup_defconfig` | — | `ad9655cc42eb0a96cac54322ce28400e852f53cd72ea6771bef54ba6119ae916` | stock config + 触摸 8 行改动（adaptive off / ZTE_TOUCHSCREEN / FTS_V3 / firmware_default） |
| `kernel/patches/0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch` | — | `1a0191a34658a29b577c9050926a31a1ec1f20ecc8349bc2c4f23487d1cc9d2c` | 5222 行；含 sprd/Makefile、sharkl3.dtsi(pwms→pwm@40260000)、两份 DTS、bringup defconfig；树内 reverse check rc=0 |
| `scripts/dts_diff.py` | — | `395133a19e06281a823f2cd34ff4aa42ff2e9de47aabc37572d8a7b3911f159a` | FDT 语义差分（忽略 phandle 数值重编号） |
| `scripts/pack_bootimg_qin.py` | — | `6c196cae983f01229e72a8064e11c1dd6142d00e8fe8f7ed366540c3a47bcfd7` | stock header v1 静态封装 unsigned boot.img（仅改 kernel_size） |
| `research/NOTES-008.md` | — | `a5b29f41223873d1bfc37d7203e92b3b3fe23de58eed35f820b72ccbcb9d6e0b` | E-008 实验记录 |
| `logs/E-008/SHA256SUMS` | — | `c295093680e18383503283948835143a6b5fa19eba9f296613de2c58c66df845` | logs/E-008 清单（SHA256SUMS.qin 记录 VM 上 DTB/DTBO/merged 哈希） |

- 入库证据文本（`research/evidence/2026-12-19/`，sha256 已追加到同目录 `SHA256SUMS`；`sha256sum -c` 全部 OK）：
| 文件 | 内容 | 大小 (B) | SHA-256 |
|---|---|---|---|
| `e008_build_summary.txt` | E-008 构建/静态摘要（环境/命令/哈希/语义差分/boot 包装/局限） | — | `6c077c24e84f9b55377e609a9429e3ba751bb1dd7c4257a6203a2920978c3109` |
| `e008_build_env.txt` | GCC/Make/nproc | 80 | `fbeadf694112c98e0797d3d249f79d9679557f95855deb9005e2c0c2278b290a` |
| `e008_config_diff.txt` | stock vs bringup resolved 配置差（3296/1192 → 3313/1193） | 1099 | `b20f3a995971a33a96fb74c5fb6b35ce9ce86af76a93964037b56682469bd37f` |
| `e008_config_touch.txt` | 构建后触摸配置 grep | 224 | `84e1ee2782b8731dc2b05178fde43a60006d0a842b906a42f86fa60df2a0c0c2` |
| `e008_defconfig_change.txt` | stock→bringup defconfig 8 行 diff | 905 | `1abf9577c1aa327e5d31a390a553c1bf44a070bb8af9e63edd64537896dc15fe` |
| `e008_dts_native_semantic_diff.txt` | dev_dtb vs qin_native（653 nodes/653、467 phandles、3421 props、real_diffs=0、4 phandle-only） | 280 | `ae5a24f36db62e36c945bfd3afb2c5e361613aa57edb92e01f8201a787c0d388` |
| `e008_dts_overlay_semantic_diff.txt` | dev_dtbo vs qin_overlay（32 nodes、5 phandles、84 props、real_diffs=0） | 274 | `d80ba7f21f5446be132f47844b35e41bd9cdc74005e95ba819635f49a17d623d` |
| `e008_dts_merged_runtime_semantic_diff.txt` | runtime FDT vs qin_merged（nodes 674 vs 668；only_A 7 scproc 子节点、only_B iq-mem；real_diffs=10；serialno 已脱敏） | 3301 | `583cf475e3e90829d4489814d5fb840686bb9fc722380e0a1cdf996a19a5048c` |
| `e008_image_sha256.txt` | Image/Image.gz/模块哈希与大小 | 273 | `f7a0cbff56b60fe65f1518b44fbbca7b644daf450ff0fecda95c7601dbc1e489` |
| `e008_modules_sha256.txt` | 两模块 sha256 | 295 | `a60711846645baf90c99ff854c2c7101bf5520990b54a1ed2753c78b84b9b8ac` |
| `e008_kernel_image_check.txt` | Image ARM64 header/version/IKCONFIG 静态核验（已脱敏 `<user>`） | 586 | `32db4cff12d084fbd4f36a20060ece0d5cbd4375750cd7d3fa0d9217e4f4ccfd` |
| `e008_boot_img_pack.txt` | boot 打包结果：模板/内核/输出哈希、header diff offsets [8,9,10]、payload 匹配、无 AVB footer | 544 | `7d60d6793e5b32d96870975c8f14392ac37390db7b5832eef173de45d4894c0a` |
| `e008_boot_img_inspect.txt` | bootimg_inspect 静态解析（36,700,160 B、kernel_size 17,287,520、ramdisk 0、id 6ac71db7…） | 988 | `4be1b58a9bcbbee04e12f11564464e49c57c9a9829f403663f25f511f6c8adaa` |
| `e008_boot_img_avb_inspect.txt` | avbtool 检查 kind None（无 AVB footer） | 119 | `222fbd6d03e12f7af9a8a0e8637bb426a14fbc78bf2fd362fb9e625526b52107` |

- 入库日志：`logs/E-008/` 含 12 个日志/配置/哈希来源文件（`build-bringup.log` 119,987 B、`build-imagegz.log`、`build-qin-native.log`、`defconfig.log`、`olddefconfig.log`、`config-touch.txt`、`build-bringup-env.txt`、`image-sha.txt`、`modules-sha.txt`、`fdtoverlay.log`、`SHA256SUMS.qin`、`qin2pro_bringup_resolved.config`）与 `SHA256SUMS`；`sha256sum -c logs/E-008/SHA256SUMS` 通过。已删除旧的 Hadenix `dtc-*.err` 警告日志以免混淆。
- 私有产物（不入公库；`C:/Users/drq-b/dsh/qin2pro-local/E-008/`）：`artifacts/Image` 17,287,520 B `04d68891…`、`artifacts/Image.gz` 6,991,795 B `ca31058f…`、`artifacts/sprd_vibrator.ko` 234,168 B `4ff29dc7…`、`artifacts/leds-sprd-bltc-rgb.ko` 266,240 B `f8b81dcd…`、`boot/boot-qin2pro-e008-unsigned.img` 36,700,160 B `20a3b350…`；`config/` 中含内嵌 config 副本（sha `2784187e…`）。
- VM 产物：`$PROJECT_OUT/E-008/{qin_native.dtb,qin_overlay.dtbo,qin_merged.dtb}`（sha 570e2add…/6704c44d…/7a82b573…，见 `logs/E-008/SHA256SUMS.qin`）、`build-gcc49` 与 `build-bringup` 输出目录、`touch-symbols.txt`。
- 注意：`e008_boot_img_*` 为私有 unsigned 镜像的静态证据，非可刷签名镜像；AVB/签名与 bootloader 接受条件 UNKNOWN。

## 4e. E-009（2026-12-19，AW87339 驱动候选构建与设备只读观测）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---|---|---|
| `kernel/configs/qin2pro_aw87339_defconfig` | — | `8a8a4a621b246b4fdd70b1cb7600f6730e3438973290e93be3cb4460125a1ce5` | qin2pro_bringup_defconfig + `CONFIG_SND_SOC_AW87339=y` |
| `kernel/patches/0002-sound-soc-codecs-add-aw87339-driver.patch` | 143,175 | `cbc50e772fa9ff9635139f518db0df722ec600927d617b5f10801154b75eae4e` | 5321 行；候选 Kconfig/Makefile/aw87339_audio.c/.h + defconfig；树内 reverse check rc=0 |
| `research/NOTES-009.md` | 11,333 | `79ba2afc3989ee81f37b4a2b56401932e0721e19df6bc3c46372750ae4afb809` | E-009 实验记录（PASS 构建/静态；运行时 NOT_TESTED） |
| `logs/E-009/SHA256SUMS` | — | `fb24564d2cee517e8ae0a3f6c8f549363bf6afa3210ef2afd341ada28aa391e9` | logs/E-009 11 文件清单（sha256sum -c OK） |

- 候选源（公开）：Hadenix/kernel_umidigi_f2_mt6771_4.14 branch 4.14 commit `59170190293b7f56a81723edeb9357c232e809de`，`sound/soc/codecs/aw87339_audio.c` blob `b3712d887fde284ad0a03104f844998e9b1799d2`；下载件 sha `c802faea91635ea30be7500497dca6434fe67f107c3b2a0310a90d9d5a05517e`（23,823 B，v1.3.2，GPLv2，compatible `awinic,aw87339_pa`）；header `aw87339_audio.h` sha `ec938e60a9e801ac67e2f0dfbcabfa47b5bedfc98570e92388d0462e4cfcaf77`（3,800 B）。原文未入库，补丁中以 diff 形式归档；来源 URL：https://github.com/Hadenix/kernel_umidigi_f2_mt6771_4.14/blob/4.14/sound/soc/codecs/aw87339_audio.c 。
- 证据文本（`research/evidence/2026-12-19/`，已追加至同目录 SHA256SUMS；该 SHA256SUMS sha `ff8ad047…`，sha256sum -c OK）：
| 文件 | 内容 | 大小 (B) | SHA-256 |
|---|---|---|---|
| `e009_build_summary.txt` | E-009 构建/静态摘要 | — | `fbda72a10e8f25805208b4315dbfb426c07f96808c0f74a02a51948786ecebeb` |
| `e009_config_diff.txt` | bringup vs aw87339 resolved 配置差（仅新增 AW87339） | — | `b5c6e7996c543bf5250fad784c76cd6a6cd806fd63a0e253b41d0cf36e6b6aa2` |
| `e009_device_aw87339_sysfs.txt` | 设备 5-0059/5-0058 只读 sysfs 观测 | — | `a3bb3eb46dbb36b83d562e252ab5de0cb5e8b4bd3f3f640e71ba359e5900cc07` |
| `e009_image_check.txt` | Image ARM64 header/version/IKCONFIG 静态核验 | — | `9b9cab97944d9207fa63aac262e09c5e9d9dced55c3849b07e08ec50234cd6bb` |
| `e009_kernel_symbols.txt` | E-009 vmlinux AW87339/FTS 符号检查（43 行） | — | `e7f3e2aae18ffa365deebfa63851aa10c583f8478c7045a833604bb8f8093e3a` |
| `e009_stock_aw87339_strings.txt` | 原厂 251/12117 内核 AW87339/extpa 字符串（52 条）与公开检索零命中记录 | — | `0ac274fffab0491bb1e7ab357ca60c3aa4d9d5d766e7232ee6748e4dee66c982` |

- 入库日志：`logs/E-009/` 含 11 文件 + SHA256SUMS：`build-aw87339.log` 5b736634…、`build-env.txt` 0b8eef89…、`build-imagegz.log` ce0a0ded…、`config-key.txt` b3ccabc1…、`defconfig.log` 94be22b2…、`image-sha.txt` 3ca6b3fd…、`imagegz-sha.txt` 163f64f2…、`kernel-symbols.txt` e7f3e2aa…、`olddefconfig.log` 63b3f323…、`qin2pro_aw87339_resolved.config` 2758461e…、`rc.txt` 7888f35c…。
- 私有产物（不入公库；`C:/Users/drq-b/dsh/qin2pro-local/E-009/`）：`artifacts/Image` 17,288,160 B `5da4d8bc…`、`artifacts/Image.gz` 6,995,915 B `81f726a1…`；VM 产物 `/home/drq-b/projects/qin2pro/out/E-009/` 与 `build-aw87339`。
- 边界：E-009 仅构建/静态与只读 sysfs；未启动、未刷写、未测音频/固件加载。

## 4f. E-010（2026-12-19，AW87339 主/副驱动与 board hook 还原 + 构建；仅构建/静态）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch` | 57,878 | `94c7e13761a374291ac50dd78352b17ab7230afab7d64f3f9dbbcba9b486ccdc` | E-013 LF-only 更正版（2,111 行）；E-009→E-010 增量 7 文件（Kconfig/Makefile/主驱动/头/receiver/hook/headset getter）；clean baseline 依次 0001+0002+0003 全部 CLEAN APPLY（E-013）；旧 CRLF 版 310,906 B/11,081 行/sha `f21202a3…` 已取代（见 git 历史 7eb761c） |
| `research/NOTES-010.md` | 14,567 | `dd245ab342ce3c98ee99d7fc0753420f7ec496e627dacbc24ab99221348257e4` | E-010 实验记录（PASS 静态/构建；runtime NOT_TESTED；E-013 顶部历史更正） |
| `logs/E-010/SHA256SUMS` | — | `d4af18971a8d2011af12b067977b1a75001e5ed61bc4b09adc17cd3d5b8c3790` | logs/E-010 11 文件清单（sha256sum -c OK） |
| `research/evidence/2026-12-19/SHA256SUMS` | — | `88a360c7247bd58da057ac74235379ff3f75992bce55513a25d421892bb30a82` | 已追加 e010_* 5 文件（sha256sum -c OK） |

- 证据文本（`research/evidence/2026-12-19/`）：
| 文件 | 内容 | 大小 (B) | SHA-256 |
|---|---|---:|---|
| `e010_build_summary.txt` | E-010 构建/静态摘要 | 3,052 | `cf97fe01ffa211c5bbee6940e490a8f61643942c0510a42a0c4cde56f90e774f` |
| `e010_config_diff.txt` | E-009 vs E-010 resolved 配置差（完全一致） | 231 | `9941554aa7466758b628f1524c46e84762a1386001b9f9da0c8474f794b053ee` |
| `e010_image_check.txt` | E-010 Image ARM64 header/version/IKCONFIG 核验 | 665 | `2ee336b09d4d4fa4224f6e6c0354d51b1bdec9b5fb61f486e51889ff96046a60` |
| `e010_kernel_symbols.txt` | E-010 vmlinux 关键符号检查（137 行） | 5,978 | `edc2fe4c2add1bead009aca9d8f32d9f080b6d25033e5a20a47a0aad3ba0d931` |
| `e010_stock_hook_disasm.txt` | stock 251 hook 符号化反汇编切片 | 12,518 | `8f87e18ba1db3b63fa9897b77be87488189a0a61388e491bbd6344d367e79827` |

- 入库日志：`logs/E-010/` 11 文件 + SHA256SUMS：`build-env.txt` cc9209db…、`build-image-final.log` bce381c7…、`build-image.log` b4f78961…、`build-localversion.log` 98b3a65a…、`build-modules.log` db186f7e…、`defconfig.log` 7ec947a6…、`kernel-release.txt` 9dc2bc9a…、`key-symbols.txt` edc2fe4c…、`modules-list.txt` 2669806e…、`olddefconfig.log` a32f1053…、`qin2pro_e010_resolved.config` 2758461e…。
- 私有产物（不入公库；`C:/Users/drq-b/dsh/qin2pro-local/E-010/`）：`artifacts/Image` 17,304,800 B `a9e0c502…`、`artifacts/Image.gz` 6,997,906 B `52bd4626…`、`artifacts/leds-sprd-bltc-rgb.ko` `8d60495a…`、`artifacts/sprd_vibrator.ko` `f0bf5abe…`；`E-010/E-010/` 为 VM `/tmp/qin_e010_out.tgz`（sha `64e6c902…`）解包；VM `/home/drq-b/projects/qin2pro/out/E-010/` 与 `build-e010`。
- 源码修改（2026-12-19 内核树，未提交）：`sound/soc/codecs/aw87339_audio.c`（581 行，sha `58befcec…`）、`aw87339_audio.h`（100 行，sha `ccdb2a88…`）、`aw87339_audio_receiver.c`（547 行，sha `86c26dbc…`）、`sprd-asoc-card-utils-hook.c`（433 行，LF 规范化 sha `9eb72370…`；旧 CRLF `442ed377…`）、`sprd-headset-sc2721.c`（2647 行，LF 规范化 sha `15f6053c…`；旧 CRLF `7444a437…`）、`Kconfig`/`Makefile`。
- 边界：静态反汇编（仅 stock 251）+ 构建/符号 + 配置一致；未运行、未启动、未刷写、未测音频/GPIO/I2C/固件；12117 函数级对照见 E-011 §4g（静态指令等价）。

## 4g. E-011（2026-12-19，stock 12117 vs 251 AW87339/hook 函数级反汇编对照；仅静态）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-011.md` | 6,317 | `e971bcc374d05a75386daf57334ac7323eda4bd2ae3560ae478705f4d06c0d7e` | E-011 实验记录（PASS 静态指令级等价；runtime NOT_TESTED） |
| `research/evidence/2026-12-19/e011_stock_12117_vs_251.txt` | — | `1f8219b98a56d28db99a1520fbe4bf5c9eb3f42abd189abfa98032400895d5d0` | 12117 符号恢复 + 三区间归一化比较结果 + 默认表哈希（evidence SHA256SUMS 已更新） |
| `scripts/norm_disasm_diff.py` | — | `7a8d99b19bdab46baf5bc163a52938a60bcba8bf939e40055457f3fb32235005` | 归一化比较脚本（屏蔽数据指针/分支地址，输出 mismatch 计数） |

- 原始输入（不入公库）：`qin2pro-local/work/intl-boot/kernel` sha `9b3e411b…`、`boot_pac/kernel` sha `2f176076…`；`stock_12117_vmlinux.elf`（19,019,574 B，vmlinux-to-elf 1.4.0 恢复 37,679 symbols，base `0xffffff8008080000`，kallsyms_names 偏移 `0xa5c700`）；Pi `/home/pi/qin-re/stock_12117_vmlinux.nm` 37,678 行；原始 dis 在 `qin2pro-local/work/e010_cmp/`（6 个 .dis）。
- 边界：仅自选三区间静态指令比较 + 默认表 rodata 相等；未运行、未启动、未刷写；12117/251 其余区域未逐一比对（2933 个 4K 页不同）。

## 4h. E-012（2026-12-19，P3 候选 boot 镜像静态封装；仅静态，未刷写/未重启）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `scripts/pack_bootimg_qin_full.py`（E-012 时版本） | 5,591 | `39db39ecc55dcbbf9cef2aa12d009dc8a902b5e6741520bb7fa870554930b7dc` | 保留模板 ramdisk/recovery_dtbo，仅替换 kernel、重算 boot v1 偏移并去除嵌入 vbmeta/AVB footer；E-015 更新版（重算 header id）6,386 B sha `fd8465c9…` 见 §4k |
| `research/NOTES-012.md` | 6,935 | `66595cf4886f7db0360672105f2ab8688e388e24db115d037714e1b0d05c5dc3` | E-012 实验记录（PASS 仅静态封装；启动 NOT_RUN） |
| `handoff/P3-REQUEST.md` | 5,390 | `5a4c40a9088b15f5e0bfd9ddbf6d2cc2f890db04d0f1c372c49463733698e0da` | P3 授权请求与恢复链确认（E-012/E-015 版；未授权前不写/不重启） |
| `e012_device_boot_readonly.txt` | 1,871 | `fab99237…` | 设备 boot 只读拉取、旧备份损坏、header/footer/vbmeta 观测 |
| `e012_boot_candidate_pack.txt` | 923 | `cc5129c9…` | 打包脚本输出 |
| `e012_boot_candidate_inspect.txt` | 1,110 | `f52411ca…` | bootimg_inspect 解析 |
| `e012_hashes.txt` | 577 | `d0ac4765…` | 相关镜像哈希清单 |

- 设备当前 boot 备份（不入公库）：`C:/Users/drq-b/dsh/qin2pro-local/device-backup/boot-current-readonly.img` 36,700,160 B sha256 `e0a0a46cca7b5aab38b065f78e408ff9fd52cc643e49b2a3ff908e7dc7ee284a`（Pi `/home/pi/spd-tools/qin2pro/device-backup/` 同备份）；旧 `boot-active.img`/`boot-trim.img` 损坏弃用（C-013/C-048）。
- E-012 候选（私有，不入公库）：`qin2pro-local/E-012/boot/boot-qin2pro-e012-e010kernel-unsigned.img` 36,700,160 B sha256 `109eb4b1a476ac53430189279e7a488b88ec3685531d74e630342936edc51c00`；kernel=E-010 Image `a9e0c502…`；ramdisk sha `05a40aad…` 与 recovery_dtbo sha `67523e7b…` 保持；无 AVB footer/vbmeta。
- 边界：仅静态封装；未刷写、未重启、未启动；恢复链与用户授权未确认（`handoff/P3-REQUEST.md`）。

## 4i. E-013（2026-12-19，补丁 LF 化、clean baseline 重放与确定性构建；仅构建/静态）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-013.md` | 11,594 | `cab959f4703965f6006a0a528e84c371ea5c0a94bd19950c31dabad8042e3c9b` | E-013 实验记录（clean replay PASS；同 O 路径逐字节复现；跨 O 仅 20 B build-id 差异；runtime NOT_TESTED） |
| `.gitattributes` | 376 | `af9adc024a157d5c7d23328e10ffe776b825895ae5ff27f7c003a4d8a8f3a5bf` | 行尾保护：`kernel/patches/*.patch -text`，scripts 与 device/dts 设 `eol=lf` |
| `kernel/patches/0003-e010-aw87339-receiver-and-board-hook.patch` | 57,878 | `94c7e13761a374291ac50dd78352b17ab7230afab7d64f3f9dbbcba9b486ccdc` | LF-only 2,111 行；clean baseline 0001→0002→0003 全部干净应用（E-013） |
| `logs/E-013/SHA256SUMS` | — | 见该文件 | logs/E-013/ 27 文件清单（跨 O 构建/同路径构建日志/配置/哈希/符号） |

- 证据文本（`research/evidence/2026-12-19/`）：
| 文件 | 内容 | 大小 (B) | SHA-256 |
|---|---|---:|---|
| `e013_patch_series_clean_apply.txt` | 0001/0002/0003 LF 归档哈希、clean worktree 三步应用、T3=T2、旧 0003 历史说明 | 2,233 | `89ab8c7b40bac4f43eac88647829af8228f0946ea376630796f1b0c69e1ba644` |
| `e013_cross_dir_diff.txt` | 跨 O 目录 build-id、cmp 20 B 与分节 sha 对比 | 2,917 | `340c92b20ff380d15dadfb342eb14afc642f4ada878ecfbb18a5ef48be770315` |
| `e013_same_path_repro.txt` | 同 O 路径两轮全哈希一致 + 文件名误报说明 | 2,020 | `fd0574e97664a45d97df8dbbfad8ca4aa5b84edc14a603ae607f7b03ec8936f9` |
| `e013_build_summary.txt` | 跨 O 与同路径构建摘要、配置/符号/模块/产物哈希 | 4,426 | `7b9ac6740d6825f9a8420c89a222af14a0d80e7b05e12ff102d64fe137496aad` |

- 构建环境：VM los-b1 project qin2pro，GCC 4.9.x 20150123 prerelease，ARCH=arm64，LOCALVERSION=，固定 `KBUILD_BUILD_TIMESTAMP=2026-12-19 00:00:00 UTC`/`USER=builder`/`HOST=qin2pro-build`/`VERSION=1`，`gzip -n -9`；clean worktree `/home/drq-b/projects/qin2pro/clean-e013`；输出 `/home/drq-b/projects/qin2pro/out/e013-clean-1`、`e013-clean-2`、`e013-same`；E-013 产物在 `/home/drq-b/projects/qin2pro/out/E-013`、`E-013-same`（不入公库；小文件归档 `qin2pro-local/work/e013-small.tgz`、`qin2pro-local/E-013/`）。
- 关键结果：跨 O build1/build2 均 RC=0、0 warning/0 error；Image 17,304,800 B build1 sha `630de16e…` / build2 `dbe206d6…`（仅 20 B GNU build-id 不同）；同 O 路径两轮逐字节一致：Image 17,304,800 B sha `d32d0096707fe97f7740c87c4081b04fcb5b0997175b8ea9fd487f14bfd86036`、Image.gz 6,998,086 B `e189e293…`、vmlinux `5c22b4d6…`、两模块 `cc432312…`/`37af2fcb…`；resolved config 3314 键/1194 enabled sha `2758461ee250ad975e7adee847f8981fe2b7488dbd221e61fe01e415c9de8d5e`，与 E-010 完全一致。
- 边界：仅构建/静态/符号；未加载模块、未启动、未运行、未测试音频/触摸/休眠；跨 O 路径逐字节一致性未通过（仅 build-id 20 B），具体路径输入未完全隔离；固定 O 路径规则下可逐字节复现。

## 4j. E-014（2026-12-19，跨 O 目录 build-id 单变量实验；仅构建/静态）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-014.md` | 6,957 | `34529bbfc09a5d1ea04b8d86cb09beabdcdf61550b72852aff456db65634bff6` | E-014 实验记录（仅 LDFLAGS_BUILD_ID=；跨 O Image/Image.gz 逐字节一致；runtime NOT_TESTED） |
| `logs/E-014/SHA256SUMS` | 654 | `d63d3eca6a3044f79948cc8bab9310754df7653f932470f2330e0bcb23087c1b` | logs/E-014/ 8 文件清单（wrapper/detail/inspect-sanitized/脚本/README） |
| `research/evidence/2026-12-19/e014_build_summary.txt` | 2,922 | `591962ba5851b7affb90ee9bcbc641e21c2889dcaeb6437586c9a8d5bb07b602` | 两 O 目录环境/命令/退出码/产物哈希/配置一致 |
| `research/evidence/2026-12-19/e014_detailed_compare.txt` | 3,027 | `0a41fa15dbc9c1d30b00ec81e8771968cbb8ad8651216145736c8f83f604c439` | 分节哈希、路径计数、cmp 字节、strip-debug 对比 |
| `research/evidence/2026-12-19/e014_image_note_region.txt` | 1,735 | `14e8550ee27a8bb96c89dab255d971fe0c0a3c8b085651ddf08bda439288d16c` | readelf Build ID=0、Image offset 12810880 起 64 B 全 0 探测 |

- 构建环境：VM los-b1，project qin2pro，源 `clean-e013`，两个全新 O 目录 `out/e014-bid-1`、`out/e014-bid-2`；GCC 4.9.x 20150123 prerelease；固定 KBUILD_BUILD_TIMESTAMP/USER/HOST/VERSION、LOCALVERSION=、gzip -n -9；仅额外传 `LDFLAGS_BUILD_ID=`。
- 关键结果：两目录 defconfig/olddefconfig/build/gzip RC=0、WARN=0/ERROR=0；Image 17,304,800 B sha `46e4ddbde788b086481ffcc698b6acf3b74f8422a1364cd6d702ce7622982920` 与 Image.gz 6,998,063 B sha `4dd463a0c53fdc029997da179b5d16c8bbb53f51563931d48009919552d36b54` 逐字节一致；vmlinux/模块跨 O 仅调试 O 路径差异，strip-debug 后一致；JSON/日志摘要见 `logs/E-014/`。
- 私有产物：`qin2pro-local/E-014/`（wrapper.log/detail.log 等）；VM `/home/drq-b/projects/qin2pro/out/E-014/`、`out/e014-bid-1/2`（不入公库）。边界：未运行/未启动/未加载模块；`detail.log` 的 `.notes` 行不可引用（见 NOTES-014）。

## 4k. E-015（2026-12-19，boot v1 header id 按 AOSP mkbootimg 公式重算；仅静态封装，未刷写/未重启）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-015.md` | 6,786 | `ad128302020a90e24cc23f223f5f56d269c00a2f142dc7128636f22432542317` | E-015 实验记录（公式核验 PASS 静态；bootloader 接受 UNKNOWN） |
| `scripts/pack_bootimg_qin_full.py` | 6,386 | `fd8465c97be04c95da534e6d1387fd3ed4d9a9fc766f3724e183c2ff1c85f531` | E-015 更新：新增 boot_id_v1 并按 AOSP 公式重写 header id offset 576 |
| `scripts/bootimg_id_check.py` | 1,898 | `8cd6cbd708ca0d19401ae5e0105d49683cb2be090220e3d148050e48d39c9405` | 独立验证 stored vs calculated boot v1 header id（mismatch 退出 1） |
| `logs/E-015/SHA256SUMS` | 572 | `028221b4e8833c50aee018f23a95604153bb11f613a55ba2c65b8af6e92b1737` | logs/E-015/ 7 文件清单（pack/inspect/cmp/id-check/repro/README） |
| `research/evidence/2026-12-19/e015_boot_id_check.txt` | 2,580 | `b387d956f7e124751b0c848c08c4a54f209180b17f5168b541d7f2a497d3281d` | 四参考镜像 match、E-012 mismatch、E-015 match 的完整输出 |
| `research/evidence/2026-12-19/e015_pack.txt` | 2,156 | `fa5d03347a27174da6e0be9f7851e4a2de22826e29d6e25b7d19bc9358f05f95` | 打包输出（模板/新 header id、偏移、preserved、header diff） |
| `research/evidence/2026-12-19/e015_inspect.txt` | 1,368 | `4129347d0dda3f28c5185c2411316237dd2b99deb1de00eb76bc4056401d62bc` | bootimg_inspect 解析 |
| `research/evidence/2026-12-19/e015_cmp_e012_e015.txt` | 908 | `065777f1e4b033c7e18cc09575838eeef166b63ec6e8c051c2c74999f88e135c` | E-012 vs E-015 cmp：仅 1-based 577..596（20 B）不同 |

- E-015 候选（私有，不入公库）：`C:/Users/drq-b/dsh/qin2pro-local/E-015/boot/boot-qin2pro-e015-e010kernel-unsigned.img` 36,700,160 B sha256 `6946c6ef1d80f814d95971fa5ccf8d8af46fe98096a4c6c6210218f12b1b857a`；模板 `boot-current-readonly.img` sha `e0a0a46c…`；kernel E-010 Image 17,304,800 B sha `a9e0c502…`；ramdisk sha `05a40aad…`、recovery_dtbo sha `67523e7b…` 保持；header id stored=calculated `641aa9fbe1ff76e9d64dff9516ad59b44bf32068000000000000000000000000`；header 相对模板 diff [8,9,576..595,1637]；无 AVB footer/AVB0；同输入重封 sha 一致（logs/E-015/pack-repro.txt）。
- 边界：仅静态封装/公式核验；未刷写、未重启、未启动；E-012（sha `109eb4b1…`）为前身，唯一差异为 header id 重算；bootloader 接受性 UNKNOWN；恢复链与用户授权未确认（`handoff/P3-REQUEST.md`）。
## 4l. E-016（2026-12-19，设备 built-in 符号覆盖与 FTS/AW87339/SPIDEV 缺口；仅离线静态）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-016.md` | 11,092 | `bd858529c920877652554ed9357c9afed941ab1ac24911767496c6ea898659e0` | E-016 实验记录（符号 oracle、缺 220/多 3,056、FTS 不一致、AW 回调删除、SPIDEV 矛盾；runtime NOT_TESTED） |
| `scripts/symbol_coverage.py` | 7,925 | `6f5d38cd95e6b0f11826b47a09ad6b4b15ece3b58d9b5d548092155c1a2c7427` | 解析设备 kallsyms/候选 nm/stock nm 的确定性符号覆盖报告脚本 |
| `research/evidence/2026-12-19/e016_symbol_coverage.txt` | 12,819 | `696e2513523e8fe6c01affdee106150cafc1020699c9b5c13d4ff61b9a5dabec` | 411 行完整输出（统计、220 缺失明细/分组、clone 映射、FTS/AW/SPIDEV 明细） |

- 输入：设备 kallsyms `C:/Users/drq-b/dsh/qin2pro-local/logs/device/kallsyms`（1,906,498 B，sha `e5a5bd998a954c5364d76348422ad1ddf8c779c41ed7a8589b10e38f37ad77a7`）；候选 E-010 `C:/Users/drq-b/dsh/qin2pro-local/E-010/E-010/vmlinux.nm`（4,051,766 B，sha `8524c8e7277efa5f81b194f1ebab5eb0f6af01b62ca0b58c9d4a65dc00cf0d60`）；stock 12117 `C:/Users/drq-b/dsh/qin2pro-local/work/e010_cmp/stock_12117_vmlinux.nm`（1,486,094 B，sha `468eec660518a4925be2f99380ea66cf556d925d50241b87d077ecc621d608f2`）。
- 关键结果：设备 all text unique 39,131（built-in 36,869，module 2,262）；stock 12117 36,869，==设备 built-in（双向差集 0）；候选 39,705，缺 220（clone 20 + base-absent 200：FTS 26/MIR3DA 56/STK 65/SPIDEV 12/IR 9/F2FS 6/NSA 4/HEADSET 4/I2C 4/AW87339 3/VMA 2/未分类 9）/多 3,056。
- 边界：仅文本符号名集合与源码行号，不含地址/大小/调用图/数据；未构建、未运行、未刷写/重启；分组启发式，不是功能或运行时结论。

## 4m. E-017（2026-12-19，AW87339 四阶段固件回调链恢复；仅构建/静态，未运行/未刷写）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-017.md` | 10,125 | `b3fd831656cade0ee1daf7fd478639efcda4d8b3078e0b3d18f9d8f4ce145662` | E-017 实验记录（clean replay + GCC 4.9 构建 PASS；8 回调/4 固件名；未复刻差异；runtime NOT_TESTED） |
| `kernel/patches/0004-aw87339-restore-chained-firmware-loading.patch` | 10,683 | `e0a5a3ec9b7d791d71449859a5a587bf3bbb08e79d02e4b337d9774c92aadcd9` | LF-only 补丁（338 行）；恢复 main+receiver kspk→drcv→abrcv→rcvspk 固件回调链 |
| `research/evidence/2026-12-19/e017_build_summary.txt` | 2,912 | `0a3103756f525ccdbfae6f834fa42abd7ce6dbf17a1d82b0857817f34dcdfcfc` | 构建环境/补丁/命令/退出码/产物哈希/8 符号/4 固件名/边界 |
| `research/evidence/2026-12-19/e017_stock_callback_notes.txt` | 3,112 | `70b8552c83fb7fc426696d1e535a297fab3dd12762e7a3b51212ee0e67cf11b6` | stock 12117 main/receiver 回调反汇编静态笔记与未复刻差异 |
| `logs/E-017/SHA256SUMS` | 1,319 | `9d0b64e499232806d224a08203258c1e1f034fb024d20c0aa4b489f76776ea48` | logs/E-017/ 16 文件（15 构建证据 + README）清单；本地 `sha256sum -c` 16/16 OK |

- 构建输入/环境：`clean-e017` 工作树（Hadenix `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`）+ `0001→0002→0003→0004` 全部 APPLIED；`clean-e017` 与 `out/e017-clean` 在 VM los-b1 `/home/drq-b/projects/qin2pro/`；`BUILD_RC=0`、`WARNINGS=0`、`ERRORS=0`；resolved config 109,130 B sha `2758461ee250ad975e7adee847f8981fe2b7488dbd221e61fe01e415c9de8d5e` 与 E-013 相同（`config-vs-e013.diff` 0 B）。
- 产物（大文件不入公库；VM `/home/drq-b/projects/qin2pro/out/E-017/` 保留）：Image 17,304,800 B sha `a0310ac0b680c3837c71b59f836645fa56bfc256aacae4aee0e5adbc141aab9f`；Image.gz 6,999,620 B sha `d228186140e20fc136d66e6635a68197f407b211d57aaa57d58b7df216cc63b4`；vmlinux 191,822,080 B sha `d416ab8bc1c78bca309ecbeabaafba7e5d27e5030b140d0dc64ac064afd59d13`；leds-sprd-bltc-rgb.ko sha `26bf7fe5cc39a62a6446c18a58eb2863d4884089c26a0b8a31d2bb87aeb78661`；sprd_vibrator.ko sha `baca6d7e1fcbacfd0994518b63682c4a109ae257be2738eb5af1f08301e0884a`；vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。
- 符号/边界：vmlinux 含 main+receiver 共 8 个 `aw87339_{kspk,drcv,abrcv,rcvspk}_cfg_loaded` 与 4 个 `aw87339_*.bin` 固件名；仅构建/静态/符号；未加载模块、未运行、未启动、未刷写/重启/未重封 P3 boot（当前候选仍是 E-015/E-010）；stock 额外全局 BSS 写（`0xffffff80091c39f0`=1）候选未复刻、rcvspk NULL 日志近似等局限见 NOTES-017/e017_stock_callback_notes.txt。本地证据归档 `qin2pro-local/work/e017-evidence.tgz` sha `1390b5c28e814b3cb3a280ed6e80f263d2cb63ae70f155dbf367ef6c797a044a`；试下载大 Image 超时、未保存本地 Image。


## 4n. E-018（2026-12-20，sign.pem 密钥归属与 dis_avb 工具链静态盘点；仅离线只读）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-018.md` | 6,804 | `ecb0ad6a3b62cdfb5490b5d92da834c81f17b5238a532da99ea97bdee772126b` | E-018 实验记录（H-029 FAIL；sign.pem = AOSP testkey_rsa4096；recovery-only 签名阻塞；dis_avb 工具链只读盘点；未写设备/未重启） |
| `research/evidence/2026-12-20/e018_key_disavb_inventory.txt` | 5,762 | `1b6de4599733ce423429efc309d5a1e5fe0ec741360d997ebdb3bc8e2d12b276` | 密钥 AVB 哈希、chain 公钥列表、AOSP testkey 比对、dis_avb 源码/产物/未刷入状态 |
| `research/evidence/2026-12-20/SHA256SUMS` | 195 | `63f69f3d2a63131a0fe3150259567df75ca22d3af118d48578317b6cc4ed5a8e` | 新目录清单（e018_key_disavb_inventory.txt + e018_vbmeta_signature_verify.txt）；已校验 |
- 私有材料（不入公库）：`C:/Users/drq-b/dsh/qin2pro-local/keys/sign.pem`（与 AOSP testkey 相同，sha `6a224754…`；不打印、不提交）、`qin2pro-local/work/avb_testkeys/testkey_rsa4096.pem`（下载件）、`qin2pro-local/work/vbmeta-pull.img`（active vbmeta 只读副本，sha `2c4b4561…`）。
- Pi 上 dis_avb 源码 `/home/pi/spd-tools/spreadtrum_flash-main/{spd_dump.c,common.c}`、工具 `/usr/local/bin/spd_dump`（ELF aarch64，134,008 B，BuildID `430d3392…`）、未刷入产物 `avb-active-test/{tos-noavb,tos-noavb-bsp-bypassed}` 与 `offline-test/{tos-noavb,tos-noavb-bsp-bypassed}`；均未验证、未刷入。
- 边界：仅静态计算/只读源码，未运行 dis_avb、未写 recovery/boot/vbmeta/trustos、未重启/进 fastboot；用户 m04627 仅授权写 recovery 做内核调试，明确不得使用无签名版本（除非经 dis_avb 处理）。

## 4o. E-019（2026-12-20，TWRP 设备树重建与 ConfigFS USB 静态候选；仅静态）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-019.md` | 12,811 | `8dce2d072395074d631cea9df0d991f55be8dbaae956f756741d2b2916cfe4a1` | E-019 实验记录（来源、USB 根因、候选、边界） |
| `device/twrp/Qin/qin2pro/recovery/root/init.recovery.usb.rc` | 2,275 | `4b0391ba0c794d6544c36852520402895f8ae23970c849ca37d47192676639f1` | 新 ConfigFS ADB init（46 行，g1/ffs.adb，ffs.ready 后绑定 UDC） |
| `device/twrp/README.md` | 2,585 | `0e7fe3e36787639508dee79dce32c1fbd77b2bdc9a6bc47174dd1a63512b542d` | overlay 来源/组装方式/USB 修复/边界 |
| `scripts/pack_bootimg_qin_full.py` | 6,902 | `6fbd4b267adbcfd4f9712f37c17ba126b542176aa6126a2dc9299568ee936526` | 新增 `--ramdisk` 支持（E-019） |
| `research/evidence/2026-12-20/e019_usb_root_cause.txt` | 3,962 | `bcfecb9f5c2e6366cc8983d56de9222b0ce402e05e716b4d29f5deb6627357db` | legacy init / ConfigFS-only kernel / UDC 根因静态证据 |
| `research/evidence/2026-12-20/e019_twrp_device_tree_sources.txt` | 3,871 | `16cd63c300259f5bdc8345768b7c16dba976c38ca6c85e95d25f18290d27380c` | 公开设备树来源/二进制哈希/fstab 匹配证据 |
| `research/evidence/2026-12-20/e019_candidate_build.txt` | 4,169 | `7fefafc6a8019fe526839b09aef3c3e578efc800b5ea077e85fe508fa9af2370` | 候选封装/解包静态证据 |
| `research/evidence/2026-12-20/SHA256SUMS` | 476 | `ba25df5862bf8dfbfcf2eec096109920c58eb6b45457eb64bc6f0944cd49829d` | E-018/E-019 证据清单（5 项；`sha256sum -c` 通过） |
| `logs/E-019/SHA256SUMS` | 659 | `fe97462dac21b3304e819fc5884ec22781bec424e833c41342f1639801d70cea` | logs/E-019/ 8 文件清单；`sha256sum -c` 通过 |

- 私有候选（不入公库）：`C:/Users/drq-b/dsh/qin2pro-local/E-019/recovery/recovery-qin2pro-e019-twrpconfigfs-unsigned.img`，41,943,040 B sha256 `dd55fa68632ec2914327a6a2612b9ef0c1d1fbb09c9ab6aecbd10516e76bbb09`；模板为当前 TWRP recovery（sha `44d3c87c…`），kernel `d33c86fa…`/dtbo `67523e7b…` 保留，ramdisk gzip 13,908,212 B；Pi `/home/pi/qin_twrp_e019/` 同名副本。
- 边界：候选 unsigned、无 AVB footer；静态解包 INIT_MATCH/PROP_MATCH；未刷写/未重启/未采 TWRP 运行时日志；设备 2026-12-19 18:57 UTC 经 Pi 不在线。

## 4p. E-020（2026-12-20，Pi 4 VL805 xHCI 崩溃与 USB 过流诊断；仅重启 Pi）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-020.md` | 13,449 | `2a037b99591dca93fd5a33c32ce8fe0f58abee9de42674f136f1990d83921b2f` | E-020 实验记录（HSE 时序、重启恢复、over-current、11:50 UTC 复查、单 Redmi 复查/长时复查、单 Qin 同口同线对照、换线复查） |
| `research/evidence/2026-12-20/e020_pi_vl805_crash.txt` | 6,494 | `39e67a7a694cae9c2c3a2265f3a6785cb3963809ffec1792e4f4653540d9f48c` | 脱敏 dmesg 证据（重启前后关键行、265 行 over-current、Qin/Redmi 枚举） |
| `research/evidence/2026-12-20/e020_usb_hub_status_1150utc.txt` | 2,414 | `056f66393b812007a0737f8d10ad889bccbaf5896a694e267183a84eb8103337` | 11:50 UTC 只读复查：VIA hub 枚举但无下游设备、over-current 计数 1215、port2 反复无法枚举 |
| `research/evidence/2026-12-20/e020_single_redmi_status_1215utc.txt` | 3,084 | `9bccf727706f81cbe12d3a9cbb302c49f18e941028b0cec266431ae2da31a531` | 单 Redmi 复查：插入初期多次 Cannot enable，43644 s 枚举 Dev068；约 79 s 后仍为同一设备，无新过流 |
| `research/evidence/2026-12-20/e020_single_redmi_soak_1331utc.txt` | 2,038 | `d36614e98f8b1500bd3642039ed857cfbb9b5a70bd490a5076a48e354c3ef184` | 单 Redmi 长时复查：同一 Dev068 稳定约 77.6 分钟，无新过流/HSE |
| `research/evidence/2026-12-20/e020_single_qin_status_1404utc.txt` | 2,137 | `f9465f12c9821aa35b21f00ff19b308debd0f092001d6f4f1a55af784e50c39c` | 单 Qin 同口同线对照：hub 下无设备，port2 持续 Cannot enable，无新过流/HSE |
| `research/evidence/2026-12-20/e020_qin_new_cable_status_1413utc.txt` | 1,952 | `2a44a0cdaa95fedd51814f53bfc94f78b0b3e6fa236bc7c11280db6ef3b28bad` | Qin 换线后：枚举 Dev004（Spreadtrum Phone），adb USB online，约 126 s 稳定，无新过流/HSE |
| `research/evidence/2026-12-20/SHA256SUMS` | 1,073 | `0d954b065b71dc8b63e788d4715faf3d73b603e636607696da0a597829fd443e` | 该目录 11 项证据清单；`sha256sum -c` 通过 |

- 私有日志（不入库）：`C:/Users/drq-b/dsh/qin2pro-local/work/pi-xhci-2026-12-20/preboot-full.txt`（重启前完整 dmesg，2012 行，含其他设备序列号/网络标识，禁止提交）、`preboot.txt`。无镜像产物、无构建。
- 边界：仅按用户 m05323 重启 Pi 一次，未改 `/boot/firmware/config.txt`、未改线缆/拓扑、未写/刷写/重启 Qin；Qin 在重启后仅早期短暂枚举，随后 USB 反复断开重枚举，最终无线 ADB 恢复。

## 4q. E-021（2026-12-20，Windows ADB 空序列号根因与 scheme B 签名 recovery+vbmeta 静态候选；未写设备）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-021.md` | 10,551 | `314bcbc55cc14c99793e22ba201b12bbff85e72b3b0ce55ce0089c376a234196` | E-021 实验记录（H-032/H-033；Windows adb 空 serial 根因；scheme B 签名/验证；DHTB trailer；边界） |
| `research/evidence/2026-12-20/e021_windows_adb_serial_rootcause.txt` | 2,513 | `7a313210d9c0a3aa7a3dbfc5efd249f099e10ae1a48122623c92cd1b433eeb71` | Windows adb trace、PnP 状态、设备 serialnumber 长度、运行时修复前后观察（无真实序列号） |
| `research/evidence/2026-12-20/e021_scheme_b_signing.txt` | 5,124 | `f9e89eca139d45f67cd4d79df76d64dfae4fecf8ec804539e26fe26635b4246c` | scheme B 签名输入/命令/产物哈希、11 chain 公钥、结构差分、DHTB 公式、verify 输出、边界 |
| `research/evidence/2026-12-20/SHA256SUMS` | 1,269 | `86a4242c255f765ff1827ec832ad87f185f2e895f15d9f0edfb1ae71407d0f42` | 该目录 13 项证据清单（含 e021_*）；`sha256sum -c` 通过 |
| `logs/E-021/SHA256SUMS` | 529 | `43f4abb47dd75820fe915aa9ea925ff5f8b53443b8871d3977c3f60befa41b96` | logs/E-021/ 6 文件清单（5 工具输出 + README）；`sha256sum -c` 通过 |

- 私有产物（不入公库）：signed recovery `C:/Users/drq-b/dsh/qin2pro-local/E-021/recovery/recovery-qin2pro-e021-signed.img`（41,943,040 B，sha256 `80a1367160ca92aa7530d756d1e886d7e5d340f51003aa3ada6fd9a98ab484f9`）；vbmeta `C:/Users/drq-b/dsh/qin2pro-local/E-021/vbmeta/vbmeta-qin2pro-e021.img`（1,048,576 B，sha256 `b8e0bf43a1dc5f10947d152088cd98b6c84e2427442c4256abb826d4d1e429a2`）；Pi 工作目录 `/home/pi/qin2pro-e021/`（含 `sign.pem`、`chainkeys/`、`verify/` 等，不打印/不提交私钥）。
- 边界：Windows ADB 根因已运行时验证（修复为运行时 configfs 写 serialnumber，重启后持久性未验证）；scheme B 仅静态签名/结构/自洽 `verify_image` 通过（vbmeta + 11 descriptors + signed recovery）；展讯 bootloader 接受性、DHTB 强制校验、flags=2 行为、实机写入恢复链、TWRP ConfigFS USB 运行时均 NOT_TESTED；未写/刷写/重启/进 fastboot。

## 4r. E-022（2026-12-21，FTS V2_2 血统判定与构建；仅云端构建/本地静态反汇编）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-022.md` | 9,155 | `0ad2d30c33db964a8f46ea0ab2db40e6d2ceec97c165b2d3a4c800ffd78c40f4` | E-022 实验记录（V2_2 血统判定、149 符号缺 8、反汇编对比、config 矛盾、边界） |
| `kernel/configs/qin2pro_fts_v22_defconfig` | 108,712 | `8bd9d5cfb5df1baa77a62790114ae71881f2a2ac97a3f259c799597b408ca951` | clean baseline+0001..0004 的 FTS V2_2 defconfig（相对 `qin2pro_aw87339_defconfig` 仅改 `TOUCHSCREEN_FTS_V2_2=y`/`TOUCHSCREEN_FTS_V3=n`） |
| `scripts/fts_symbol_diff.py` | 1,662 | `c70f6b37736a60ee849e7377a7c3e4af52aed0b6f76618e6b5c393da2eb64d44` | FTS `fts_*` 符号集合差脚本（device kallsyms / candidate nm / stock nm） |
| `research/evidence/2026-12-21/e022_symbol_diff.txt` | 2,673 | `1b3d861ba3fecc15c6e31932462124d79f6efeaec88070a4b0d65cc319846e4c` | 设备 82 vs V2_2 149：缺 8（crc16/ft8006p×5/lic/resume）、多 75；stock 82 与设备双向差集 0 |
| `research/evidence/2026-12-21/e022_disasm_cmp_v22.txt` | 1,026 | `68f1db0deb2e2de25a3d79fbf53336f279f921ca593e8c2304f99f4ec74a1f50` | stock vs V2_2 五个函数指令计数/助记符对比（fts_i2c_read_reg 54/54 相同；其余差异大） |
| `research/evidence/2026-12-21/e022_disasm_cmp_v3_ft8006p.txt` | 1,064 | `072de303bb1896cf40c4c0887c3c72876adfce88bf502e5417b09d54ce22f032` | stock vs V3 E-010 的 5 个 ft8006p 函数对比；第二列标签 v22_range 为脚本残留，实际是 V3 |
| `research/evidence/2026-12-21/e022_build_summary.txt` | 2,347 | `357b757853108f5164ab30977d65d326430e0781befcb549e0791dc95af5c016` | E-022 构建/配置/产物哈希摘要 |
| `research/evidence/2026-12-21/SHA256SUMS` | 717 | `347e117f3b93e196b209e667fd4893ba01bbaa95ad1de7709ec33e443c354e47` | 本目录 8 个证据文件清单（E-022 4 项 + E-023 1 项 + E-024 3 项）；`sha256sum -c` 8/8 通过 |
| `logs/E-022/SHA256SUMS` | 1,550 | `3a86433942bfe6b27604d1f8e1cb3a56890204f62f3456256d7752c6264d249e` | `logs/E-022/` 17 文件清单（build.log 119,714 B/3,002 行、resolved.config、fts-symbols、vmlinux.nm 4,048,846 B、反汇编摘录、README 等）；`sha256sum -c` 17/17 OK |

- 构建环境：VM los-b1 `/home/drq-b/projects/qin2pro/{clean-e022,out/e022-v22,out/E-022}`，clean baseline Hadenix `02656cbf2b9dfde4bbfc8fe584a02e25943d2144` + patches 0001/0002/0003/0004；GCC 4.9.x 20150123 prerelease；`KBUILD_BUILD_TIMESTAMP='2026-12-20 00:00:00 UTC' USER=builder HOST=qin2pro-build VERSION=1`、`ARCH=arm64 LOCALVERSION=`、`gzip -n -9`。
- 产物哈希：resolved.config 109,171 B sha `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e`（与 E-017 仅 3 行差异）；Image 17,298,272 B sha `ce2765919eeecbf25d25ce7107f9bd434764834a042da55b8a47f3b57514a91a`；Image.gz 6,996,444 B sha `59db833fb40bd48356ebcb9262e175c40383d8f1bdcbabd474303fc8631d6c4f`；vmlinux sha `6bf552db56a51b996bca792802be076f5dcafee3a748341d30dc22050d2270f5`；模块 leds `f65339fa9eefae770ce139ea849d34ddf321781b86a873941ce0035821936dbc`、vibrator `cc713f4d978228cd51c08c05a87d8cc99fbb3baaec8ad49de7bbb8407e0ee066`。
- 本机私有归档：`qin2pro-local/E-022/E-022.tgz`（14,938,276 B）及解包目录 `qin2pro-local/E-022/E-022/`；大二进制不入公库。
- 边界：仅构建/静态/反汇编；未加载模块、未启动、未测触摸 probe/IRQ/坐标/升级，未连接/读写/重启/刷写设备（C-069/C-070/C-071，H-034/H-010/H-018）。

## 4s. E-023（2026-12-21，V2_2 缺失 8 个 FTS 符号的静态来源定位；仅离线静态/只读）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `scripts/fts_gap_compare.py` | 5,798 | `440c92160443ee751c53154455a6ac608f94a219073cfb525cbab7384f5b3567` | 对照 stock ELF / E-022 V2_2 Image+nm 的函数大小、调用目标、归一化指令 diff；保留十进制偏移，仅屏蔽地址/符号 |
| `research/evidence/2026-12-21/e023_fts_gap_analysis.txt` | 6,188 | `b02acbcdad88d75134bc82babedc82d1b44a3d019cf5fbe4c7ca3022a93ba9da` | 100 行；stock 12 函数（含 4 个 FT8006 辅助）地址/大小/ins、V2_2 11 函数大小、get_hlic_ver 归一化 diff、调用图 |
| `research/NOTES-023.md` | 8,410 | `fb8187822c4e74af79970b94a2c0d9bf2b9ef7f88b526be058fab2b2960ca887` | E-023 实验记录（PASS 静态来源定位；8/8 分类；未构建/未运行） |
| `research/evidence/2026-12-21/SHA256SUMS` | 717 | `347e117f3b93e196b209e667fd4893ba01bbaa95ad1de7709ec33e443c354e47` | 本目录 8 个证据文件清单（含 e023/e024 行）；`sha256sum -c` 8/8 OK |

- 输入 SHA-256：stock ELF `C:/Users/drq-b/dsh/qin2pro-local/work/stock_12117_vmlinux.elf` = `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3`；E-022 vmlinux.nm = `1910733fb131daadc00f2442ae9ffd34158ea86403bc15a73c2f10513b9171d1`；E-022 Image `ce276591…`。
- 关键结论：`fts_ft8006p_get_hlic_ver` 与 V2_2 `fts_ft8006_get_hlic_ver` 44/44 ins、归一化 42 同（仅 `[2]/[3]` 交换）；stock `fts_ft8006p_upgrade_mode` 679 ins 带 client 参数，V3 无 client 751 ins；`fts_lic_upgrade` 受 `FTS_AUTO_LIC_UPGRADE_EN=0` 关闭；`fts_resume_work` 为 GPIO 复位实现；`fts_crc16_calc_host` 同族仅 INFERRED。
- 边界：仅静态/源码/反汇编对照；未改源码、未构建补齐版、未运行、未连接/写入/重启设备；公开检索未找到同源 ZTE V2_2 变体（GitHub code search；Sourcegraph 403），不代表不存在私有源（C-072/C-073/H-035）。

## 4t. E-024（2026-12-21，FTS V2_2 单变量开启 LIC 升级构建；仅云端构建/本地静态反汇编）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-024.md` | 7,366 | `264447307ef369ba6746e584bd5453d54fd63e59eb1463c3414a372d51413292` | E-024 实验记录（单变量 lic 开关、缺 8→7、反汇编非等价、边界与下一步） |
| `kernel/patches/0005-fts-v22-enable-auto-lic-upgrade.patch` | 712 | `fd9ae14435da2eca48a52208fbf6160a7423f264498c466c952c620ccc0db4bb` | LF-only；仅将 `focaltech_touch_V2_2/.../focaltech_config.h` 的 `FTS_AUTO_LIC_UPGRADE_EN` 0→1 |
| `scripts/disasm_text_diff.py` | 2,151 | `c6deeb62ce1e57ad50bf62de22208087646956b7c0ee9332dd05b6e6c7175fd0` | 对比两份 objdump 文本指令：strict（保留偏移）/loose（屏蔽 0x 立即数）归一化与助记符相等计数 |
| `research/evidence/2026-12-21/e024_symbol_diff.txt` | 2,646 | `94dc6c6bf74951298c5defa04faddc8575a6f071c6ce198599166d574fcfe6d6` | device fts 82 / candidate 150：缺 7（crc16/ft8006p×5/resume）、多 75 |
| `research/evidence/2026-12-21/e024_disasm_cmp.txt` | 1,385 | `b564b358722246363c663ef439a93a72c59342397f0e602c906b97db5111de61` | stock vs E-024 `fts_lic_upgrade`：202/215 ins、归一化 58（loose 59）、助记符 68，首差清单 |
| `research/evidence/2026-12-21/e024_build_summary.txt` | 2,828 | `7b091559300fbe2d826b47d0e34efd4c869b467cd77d1d1d3bd9b03607e504e9` | E-024 基线/单变量/环境/命令/产物哈希/符号/反汇编摘要 |
| `research/evidence/2026-12-21/SHA256SUMS` | 717 | `347e117f3b93e196b209e667fd4893ba01bbaa95ad1de7709ec33e443c354e47` | 本目录 8 项证据清单；`sha256sum -c` 8/8 通过 |
| `logs/E-024/SHA256SUMS` | 1,584 | `41393ecaa8fb345b8069ee3b1e9a4f09d969ac8390673bcc06b79bd384dffcae` | `logs/E-024/` 19 文件清单（18 日志 + README）；`sha256sum -c` 19/19 OK |

- 构建环境：VM los-b1 `/home/drq-b/projects/qin2pro/{clean-e024,out/e024-lic,out/E-024}`，clean baseline Hadenix `02656cbf2b9dfde4bbfc8fe584a02e25943d2144` + patches 0001/0002/0003/0004/0005；`qin2pro_fts_v22_defconfig`（sha `8bd9d5cf…`）；GCC 4.9.x 20150123 prerelease；`KBUILD_BUILD_TIMESTAMP='2026-12-20 00:00:00 UTC' USER=builder HOST=qin2pro-build VERSION=1`、`ARCH=arm64 LOCALVERSION=`、`gzip -n -9`。
- 产物：resolved.config 109,171 B sha `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e`（与 E-022 逐字节相同）；Image 17,298,272 B sha `fd8a10901456f6f9efdcb41325c8ea9265cf19366a8e435d3614a2dfea0bc8ae`；Image.gz 6,997,238 B sha `a4da663406c91375499414507a9009e4caf7831b97d49cf434ffdc213190909b`；vmlinux 192,641,136 B sha `1b483f78d4f84989c9b9b5c679c6d9db21820bb3cbd8ebfaba4101e7c5a88fdf`；模块 leds `bc783d1c…`、vibrator `66d7d77d…`；vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`；build.log 3,002 行。
- 边界：仅构建/静态/反汇编；未加载模块、未启动、未测触摸 probe/IRQ/坐标/升级；未连接/写入/重启/刷写设备（C-074/H-036）。

## 4u. E-025（2026-12-21，FTS V2_2 FT8006P 支持与 `fts_crc16_calc_host` 导出；仅云端构建/本地静态反汇编）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-025.md` | 10,432 | `64d0949a40da0a8b327a7b1a3f3e48ef8c7842e48496daeeabef2f9bd7c83da0` | E-025 实验记录（0006 内容、构建/产物、符号 156/缺 1、反汇编非等价、pramboot 缺口、边界与下一步） |
| `kernel/patches/0006-fts-v22-add-ft8006p-support-and-export-crc16.patch` | 28,887 | `7b6da2100eeeea32560ac052bd4e5efd6fea2c6dd7269614076229e3c33c3ece` | LF-only；新增 V2_2 client 版 `focaltech_upgrade_ft8006p.c`（897 行）、注册 `upgrade_func_ft8006p`、导出 `fts_crc16_calc_host`、`FTS_CMD_APP_DATA_LEN_INCELL 0x7A`、flash Makefile 项 |
| `research/evidence/2026-12-21/e025_build_summary.txt` | 4,402 | `9a3a5e1a95e0263f1fd0eff198b7c64853e9679a593c988fdcbbb196cc9f95cf` | E-025 基线/补丁/环境/产物哈希/符号/反汇编摘要 |
| `research/evidence/2026-12-21/e025_symbol_diff.txt` | 2,440 | `08936151df2b8a507a3ca733365ad273cf456baf8d3d1f4e39ae8f8df1897850` | device 82 / candidate 156：缺 1（`fts_resume_work`）、多 75；device/stock 双向差集 0 |
| `research/evidence/2026-12-21/e025_disasm_cmp.txt` | 1,223 | `d4f680faedcd2dd683a34c046f90d18deaf6c64cbd65ab12bc4b4dc93e8c7fc5` | stock vs E-025 6 函数指令数/助记符/归一化对照：upgrade_mode 679/696（mnemonic 93/normalized 23）非等价 |
| `research/evidence/2026-12-21/SHA256SUMS` | 979 | `30652d44164d006da05a28928a28e9dcbe1bc1d0be382d12cc43808e24e4e019` | 本目录 11 项证据清单；`sha256sum -c` 11/11 通过 |
| `logs/E-025/SHA256SUMS` | 2,532 | `7ab2649daa34a663f348ac2fabe67c86e2b11cc8f368c94325f556dcc9249d05` | `logs/E-025/` 28 文件清单（27 日志/反汇编/脚本 + README）；`sha256sum -c` 28/28 OK |

- 构建环境：VM los-b1 `/home/drq-b/projects/qin2pro/{clean-e025,out/e025-ft8006p,out/E-025}`，clean baseline Hadenix `02656cbf2b9dfde4bbfc8fe584a02e25943d2144` + patches 0001..0006；`qin2pro_fts_v22_defconfig`（sha `8bd9d5cf…`）；GCC 4.9.x 20150123 prerelease；`KBUILD_BUILD_TIMESTAMP='2026-12-21 00:00:00 UTC' USER=builder HOST=qin2pro-build VERSION=1`、`ARCH=arm64 LOCALVERSION=`、`gzip -n -9`。
- 产物：resolved.config 109,171 B sha `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e`（与 E-024 逐字节相同）；Image 17,302,112 B sha `b9383078a61201e4030f8a2df2cd0a334d203f0a96c2c554971246da3bb74717`；Image.gz 6,999,210 B sha `5c6e8007aeb430dc2bd8a122a368f11dd6cfaf0287a45b0571b3cb7f8296a94b`；vmlinux 192,736,056 B sha `f6d9bf73f2c73831908f8d00bf7f0c56a3dcb5be925c8e324455b43fb839b66d`；模块 leds 266,352 B sha `8f127b04b52376ef75684bd4dd0ae6d450631f1ceb9a8f7075309c32ace8d81d`、vibrator 234,280 B sha `9fad15d920b68571565d6a01099e3fcd7d9a7792fe3bafd0d33957b95ab71279`；vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`；build.log 3,003 行。
- 边界：仅构建/静态/反汇编；5 函数同指令数/助记符不等于等价、`upgrade_mode` 696 vs 679 非等价，pramboot 3682 B vs stock 3576 B 未对齐；未加载模块、未启动、未测触摸 probe/IRQ/坐标/LIC 升级；未重封 boot、未连接/写入/重启/刷写设备（C-075/H-037）。

## 4v. E-026（2026-12-21，FTS V2_2 `fts_resume_work` 与 feature 开关对齐；仅云端构建/本地静态反汇编）
| 文件 | 大小 (B) | SHA-256 | 说明 |
|---|---:|---|---|
| `research/NOTES-026.md` | 10,286 | `79ede93da6cc7abb865c0514f843655a1efbac7c408be782784f89a1191ab78b` | E-026 实验记录（0007 内容、构建/产物、符号 missing 0、resume 反汇编差异、边界与下一步） |
| `kernel/patches/0007-fts-v22-align-stock-resume-work-and-features.patch` | 4,406 | `e8913a18c6a78390b62e54639fbcff07dfe303ace8f17eb937dafd1327140189` | LF-only；重写 `fts_resume_work` 并改绑两处 INIT_WORK、guard `fts_ts_resume`、关闭 DEBUG/PINCTRL/POWER_SOURCE_CUST 三项开关 |
| `research/evidence/2026-12-21/e026_build_summary.txt` | 4,205 | `5a7586c4b78e395c835bed617ecc2d9f05530a5289b3bc8c5f71f419fc5a82a1` | 基线/补丁/环境/产物哈希/符号/反汇编摘要 |
| `research/evidence/2026-12-21/e026_symbol_diff.txt` | 2,267 | `2b6ff43746ca3775a6e48b98c3b598e74dcb85a6182ea0cf61bda55f5aafe132` | device/stock/candidate FTS 符号：missing 0、candidate_only 71 |
| `research/evidence/2026-12-21/e026_disasm_cmp.txt` | 1,826 | `5265fcd284cc6ae8acc58ac2b7248ca361652dec21eb45d196c4f2dd83e76f06` | stock vs E-026 `fts_resume_work`：0x160/88 ins、归一化 0.8864、非等价 |
| `research/evidence/2026-12-21/e026_symbol_coverage.txt` | 10,623 | `6c3fc9b784aac84d75e0b080dd4905e96b0e36ad8dee8b59f1f650ee3e27d860` | 全量 built-in 符号覆盖：candidate text 39,752、missing 190（无 FTS 组） |
| `research/evidence/2026-12-21/SHA256SUMS` | 1,617 | `40d408487a6277b8f2d3146969e6b5fcde0518ca8b4f9ce284926dc5583b2db5` | 本目录 18 项证据清单（含 e027_*）；`sha256sum -c` 18/18 通过 |
| `logs/E-026/SHA256SUMS` | 1,753 | `fafb2022dbf92d0256c771eb1a14253f44655b7d1856c6055e15b6d24d359de9` | `logs/E-026/` 21 文件清单（20 日志/脚本 + README）；`sha256sum -c` 21/21 OK |

- 构建环境：VM los-b1 `/home/drq-b/projects/qin2pro/{clean-e026,out/e026-resume,out/E-026}`，clean baseline Hadenix `02656cbf2b9dfde4bbfc8fe584a02e25943d2144` + patches 0001..0007；`qin2pro_fts_v22_defconfig`（sha `8bd9d5cf…`）；GCC 4.9.x 20150123 prerelease + GNU objdump 2.27；`KBUILD_BUILD_TIMESTAMP='2026-12-21 00:00:00 UTC' USER=builder HOST=qin2pro-build VERSION=1`、`ARCH=arm64 LOCALVERSION=`。
- 产物：resolved.config 109,171 B sha `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e`（与 E-024/E-025 逐字节相同）；Image 17,302,112 B sha `e0a0bbbc31103e21ec802ef2caef61546b307f2a32b4ef92daedb6deb8d3c7ca`；Image.gz 6,997,888 B sha `f392b4f59ad32d22c97fe5251035ec4d8ebe8bcd4e45aba64925bad661fbefd0`；vmlinux 192,727,096 B sha `cd1118402c8b3c01baea7eaee08cb61fb47d161c6846655581a286a81cb6ee7d`；模块 leds 266,352 B sha `846f4c814e85de785cbfea9abac6ff484cae5f408b7ec34c5a7c0b24094f6e97`、vibrator 234,280 B sha `efdb300203da8e1c5c4f8234161063b35602b9ff63fc33f4954833c91f747dc5`；vermagic `4.4.147 SMP preempt mod_unload modversions aarch64`。
- 边界：仅构建/静态/反汇编；设备 `fts_*` 符号 missing 0 不等于触摸/resume 可用；`fts_resume_work` 归一化比 0.8864、多写 `fb_tpd_suspend_flag`、结构偏移不同，非指令等价；pramboot 3682 vs 3576 B 与 `upgrade_mode` 非等价缺口仍在；未加载模块、未启动、未测触摸 probe/IRQ/坐标/LIC 升级、未重封 boot、未连接/写入/重启/刷写设备（C-076/H-038）。

### 4w. E-027（2026-12-21）stock FT8006P 探针/pramboot 静态对照

| 文件/件 | 大小 | SHA-256 | 说明 |
|---|---|---|---|
| `research/NOTES-027.md` | 10,273 | `ec8cae45ef5dd7bb68fa9f076a82484c7f963c3d08cf167cfc97987c51e6d300` | E-027 实验记录（PASS 静态） |
| `scripts/stock_ft8006p_inspect.py` | 4,410 | `fe6b66c047333559536c1d8cfef81e8e116e2bf97b87feb59afe6122e2b90f1a` | 解析 stock ELF PT_LOAD，读 `upgrade_func_ft8006p`@`0xffffff80090a7850`，可选提取 pramboot 并与 V2_2/V3 `.i` 表比对 |
| `research/evidence/2026-12-21/e027_stock_ft8006p_struct.txt` | 1,959 | `288b9b5aa405477f16c9a61441819e535adff35f0d2a9d0a1a3ea6ed8480b952` | stock struct 字段、函数指针、`pb_length=3576`、pramboot sha/首尾、三表差异 |
| `research/evidence/2026-12-21/e027_stock_probe_chipid.txt` | 4,763 | `c226628ed5782421d1de69208b861167716f0077404fedaa67d42883cad90f9f` | stock `fts_ts_probe` 正常/ boot-id 检测路径 objdump（含 stock ELF sha） |
| `research/evidence/2026-12-21/e027_chip_mapping_source.txt` | 10,591 | `a6c345606199ba5a538b3c2e4aaf6e0201e9f4fe5b33d36c30599b80843ad71e` | V2_2/V3 config/mapping/core/flash/upgrade 源码片段 |
| 私有 stock ELF | 19,019,574 | `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3` | `C:/Users/drq-b/dsh/qin2pro-local/work/e027/stock_12117_vmlinux.elf`（Pi 原件 `/home/pi/qin-re/stock_12117_vmlinux.elf`），不入公共仓库 |
| 私有 stock pramboot 3576 B | 3,576 | `c26b1a6748e65f07cf60ca6d9711aa10003d7b63581ac6a5a82d71435b7cbec2` | `C:/Users/drq-b/dsh/qin2pro-local/work/e027/stock_pramboot_ft8006p.bin`（原厂二进制，不提交公共仓库） |

- 边界：仅静态 ELF/源码对照，无构建、无设备操作、无运行时测试（C-077）；V2_2 配置/mapping 缺 `_FT8006P`/type 0x11，E-026 候选 82/82 符号仍不能静态进入 FT8006P 识别/升级选择；stock pramboot 3576 B 与 V3 3682 / V2_2 4568 / 2880 表均不一致；struct bool 区间布局差异原因 UNKNOWN。

### 4x. E-028（2026-12-21）FTS V2_2 FT8006P 配置与 mapping 隔离构建

| 文件/件 | 大小 | SHA-256 | 说明 |
|---|---|---|---|
| `research/NOTES-028.md` | 6,665 | `1c80f1002ae77a772d4a52d8dad3a3ee32b4a0fcda8855c2d9e242018e1d42fb` | E-028 实验记录（PASS 构建/静态） |
| `kernel/patches/0008-fts-v22-add-ft8006p-chip-config-and-mapping.patch` | 1,829 | `63ced19311ea58129447f63f3b5805c08870e00148fb86d61e8d06c32c042b14` | LF-only/0 CRLF；`_FT8006P=0x86220811`、`FTS_CHIP_TYPE _FT8006P`、mapping type 0x11 |
| `research/evidence/2026-12-21/e028_build_summary.txt` | 2,205 | `5f1c3c95957577b030a2ac85ede678149d44ffa354f833cc34d75ab7dc2e2b18` | 构建摘要、产物哈希、符号/配置检查 |
| `research/evidence/2026-12-21/e028_chip_config_mapping.txt` | 463 | `f8f33b8db3d91f290eaab48c2a403e98da0f59f3191465edd699ca0c77e35435` | 补丁 0008 后配置/mapping 行 |
| `research/evidence/2026-12-21/e028_symbol_diff.txt` | 2,267 | `2b6ff43746ca3775a6e48b98c3b598e74dcb85a6182ea0cf61bda55f5aafe132` | `scripts/fts_symbol_diff.py` 输出（missing 0/extra 71） |
| `logs/E-028/SHA256SUMS` | 1,668 | `b35699714c7cb8f766f1b70a7c0e902c857a96105800e70a607efb3a080e717d` | `logs/E-028/` 20 文件清单（19 日志/脚本 + README）；`sha256sum -c` 20/20 OK |
| `logs/E-028/README.md` | 1,472 | `372a5c0833ca1644f5b999b404c4d66d73a8c9c5c4016a583dfb228b020f3257` | E-028 日志说明 |

- 构建环境：VM los-b1 `/home/drq-b/projects/qin2pro/{clean-e028,out/e028-chip,out/E-028}`，Hadenix `02656cbf` + patches 0001..0008；`qin2pro_fts_v22_defconfig`；GCC 4.9.x 20150123 prerelease；`KBUILD_BUILD_TIMESTAMP='2026-12-21 00:00:00 UTC' USER=builder HOST=qin2pro-build VERSION=1`、`ARCH=arm64 LOCALVERSION=`。
- 产物：resolved.config 109,171 B sha `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e`（同 E-024..E-026）；Image 17,269,216 B sha `159dfd642de3bf8bc78ff808df176b4ae33a92ed90053c1dcf24ee5e737c075e`；Image.gz 6,981,016 B sha `6d2f0010384af52408ffc4108d8cbb295dacf7beff38f29ebf57add0f1d21140`；vmlinux 192,649,040 B sha `d02689560e494892ba47c4f3118cb6a02c7282afec7a6ca7aa92f3c48de611d4`；模块 leds 266,344 B sha `d8e6281536928272d8474978a61247cc0b0464b452fd9c31a367e232f92886cc`、vibrator 234,272 B sha `24d6af55a82146f63df74b2090b4a15aeca89a8746779b360583eb87d75bf7d0`。
- 边界：仅构建/静态；`fts_get_chip_types` 机器码未验（GCC 4.9 objdump 不支持 `--disassemble=<sym>`）；boot-id 0x7f 与 0x86A2 未验；pramboot 3576 vs 3682 B 未对齐；未加载/未运行/未测触摸/未重封 boot/未连接/写/刷写/重启设备；runtime NOT_TESTED（C-078/H-039）。



### 4y. E-029（2026-12-21）FT8006P pramboot 对齐与 `fts_get_chip_types` 范围反汇编（仅云端构建/静态）

| 文件/件 | 大小 | SHA-256 | 说明 |
|---|---|---|---|
| `research/NOTES-029.md` | 6,681 | `9600a71a18f0752b141825afa760b36ef8963564f0401f270d5b1a47141a5529` | E-029 实验记录（PASS 构建/静态；runtime NOT_TESTED） |
| `kernel/patches/0009-fts-v22-use-stock-match-ft8006p-pramboot-v1-3.patch` | 19,641 | `32dfd4e0772c17dfb2896d80e23ff952e9f46199ef158891881fb1ff5ac51b30` | LF-only/0 CRLF；V2_2 FT8006P pramboot include 改指向新增 V1.3 表（18,103 B） |
| `scripts/pramboot_compare.py` | 1,861 | `32b0c5ed88432d6226abc7c652bdde6d58bb4baaa05ea9d3042374fb7b417dda` | 解析 .i pramboot 与 stock bin 字节比较 |
| `research/evidence/2026-12-21/e029_pramboot_source_match.txt` | 1,293 | `6f0465c26433ac2c8de4fc7c2c930bc1feb17bcb26bfccdd22d0c5381a19a3be` | 公开 Volla repo/commit/path/raw URL + compare 输出（3,576 B sha `c26b1a67…`） |
| `research/evidence/2026-12-21/e029_build_summary.txt` | 2,453 | `8c79bda1ac26c3ddd4fcf33832ed66e1bcc831d25cbc643c2b703e85ff32ab44` | 构建摘要、产物哈希、候选 pramboot 验证 |
| `research/evidence/2026-12-21/e029_chip_types_mapping.txt` | 1,340 | `874fa762eafecac0333c6471b7505d7b045cc88d6437596c6ed0e7a989ad7062` | `fts_get_chip_types.isra.3` 范围反汇编与 rodata entry 0x11 |
| `research/evidence/2026-12-21/e029_symbol_coverage.txt` | 10,259 | `762772b7aa1f4d7502721a6bad0651788be81d54070edc5ec74d41a99c4b9111` | `symbol_coverage.py` 输出（candidate text 39,730；built-in missing 190；FTS missing 0/extra 71） |
| `logs/E-029/SHA256SUMS` | 1,860 | `0680e0083c84531655a6db4a484e14192c9fbfb94e9a2ac3ed82ba175e1dac23` | `logs/E-029/` 22 文件清单（21 日志/脚本 + README）；22/22 OK |
| `logs/E-029/README.md` | 779 | `a5fed2209a28ffed7639435c8bf29d081c8d27b42e7d63cf3ea539d0b915688b` | E-029 日志说明 |

- 构建环境：VM los-b1 `/home/drq-b/projects/qin2pro/{clean-e029,out/e029-pramboot,out/E-029}`，Hadenix `02656cbf` + patches 0001..0009；`qin2pro_fts_v22_defconfig`；GCC 4.9.x 20150123 prerelease；`KBUILD_BUILD_TIMESTAMP='2026-12-21 00:00:00 UTC' USER=builder HOST=qin2pro-build VERSION=1`、`ARCH=arm64 LOCALVERSION=`；`BUILD_RC=0 WARNINGS=0 ERRORS=0`。
- 产物：resolved.config 109,171 B sha `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e`（同 E-026/E-028）；Image 17,269,088 B sha `f8634798d948103895a3f8c2cb2603c930513ee095b9ce9bf2e1507a10c934f9`；Image.gz 6,981,025 B sha `2e6373e3c729e62ec49554bb1de0ed7b3fd5e5244a8318f89f8ee5277071fc93`；vmlinux 192,649,048 B sha `5fd6ac677b9cf39571d29dad40ba6bd31e390352e6e3c0d48d513ba6283f1fb3`；模块 leds `16f8106f…`、vibrator `5fdf8694…`。候选 pramboot `pb_file_ft8006p` @ `0xffffff8009091e28` 0xdf8（3,576）提取 sha `c26b1a67…` == stock；`fts_*` 153（不变），设备/stock 82 个 missing 0/extra 71；`fts_get_chip_types.isra.3` @ `0xffffff8008619418` 机器码/rodata type 0x11 `86 22 86 22 86 a2 00 00` 验证在位。
- 边界：公开表与 stock 字节一致仅数据级；boot-id 0x7f/0x86A2、`fts_ft8006p_upgrade_mode` 696 vs 679 ins 与 `upgrade_func_ft8006p` bool 结构布局差异仍未消除；未加载/未运行/未测触摸/升级/未重封 boot/未连接/写/刷写/重启设备；runtime NOT_TESTED（C-079/C-080/C-081/H-040；私有 stock pramboot 二进制在 `qin2pro-local/work/e027/`，不入库）。

### 4z. E-030（FT8006P upgrade/struct/boot-id 静态对照；无新构建）
| 文件 | 字节 | SHA-256 | 说明 |
|---|---|---|---|
| `research/NOTES-030.md` | 5,037 | `96f7cea2698b388971203534a9da3f4e1c5a105d54c5f9f5c6b34be569eefe3a` | E-030 实验记录（静态 PASS，runtime NOT_TESTED） |
| `scripts/ft8006p_upgrade_compare.py` | 5,313 | `04c19ecbb166d113689491574a63c2b918dd3da7e9ecf13d566f52a8acd74d10` | 解析 objdump 指令行、归一化对照 5 个 FT8006P 函数、struct 0x88 B 字段/差异、VALID/INVALID 集合枚举 |
| `research/evidence/2026-12-21/e030_ft8006p_static_compare.txt` | 3,511 | `2bca0435699d2884d56eebeef5fa3171003c7ca0a58a762b5bc32f567112f2f4` | 脚本实测输出（69 行） |
| `logs/E-030/README.md` | 1,120 | `f89530a591287a9564c61091a89508d8e198dfe1c77dd14816652d8799a97592` | E-030 日志说明 |
| `logs/E-030/SHA256SUMS` | 1,346 | `5be403aea6ec5dbea87c7d54c683321b009a432e52b274a283f4995db6122025` | `logs/E-030/` 14 文件清单；14/14 OK |

- 输入：stock 12117 vmlinux ELF（私有 `qin2pro-local/work/e027/stock_12117_vmlinux.elf`）与 E-029 候选 vmlinux（VM `/home/drq-b/projects/qin2pro/work/e029-pramboot/vmlinux`，sha `5fd6ac677b9cf39571d29dad40ba6bd31e390352e6e3c0d48d513ba6283f1fb3`；VM 工作副本 `/home/drq-b/projects/qin2pro/work/e030/`）；GCC 4.9 aarch64 objdump/nm；本次无新构建、无设备操作。
- 结论：5 个 FT8006P 函数指令数 679/52/52/145/44 与 stock 相同；`upgrade_mode` 679/679 全等，`lic_upgrade` 145/145、`get_hlic_ver` 44/44 全等；`upgrade`/`param_upgrade` 各仅 1 条 struct 页立即数差（mask 后 52/52 全等）；E-029 报告 696 vs 679 为 E-025 旧读数。boot-id 0x7f VALID/INVALID 集合与 stock 相等；struct stock `pramboot_supported`@0x46 vs V2_2@0x41 差异保留 UNKNOWN；残差 `fts_fwupg_enter_into_boot` stock 0x138/78 vs cand 0xe4/57 ins 未深究；runtime NOT_TESTED（C-082/C-083/H-041）。
- 边界：`logs/E-030/` 含 10 个 `.dis`、2 个 `.hex`、`e030_extract.py`、README 与 SHA256SUMS；大 ELF 只留 VM `/home/drq-b/projects/qin2pro/work/e030/`；私有 stock ELF 不入库。

### 4ab. E-032（FTS V2_2 ECC 轮询 msleep(20)→msleep(1) 单变量 clean 构建与反汇编验证；2026-12-21）

| 文件 | 字节 | SHA-256 | 说明 |
|---|---|---|---|
| `research/NOTES-032.md` | 6042 | `39c7b2c977b043486c9db377779232905105741b40e8da1821ad43ab651a3909` | E-032 实验记录（构建/静态 PASS，runtime NOT_TESTED） |
| `kernel/patches/0010-fts-v22-align-ecc-poll-delay-with-stock.patch` | 579 | `c7fdb1eae27a537f552b4ac71fef06b9b20f3767c8b57f8a03b74a17c79e273b` | 单变量补丁：focaltech_flash.c:143 msleep(20)→msleep(1)，LF-only/0 CRLF |
| `research/evidence/2026-12-21/e032_build_summary.txt` | 2314 | `73c2c39c3a17a95159b4bd6e54d1a08aaaec1398797a82f1dc7e4ff7eed8b075` | 构建摘要/产物摘要 |
| `research/evidence/2026-12-21/e032_symbol_config_check.txt` | 1240 | `0ed2346f7dbe307c6f5627ae64d71a8e5871b1c292076af1f254ec2bee89fd01` | 符号/config 对照（93,513 符号 0 差，config sha 同 E-029） |
| `research/evidence/2026-12-21/e032_single_variable_disasm.txt` | 1654 | `4c2a850f341d697400ac8cd5bee3a659a2acc2f16680ab93156845bd08ce874a` | 单变量反汇编证据（唯一指令差 + Image 122 B 分类） |
| `research/evidence/2026-12-21/SHA256SUMS` | 2736 | `6c0795f4203ae049c83242349b6847a989ca54154867f835301fbb8ebba37845` | 2026-12-21 证据目录校验清单（30 项全过） |
| `logs/E-032/README.md` | 1605 | `abdc77ce187ed0fad8451c6ac87fe52ce1f5b0f776f8cf32129900df38ef7e36` | E-032 日志说明 |
| `logs/E-032/SHA256SUMS` | 1685 | `161e50b2ce87f2767ec10c117a6231d6586d501ea2d447d7066a013a564355df` | 20 项内容文件校验清单（本文件自身不在内；sha 161e50b2…） |
| `logs/E-032/e032_build.sh` | 4664 | `29c80a7dfd6ba1f1782e801d9aeeccb41ceb10367fb9ebcf9a41b4bb42e7e962` | 云端构建脚本（GCC 4.9/固定环境/产物统计） |
| `logs/E-032/build.log` | 119831 | `90b76cd1718a8469c227cfeeea0d413f8fcdeac1833e2c76866e942216ea68ab` | 完整构建日志（119,831 B；0 warning/0 error） |
| `logs/E-032/defconfig.log` | 451 | `bca919724352a9691e5214aa494e5079f92ec866a971eafe88180685bacca548` | defconfig 日志 |
| `logs/E-032/olddefconfig.log` | 248 | `022f0f9b9772b4b5712b3a53d862809d4cfc120239546ffee0bc0b286c94ffcd` | olddefconfig 日志 |
| `logs/E-032/worktree-add.log` | 2471 | `e0de9af027cc73c61b85883f8a13db9ce04b6f52cd740708b74e81737ffc205f` | clean-e032 git worktree 创建日志 |
| `logs/E-032/e032_vs_e029_focaltech_flash.diff` | 510 | `5d25cd8ff4fc80c30564ab5c1e2904557d7c862c7c10d70884b778d594b93155` | E-029→E-032 源码单行 diff（msleep 20→1） |
| `logs/E-032/ecc-loop-after.txt` | 163 | `de92394f1308bef7082d4d15b69e7080e844b473174de0b2b0617d952bcd08f6` | focaltech_flash.c:141-144 修改后摘录 |
| `logs/E-032/source-diff-stat.txt` | 802 | `21af025a33d7f28fa702c52747c51404077e329624c61d855078f3b2840b59e6` | clean-e032 全部补丁相对基线 diffstat |
| `logs/E-032/resolved.config` | 109171 | `281b6eabcd9acd4137d1b42531204bb48f13f251354f1e0b8da89921958be73e` | 展开后的最终配置（109,171 B，sha 281b6eab… 同 E-029） |
| `logs/E-032/kernel-release.txt` | 8 | `9dc2bc9aa4ac1517118a14274d6b6a3a1b80f3e4b190a18038c89a01b7f6c12c` | kernel release 4.4.147 |
| `logs/E-032/vmlinux.nm` | 4046601 | `a4976ac29a6c0c0f0ea69564758c426cacc868cb08e864c7d803c3dbc0241cb8` | vmlinux nm 符号表（4,046,601 B，93,513 唯一符号） |
| `logs/E-032/fts-symbols.txt` | 5925 | `8315ba2c7fed899062eea72054934eec129671dbb69a8aca681bb58adbf0f652` | 153 个 fts_* 文本符号 |
| `logs/E-032/modules-info.txt` | 604 | `0c1ea20fa39b59eb78fc497c04bc1cd2346c1f3d8e073dcbfff1efc85bb53a21` | 2 个模块 vermagic/SHA-256 |
| `logs/E-032/modules-list.txt` | 153 | `0b1724a195f1a6ae55f54f8b78770ed1c7d75d0d529529d0431b3d85c0ac7ac3` | 模块路径清单 |
| `logs/E-032/sha256sums.txt` | 462 | `f02d310bfc5250d9a2a9948134acd52c9f538f00bb683ba0c400c3c8f76ad548` | Image/Image.gz/vmlinux/resolved.config 哈希输出 |
| `logs/E-032/image_cmp_e029.txt` | 2074 | `f0e6ebf086ae5056c00272c45d2566152b62fa10a32a18cf7b35763edf86e00b` | E-029 vs E-032 Image cmp -l 122 字节差异清单 |
| `logs/E-032/image_cmp_e029.err` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | cmp 错误输出（空） |
| `logs/E-032/ecc-symbol-size.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 未发现未内联 fts_pram_ecc_cal_algo 符号（空） |
| `logs/E-032/pram_write_init_disasm_e029_vs_e032.txt` | 43100 | `4f663e8a696de886c7321ae4bbd1444880060128dcec2a3208945b93407c36d7` | E-029/E-032 fts_pram_write_init 完整配对反汇编（LF 规范） |

**E-032 边界**：仅 clean-e032 云端构建/静态/反汇编；未加载/运行/启动、未测触摸/ECC/pramboot/LIC 升级、未重封 boot、未连接/写/刷写/重启设备，runtime NOT_TESTED（C-086/C-087/H-043）。

## 5. 本地源码克隆
| 树 | 位置 | commit | 文件数 | 体积 |
|---|---|---|---|---|
| 候选 A（Hadenix 4.4.147） | `C:/Users/drq-b/dsh/qin2pro-kernel-tree`（独立工作树，不入库） | `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`（--depth 1） | 56050 | 工作树 942 MB / .git 159 MB |
| 候选 A 云端构建工作树 | VM los-b1 `/home/drq-b/projects/qin2pro/src`（不入库） | `02656cbf2b9dfde4bbfc8fe584a02e25943d2144`（--depth 1）+ E-008 工作改动 | — | 936M；未跟踪 `qin2pro_stock_defconfig`/`qin2pro_bringup_defconfig`/Qin board DTS；E-008 改动 `sprd/Makefile`、`sprd/sharkl3.dtsi`（pwms 修正）；对应补丁见 §4d；E-009 在同一源树加入 aw87339_audio.c/.h、Kconfig/Makefile 与 qin2pro_aw87339_defconfig（补丁 §4e） |
| 工具链（云端） | VM los-b1 `/home/drq-b/projects/qin2pro/toolchain/aarch64-linux-android-4.9` | LineageOS commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc` | — | 74M；两包装脚本首行改 `#!/usr/bin/python3` |

参考仓库（未克隆）：KevinXu07 kernel（4.14.199，@55ba83c0）、KevinXu07 device/vendor（lineage-19.1）、Kscope device（sunflowerleaf）、MotorolaMobilityLLC/kernel-sprd（R-11-release-RONS）。

## 6. 缺失 / 待收集
| 项 | 状态 | 说明 |
|---|---|---|
| 原厂 Android 9 固件（原厂 PAC/OTA/分区镜像） | **PRESENT（内容，两套构建）** | ① PAC v1.1.8：Qin 2 Pro build 251（C-023，E-004）；② q2p 国际版包：SPRD build 12117（C-027，E-005），与现机 vendor/product 内容、dtb/dtbo/vbmeta/l_modem 一致（C-028）。两套构建不同，不能混用；整包 eMMC 刷写/重分区/NV 行为未验证（C-026/C-029）；“DuoQin 官方国际版”来源未证明 |
| 原厂冷启动 dmesg/串口/pstore | MISSING | 当前 /sys/fs/pstore 只有 804 B 历史尾部；dmesg 环缓冲仅 t≈13161 s 后；需用户授权后只读冷重启/串口抓取 |
| 恢复链确认（fastboot 槽位/分区、ResearchDownload eMMC XML、救砖审计） | UNKNOWN | 默认只读；未授权不写实机；PAC FDL2 含 eMMC 字符串但整包刷写/重分区/NV 行为未验证（C-025/C-026） |
| aw87339 驱动源码 | PARTIAL（E-010 已重建构建；E-017 补回调链） | 按 stock 251 反汇编重写主驱动、新增 receiver 实例与 SPRD board hook（E-010），构建 0 warning、符号齐全（C-044/C-045）；设备 5-0059/5-0058 sysfs 匹配（C-042）；`/vendor/firmware` 无 aw87339 文件；E-016：0003 删除 0002 的 aw87339_abrcv/drcv/rcvspk_cfg_loaded 三个 firmware override 回调（stock/设备有、候选缺，C-055）；E-017：新增 0004 恢复 main+receiver 四阶段回调链，GCC 4.9 构建 0 warning/0 error、8 回调/4 固件名齐全（C-057/C-058；H-028），仍未复刻 stock 全局 BSS 写/日志细节；运行时/音频/I2C/固件加载 NOT_TESTED（H-020 静态确认；H-021 运行时 OPEN） |
| focaltech FTS 实现/符号覆盖 | PARTIAL（E-032 后：V2_2 血统、E-026 已补齐 `fts_resume_work`，E-028 `_FT8006P`/type 0x11，E-029 pramboot 3,576 B 与 stock 逐字节一致且 `fts_get_chip_types` 机器码/rodata 静态验证；符号齐但非指令等价、runtime NOT_TESTED） | E-022：设备/stock 12117 的 82 个 `fts_*` 文本符号双向差集 0，核心为 `focaltech_touch_V2_2` legacy 命名（`fts_ts_interrupt`/`fts_i2c_*`/`fts_gesture_init`），V3 的 `fts_irq_handler`/`fts_bus_*` 不在其中；E-008 V3 选型 SUPERSEDED。V2_2 构建 149 个 `fts_*`，设备 82 中缺 8（`fts_crc16_calc_host`、`fts_ft8006p_*` 5 个、`fts_lic_upgrade`、`fts_resume_work`）、多 75；`fts_i2c_read_reg` 54/54 助记符相同，其余函数差异大；`TOUCHSCREEN_ADAPTIVE=y` 与二进制矛盾机制 UNKNOWN；运行时 probe/IRQ/坐标/升级未测（C-069/C-070/C-071/H-034）；E-023 已静态把缺失 8 符号归因（lic 开关关闭、5 个 FT8006P 缺失、crc helper 同族、resume 不同实现；C-072/C-073/H-035），E-024 进一步以单变量开启 `FTS_AUTO_LIC_UPGRADE_EN=1`（补丁 0005）构建，补上 `fts_lic_upgrade` 1 个符号、仍缺 7/多 75；stock vs E-024 反汇编 202/215 ins、助记符相同 68、归一化 58（loose 59），非等价；FT8006P/CRC/resume 未补；runtime NOT_TESTED（C-074/H-036）；E-025 补丁 0006（client 模型 FT8006P + 导出 `fts_crc16_calc_host`）构建后 `fts_*` 156、设备缺 7→1（仅 `fts_resume_work`）/多 75，config 同 E-024，5 函数指令数/助记符同 stock 但 normalized 28–115/117，`upgrade_mode` 679/696 ins（mnemonic 93/normalized 23）非等价，pramboot 3682 vs stock 3576 B 未对齐；runtime/触摸/升级 NOT_TESTED（C-075/H-037）。E-026 补丁 0007 将 `fts_resume_work` 与 V2_2 默认 DEBUG/PINCTRL/POWER_SOURCE_CUST 开关对齐 stock；构建 0 warning/0 error、config 仍同 E-024（109,171 B sha `281b6eab…`），`fts_*` 153、设备 82 符号 missing 1→0、candidate_only 75→71，resume 0x160/88 ins 但归一化比 0.8864、多写 `fb_tpd_suspend_flag`、非等价；全量 missing 190（无 FTS 组）；未加载/运行/实机，runtime NOT_TESTED（C-076/H-038）。E-027：stock probe 硬编码 `0x86/0x22` type 0x11，V2_2 `_FT3427` 配置/mapping 无 type 0x11，符号齐仍缺芯片识别/升级路径；stock `upgrade_func_ft8006p` `pb_length=3576` pramboot（sha `c26b1a67…`）与 V3 3682 / V2_2 4568 / 2880 表均不同；静态 PASS（C-077）。E-028：补丁 0008 增加 `_FT8006P=0x86220811`+type 0x11 mapping；clean-e028 构建 0 warning/0 error、resolved config 同 E-026、`fts_*` 153 且设备/stock 82 个 fts_* 符号 missing 0；仅构建/静态，`fts_get_chip_types` 机器码/硬件 chip-id/boot-id 0x7f/pramboot 3576 vs 3682 B 未验，runtime NOT_TESTED（C-078/H-039）。；E-032（补丁 0010 仅 `msleep(20)`→`msleep(1)`）clean 构建/静态 PASS：config 同 E-029（sha `281b6eab…`）、93,513 唯一符号 name/address/type 0 差、`fts_pram_write_init` 仅 `ffffff800861d1e4` 从 `52800280`→`52800020`，Image 122 字节差为立即数/路径/build-id；`msleep(1)` 的硬件 ECC/升级效果及 runtime 仍 NOT_TESTED（C-086/C-087/H-043，NOTES-032） |
| Windows ADB 空序列号（E-021） | CONFIRMED（运行时） | adb 37.0.0 因 gadget serialnumber 空（1 B newline）在 `usb_windows.cpp:603` 丢弃接口；root 写 `ro.serialno` 后 Windows 弹授权并上线（长度 20 B）；Linux adb 容忍并显示 `(no serial number)`；重启后 configfs 持久性未验证（C-065/H-032） |
| 设备 built-in 符号覆盖差距 | OPEN（静态线索，E-016） | stock 12117 nm==设备 built-in（36,869）；E-010 缺 220（20 clone-suffix + 200 base-absent：FTS 26/MIR3DA 56/STK 65/SPIDEV 12/IR 9/F2FS 6/NSA 4/HEADSET 4/I2C 4/AW87339 3/VMA 2/未分类 9）/多 3,056；设备 spidev_* 12 与 config `SPI_SPIDEV=n` 矛盾；分组启发式，需源码/反汇编/运行时（C-053..C-056）；E-037 静态定位公开 GPL-2.0 候选源（SPRD/W250/Nubia/Samsung/Volla 等），并集覆盖 MIR3DA 50/56、NSA 4/4、helper 7/8、STK3X3X 18/18、STK 45/47；无单一源完整重合（C-094/C-095/H-048，NOTES-037）；E-038 已移植 SPRD MIR3DA 并隔离构建：MIR3DA 41/56、helper 7/8、NSA 4/4，built-in missing 171→119（clone 21 + base-absent 98：F2FS 6/HEADSET 4/I2C 1/MIR3DA 15/STK 65/UNCLASSIFIED 5/VMA 2），STK 65 仍缺，DT 无 mir3da 节点/probe 路径 UNKNOWN，runtime NOT_TESTED（C-096/C-097/H-049，NOTES-038） |
| boot.img 签名/AVB 与 bootloader 接受条件 | UNKNOWN | E-008 仅 unsigned 静态封装（无 AVB footer）；E-015 已确认 stock header id 遵循 AOSP mkbootimg 公式并对 E-015 重算（`6946c6ef…`，E-012 `109eb4b1…` 为前身、仅 id 20 B 不同，去嵌入 vbmeta/AVB footer）；bootloader 接受性仍 UNKNOWN；需恢复链确认与用户授权实机验证（C-040/C-049/C-052） |
| P3 最小启动/实机测试授权 | BLOCKED（等待恢复链确认与操作窗口） | 用户 m04849 已授权方案 B（仅写 recovery+vbmeta，boot 不动），并要求实际刷机前先完成 recovery→Android 重启循环确认；截至 E-021 尚未完成该循环、未写/未重启/未进 fastboot；E-015 boot 候选仍备；Windows adb 已可用（E-021） |
| recovery-only 签名路径（E-018）→ scheme B 候选（E-021） | 静态 PASS；实机待确认 | sign.pem = AOSP testkey_rsa4096 仅匹配顶层 vbmeta；recovery chain 64ed81bb 私钥缺失。E-021 已静态生成并验证 scheme B：signed recovery sha `80a13671…`、new vbmeta sha `b8e0bf43…`（11/11 chain descriptor 匹配，除 recovery 公钥外 10 个 raw-equal，DHTB trailer 重建，verify RC=0）；未写设备/未重启/未进 fastboot；bootloader 接受性与写入恢复链 UNTESTED |
| TWRP USB 修复（E-019） | signed 候选静态就绪；实机待确认 | 设备树溯源 C-062；USB 根因 legacy init vs ConfigFS-only 内核（C-063/H-030）；新 overlay init + unsigned 候选 `dd55fa68…`；E-021 已签名（`80a13671…`）并配新 vbmeta（`b8e0bf43…`），init 自带 serialnumber `qin2pro`（C-066）；Windows adb 可用但等待恢复链确认/操作窗口；TWRP 运行时 NOT_TESTED |

### 4aa. E-031（FT8006P 升级入口链静态对照；无新构建、无代码改动）
| 文件 | 字节 | SHA-256 | 说明 |
|---|---|---|---|
| `research/NOTES-031.md` | 5,844 | `9ed194c4aeebd16663b732a6c3946c3fc72814ddf1f2ccf9f5e129b37b77b5c6` | E-031 实验记录（静态 PASS/时序差异，runtime NOT_TESTED） |
| `scripts/upgrade_entry_compare.py` | 5,356 | `bdf42a6b45c1f676f28f7980b1d8d91304876c4c6c01033aa5c2b01460a788eb` | 解析 .dis 对照 enter_into_boot/pram_write_init、literal 差异、msleep、ECC markers、struct hexdump |
| `research/evidence/2026-12-21/e031_upgrade_entry_compare.txt` | 2,259 | `7798bead9a29f3fecb8dcc200934b13c79c3bf98a2dda37e859db381cf496968` | 脚本实测输出（复跑逐字节一致） |
| `logs/E-031/README.md` | 1,053 | `c8ffb36cc9ad5c35395fc16943e173058df90a7848f7a7b2c9560c8331f046f0` | E-031 日志说明 |
| `logs/E-031/SHA256SUMS` | 470 | `7e90ddcb2f28ec370cc0904df8950c746bff46fdda3a02236f111a6d622f989e` | 4 个 .dis + README 共 5 项；5/5 OK |
| `logs/E-031/stock_fts_fwupg_enter_into_boot.dis` | 4,839 | `26728ec53f3cf3816bb284e436fb6b2b5fbf164f6d7f3a71a9d04da809920d7b` | stock 12117 enter_into_boot 反汇编 |
| `logs/E-031/cand_fts_fwupg_enter_into_boot.dis` | 3,647 | `35dcd615ceb2255aa89e116c6bbdddddf7afbbe0537536b2b81c2a3e11d021d0` | E-029 候选 enter_into_boot 反汇编 |
| `logs/E-031/stock_fts_pram_write_init.dis` | 21,090 | `294cc0c3d2e0a18b4d5da3f89f6ecb26da4549e0f7a6291867f517336ba48d3a` | stock 12117 pram_write_init 反汇编 |
| `logs/E-031/cand_fts_pram_write_init.dis` | 21,504 | `84fb6d9c7d04ec8a348c5f2e032e50af13ec76ecbe3b79557971c158f0f1cd9f` | E-029 候选 pram_write_init 反汇编 |

- 输入：stock 12117 vmlinux ELF（私有 `qin2pro-local/work/e027/stock_12117_vmlinux.elf`，19,019,574 B sha `57468574644541896b15fcc73a68d62dd04a4ff62a4ac2160eb44cc393a6b2e3`）与 E-029 候选 vmlinux（sha `5fd6ac677b9cf39571d29dad40ba6bd31e390352e6e3c0d48d513ba6283f1fb3`）；无新构建、无代码补丁、无设备操作。
- 结论：`fts_fwupg_enter_into_boot` 78 vs 57 ins，stock 独有 `fts_fwupg_check_state`/`fts_fwupg_reset_in_boot`；FT8006P stock byte@0x44=0、pramboot_supported=1（stock@0x46/候选@0x41），两侧都进入 `fts_pram_write_init`；`fts_pram_write_init` 365/365 mnemonic 全同、68 调用序相同，7 处字面差（5 地址重定位 + 1 struct 标志偏移 + 1 msleep 1 vs 20）；ECC 完成轮询 msleep(20) vs stock 1 ms（循环同为 100 次）为 20× 时序差，runtime NOT_TESTED（C-084/C-085/H-042）。

**E-031 对 FTS 行的状态更新**：升级入口链静态对照（无构建）：`fts_fwupg_enter_into_boot` 78 vs 57 ins 的额外分支对 FT8006P 不可达，`fts_pram_write_init` 仅存地址/struct 偏移与 ECC 轮询 msleep(20) vs stock 1 ms 时序差；仅静态，runtime NOT_TESTED（C-084/C-085/H-042，NOTES-031）。

**E-030 对 FTS 行的状态更新**：E-029 候选 5 个 FT8006P 函数与 stock 指令级一致（`upgrade_mode` 679/679；696 是 E-025 旧候选读数）；boot-id 0x7f 的 VALID/INVALID 集合静态相等（VALID {8622}、INVALID {8622,86a2}）；struct `pramboot_supported` stock@0x46 vs V2_2@0x41 差异 UNKNOWN；仅静态/反汇编，runtime NOT_TESTED（C-082/C-083/H-041，NOTES-030）。

## 4ac. E-033/E-034（2026-12-21，静态/构建）
| 文件 | 大小 | SHA-256 | 说明 |
|---|---|---|---|
| `research/NOTES-033.md` | 10,078 | `124ec79c893e0f8e520394902b38744f963308a4348919d4fcb3082d541c25c6` | E-033 缺失符号源/配置对齐报告 |
| `research/evidence/2026-12-21/e033_missing_source_reconcile.txt` | 13,054 | `837e5d4298fabdadc07c314abb260c7e893d48bf388fcdc1563f1cf755c46158` | E-033 对齐输出 |
| `scripts/missing_source_reconcile.py` | 10,039 | `b7c8cd44aecf513f9acd6999ed4c5f55330d16d0a2d6f79b4f1af2a9557e5594` | E-033 分析脚本 |
| `kernel/patches/0011-arm64-config-enable-spi-spidev.patch` | 396 | `1d221f0f51071180143c7652fe411078c500a7ec3feb2d2d035a341f060fbfd5` | E-034 单变量补丁（LF-only，0 CRLF） |
| `research/NOTES-034.md` | 10,346 | `74cec5b7b2083070c44b6a68fbed72292212b0ddfeb15078c8fca199aa7df394` | E-034 构建/静态报告 |
| `research/evidence/2026-12-21/e034_build_summary.txt` | 2,629 | `d54546b48d1a90f1a4a0b4046ebb7835d4848b2d53fb61eccfa7b1b9fac0441a` | E-034 构建摘要 |
| `research/evidence/2026-12-21/e034_config_spidev.txt` | 1,007 | `e136857bf2d42f7f19242d79e37c577cde6f2adc71615d234cb71c92095dfc45` | E-034 config diff/单键核对 |
| `research/evidence/2026-12-21/e034_missing_reconcile.txt` | 10,991 | `ad6e56cc7bba9eb349875fed336afc5bb4d6a247d918f881632eb0e7e62950ca` | E-034 重跑缺失符号对齐 |
| `research/evidence/2026-12-21/e034_symbol_diff.txt` | 1,693 | `56713f0ba5036f83c6ac2f75f53e1db9ce9caaf6025870e7256d8285e78d0657` | E-034 符号增加/移除 |
| `research/evidence/2026-12-21/SHA256SUMS` | 3,287 | `bc1d3c7021bf33ecbdfd58a1b3bb5d6109acc66f12a18a3f8518dfe211211e18` | E-035 追加后 36 项全过 |
| `logs/E-034/SHA256SUMS` | 1,606 | `40d60e6566f99bb8c2e69c850903350a73f5cc7a4fe0eb317ebc5f3e4af68c96` | logs/E-034 19 文件清单 |

- E-033：静态源码/配置/符号核对（无构建、无设备操作）：190 missing = 19 clone-suffix-only + 171 base-absent；SPIDEV 12 源在基线但 config n（stock/设备二进制含 spidev 符号且无 spidev.ko，机制 UNKNOWN）；F2FS 6/HEADSET 4/I2C 4/IR 9/MIR3DA 56/NSA 4/STK 65/UNCLASSIFIED 9/VMA 2 归因见 NOTES-033；仅静态启发式，runtime NOT_TESTED（C-088/H-044）。
- E-034：补丁 0011 仅 `CONFIG_SPI_SPIDEV=y`；clean-e034 @02656cbf+0001..0011、`qin2pro_fts_v22_defconfig`、GCC 4.9，BUILD_RC=0 WARNINGS=0 ERRORS=0、defconfig warning 0；resolved config 109,160 B sha `9ac7f0b2e1ee745d9d0209154bc9e0fe0944d11c6d810020ab3bf65008f89751` 与 E-032 仅第 1762 行差异；产物 Image 17,269,344 B `9d6e0cc8…`、Image.gz 6,986,179 B `f444eb00…`、vmlinux 192,738,288 B `a9b3eac8…`、vmlinux.nm 4,047,509 B `39afd67e…`、leds 266,352 B `1e492c13…`、vibrator 234,280 B `dd1edaa3…`；SPIDEV 文本符号 15，symbols added 27/removed 0，E-033 脚本重跑 candidate text 39,744、missing 180（clone 21+base-absent 159）、SPIDEV 组消失；Image cmp 9,611,981 字节位置不同/18,002 段（布局/重定位，不能解读为单指令差）。大产物留 VM `out/E-034/` 与 `out/e034-spidev/`，完整 cmp 在私有 work；未加载/运行/未重封 boot/未操作设备，runtime NOT_TESTED（C-089/H-045）。
### 4ad. E-035（2026-12-21，静态）
| 文件 | 大小 | SHA-256 | 说明 |
|---|---|---|---|
| `research/NOTES-035.md` | 6,601 | `cd98d77844652fbc9b5d78711328403d5223217ea15ddbccacadc507b777f565` | E-035 静态报告（SPIDEV/DT，无构建/无设备操作） |
| `scripts/spi_spidev_static.py` | 8,254 | `fc55b6f7e4cefe6c5b59350086ded340e9f69c8c347cc38a636df25cca9a633c` | E-035 只读静态分析脚本 |
| `research/evidence/2026-12-21/e035_spidev_dts_static.txt` | 5,122 | `e1a8cc7b6b68fb83f3ba25a2de76af645c385d4126b83a37c82e3029154fd54e` | E-035 脚本输出（104 行） |

- E-035（静态/无构建/无设备操作）：输入 `dev_runtime.dts`（sha `c2a24bb9…`）、`drivers/spi/spidev.c`（sha `766c8dc5…`）、stock nm（sha `468eec66…`）、设备 kallsyms（sha `e5a5bd99…`）、E-034 vmlinux.nm（sha `39afd67e…`）。runtime DT 唯一 SPI 客户端 `spi@70b00000/spi-ir`（reg `<0x00>`，compatible `Silead,silead_fp`）；`spi@70a00000`/`70b00000` 为 `sprd,spi-r4p0`，`70c00000`/`71400000` disabled，`41800000` 子节点 `sprd,sc2721`。`spidev_dt_ids[]` 仅 `rohm,dh2228fv`/`lineartechnology,ltc2488`（`spidev.c:695`；`:705/:716/:824/:831`），DT 匹配 NONE、含 spidev compatible 0、基线 DTS 命中 0；故 `CONFIG_SPI_SPIDEV=y` 不会 probe `spi-ir`、不会创建 `/dev/spidev`、不修复 IR。基线 C/H exact compatible `Silead,silead_fp`/`sil,silead_fp` 命中 0，仅 `drivers/power/zte_misc.c:220 bool is_silead_fp(void)` fingerprint helper。符号：stock/设备均 14 行/13 唯一文本名且规范化相等；E-034 15 行/14 唯一名（多 `spidev_exit` @`ffffff8008d0ce24`，part `.part.4/.part.5` vs stock `.part.7/.part.8`）。config：设备/stock defconfig 1750 `# CONFIG_SPI_SPIDEV is not set`；E-034 resolved 1762 `CONFIG_SPI_SPIDEV=y`；stock config n 与含 spidev 符号矛盾仍 UNKNOWN。证据校验：`research/evidence/2026-12-21/SHA256SUMS` 36/36 OK（sha `bc1d3c70…`）。结论仅静态，未加载/运行/测 spidev probe/传输/IR、未重封 boot，runtime NOT_TESTED（C-090/C-091/H-046，NOTES-035）。

### 4ae. E-036（2026-12-21，构建/静态）
| 文件 | 大小 | SHA-256 | 说明 |
|---|---|---|---|
| `kernel/patches/0012-spi-spidev-add-silead-ir-extension.patch` | 6,412 | `1f42734a61e7283c93f5167b9d49ac96f1c43b1d04b581568f5a3a010f219f91` | E-036 单文件补丁（LF-only，0 CRLF） |
| `research/NOTES-036.md` | 9,393 | `3e766c131951e804da84edd10bb9a99d35f36a55762bfd80290cec2e344419c3` | E-036 实验记录 |
| `scripts/ir_extension_static.py` | 4,746 | `872613116d169b3515d771d761e950e444f5b47d3c7c44d5d80f6200b07212de` | E-036 IR/spidev 静态分析脚本 |
| `research/evidence/2026-12-21/e036_build_summary.txt` | 2,939 | `95a73d1ce59d1a706d88810ed65efdc64e692ae9c48de4e4988a1143f375d16c` | E-036 构建摘要 |
| `research/evidence/2026-12-21/e036_symbol_diff.txt` | 2,110 | `2f49f4087966b25fe7f84898034d8fdd66e47c6880a1bc86309744b401cbf2f6` | 符号增删 |
| `research/evidence/2026-12-21/e036_ir_extension_static.txt` | 6,819 | `10c65f550a7dc4ab025164e781f3f51574b9f4502485f191e760f400b29d8c12` | IR 扩展静态核对 |
| `research/evidence/2026-12-21/e036_missing_reconcile.txt` | 9,912 | `a0973fc33248de09a379d79c36f01ed5c37c3079a542ad3b12ecd8ee3116e9d6` | 缺失符号重跑（180→171） |
| `logs/E-036/SHA256SUMS` | 1,931 | `af0806bc3118c8a66a59b908afe97f60d8df794a68ccd13a95e168fd4398ee6a` | logs/E-036 清单（全过） |
| `logs/E-036/build.log` | 119,860 | `f24f4720608c9bf0613b69d8642fafb5963ad1b233d65bf6bdf9b37f48c95e58` | 构建日志 |
| `logs/E-036/resolved.config` | 109,160 | `9ac7f0b2e1ee745d9d0209154bc9e0fe0944d11c6d810020ab3bf65008f89751` | 同 E-034 |
| `logs/E-036/vmlinux.nm` | 4,048,059 | `17aad888ba66772089e1e7f7fcded0d04b8eb92823026ccb64953ca5d052ef0c` | 候选符号表 |
| `research/evidence/2026-12-21/SHA256SUMS` | 3,751 | `baab87fd76a8f844133ff96e27726e8e13a2374c163db668f62b326cac4cae24` | 41 项全过（含 E-037） |

- E-036（构建/静态，无设备操作）：补丁 0012 在 `drivers/spi/spidev.c` 按 stock 12117 反汇编重建 Silead IR 厂商扩展（`Silead,silead_fp`、`get_ir_dts_info` GPIO/`en_gpio` 与 2.8V `ir_power`、`test`/`ir` sysfs、`test_ir`/`ir_thread_func`/`ir_store`/`ir_show`、`ir_suspend`/`ir_resume` pm_ops、`silead_fp_dev`、`sileadfp` chardev，移除 `spidev_exit`）；clean-e036 = Hadenix `02656cbf` + 0001..0012、`qin2pro_fts_v22_defconfig`、GCC 4.9，`BUILD_RC=0 WARNINGS=0 ERRORS=0`，release 4.4.147；9 个 IR 符号全部出现（`get_ir_dts_info` T，其余 t），spidev 文本符号 14 行/13 唯一名/12 归一化集合与 stock 相等（part 后缀 `.part.6/.part.7` vs stock `.part.7/.part.8`），symbols added 23/removed 5，缺失 180→171（clone 21 + base-absent 150）、IR/SPIDEV 组消失；产物 Image 17,269,472 B sha `17e6bf01…`、Image.gz 6,986,989 B sha `e962729e…`、vmlinux 192,743,648 B sha `a4a9ab2c…`、leds `1b8cbf13…`、vibrator `c8368e11…`。`test_ir` 在 kmalloc 失败时候选安全早退 `-ENOMEM`（stock 继续 NULL 写，已知偏差）；仅构建/静态/反汇编，未加载/运行/测 IR GPIO/regulator/SPI 传输/sysfs/触摸/LIC 升级、未重封 boot/未操作设备，runtime NOT_TESTED（C-092/C-093/H-047，NOTES-036）。

## 4af. E-037（2026-12-21，静态来源核对；无构建/无设备操作）
| 文件 | 字节 | SHA-256 | 说明 |
|---|---|---|---|
| `research/NOTES-037.md` | 11,396 | `eb9ea3dd4d3b73e32db5bff24c2d9437a361914c554e3ff9070785656742286c` | 实验记录（INCONCLUSIVE/PARTIAL 静态） |
| `scripts/sensor_source_provenance.py` | 8,892 | `286b4a78d9d057dcb624212fa360904f4a5f62d9851589066ef822252da173c6` | 公共 GPL-2.0 候选元数据/覆盖/ELF 字符串核对脚本 |
| `research/evidence/2026-12-21/e037_sensor_source_provenance.txt` | 17,844 | `f3c3e12590f0f5751fd8a1f59e715631dd74d2582c8d04c7c0f762f7646dc404` | 来源/覆盖/缺符号/字符串匹配证据 |
| `research/evidence/2026-12-21/SHA256SUMS` | 3,751 | `baab87fd76a8f844133ff96e27726e8e13a2374c163db668f62b326cac4cae24` | 目录清单更新为 41 项全过 |

- 私有候选源：`qin2pro-local/work/e037/cand/` 15 个文件（SPRD SC9832E @0575b83b、W250 @1b799281、Nubia NX659J @6384c171、Samsung universal7885 @ae3bd5ae、Volla mt6763 @e1490490 等，均保留 GPL-2.0 头；不入库）；stock ELF 字符串/路径证据见上述 evidence。
- E-037（静态来源核对，无设备操作）：... 覆盖与缺口详见 NOTES-037 与 evidence；无单一公共源完整重合，非指令/行为等价，未移植/未构建/未加载/未运行，runtime NOT_TESTED（C-094/C-095/H-048）。


## 4ag. E-038（2026-12-21，SPRD MIR3DA 加速度计移植与 clean 云端构建；仅构建/静态，无设备操作）
| 文件 | 字节 | SHA-256 | 说明 |
|---|---:|---|---|
| kernel/patches/0013-input-misc-add-sprd-mir3da-accelerometer.patch | 113,458 | 1e4c85228104249b99fa45ac5e7519e1150895c2219e823389461326b5b2bafe | LF-only/0 CRLF，3,837 行；core/cust/Kconfig/Makefile/in-tree defconfig；源自 E-037 SPRD SC9832E |
| research/NOTES-038.md | 11,216 | 8cbbe5500b2080bf2ef30c3be2aac2a32977ca35f2bf32f9e8d4a2e5a4a69e3b | 实验记录 |
| scripts/mir3da_port_static.py | 4,528 | 9cb1336568cef1dd2d69f6e95dc5894c76e390d185ec31dfc248beeae452e4aa | 静态核对脚本 |
| research/evidence/2026-12-21/e038_build_summary.txt | 2,321 | 5afbe44c27df484d6de60eb0af41b0e517c40526f4192778e8ac37dd56c48301 | 构建摘要 |
| research/evidence/2026-12-21/e038_config_vs_e036.diff | 459 | 104868c0e231ce67dd966e38124b5fd6872abbd62d84bdcc7e641f209ae5d0fa | resolved.config 仅多 CONFIG_INPUT_MIR3DA_I2C=y |
| research/evidence/2026-12-21/e038_symbol_coverage.txt | 8,795 | c68a902d70ae0157eb80ad4a3e85f100a4363527fd7b7b769277a688ec62be5e | 符号覆盖 |
| research/evidence/2026-12-21/e038_missing_reconcile.txt | 7,768 | 6232f3e80cf298052a94681ab4c2119cb463fa18ab52074a1c7725c89f3628d0 | 缺失对账 171→119 |
| research/evidence/2026-12-21/e038_mir3da_port_static.txt | 4,026 | a0af6f5835c94e8279c4b420c4865b7665c11c722105232cb6fbef5fc64a31e2 | MIR3DA/NSA/helper/DT 静态核对 |
| research/evidence/2026-12-21/SHA256SUMS | 4,209 | ac5418225b0a8b070256be1d7571271176731f6a78338c1db73d5e55d6c1c7f0 | 46 项全过 |
| logs/E-038/SHA256SUMS | 1,675 | 7dd070907938a440451ec3f0bc229ca2cdb2508d9d95924b9d965a0dae25f4a7 | 20 文件全过 |
| logs/E-038/build.log | 120,060 | 8007699e4e7827362f323440e1fd6f7bea5419dda263a2bc10c3a84a10aa957d | GCC 4.9 构建 0 warning/0 error |
| logs/E-038/resolved.config | 109,186 | b3fcdd9e0cb7e1a6e3e70f91090d5ee08500b268c0a5404fe0cc6fd05ae30395 | 相对 E-036 仅多第 1618 行 |
| logs/E-038/vmlinux.nm | 4,052,216 | 8bc4a31174ffc997da6acaea36144a6c4d60e2926f1b007828ca1a951e6be8b5 | 95,840 行 |
| logs/E-038/e038_build.sh | 5,060 | 47edae0af580b468b0bb6a50852f0ebb91a3c770215b667d16b59ec1a9dc998d | VM 构建脚本 |
- 大产物不入公库：Image 17,286,880 B sha a8d2b533dd0082d9476927702ecdf347c4f32589d407221c7fd32b44eadd950b、Image.gz 6,995,860 B sha e5b98c984d756158bfbc6f4cf56f192ff09605ebf7dd4c17757aee4f1d544a5b、vmlinux 192,874,248 B sha 6045bde3de469c45ac97424406b3e3b7a2c82e8ab1b66427c06d1e255fd58e14、leds 266,352 B sha 9a8eb7fc…、vibrator 234,280 B sha 5501efd2…；留 VM /home/drq-b/projects/qin2pro/out/E-038/ 与 out/e038-mir3da/。
- 构建/静态：clean-e038（Hadenix 02656cbf + 0001..0013）、qin2pro_fts_v22_defconfig、GCC 4.9、BUILD_RC=0/WARNINGS=0/ERRORS=0、release 4.4.147；mir3da_* 41/56、NSA 4/4、helper 7/8、built-in missing 171→119、candidate text 39,814；dev_runtime.dts 无 mir3da 节点/probe 路径 UNKNOWN；未加载/运行/启动/测量/重封 boot/写设备，runtime NOT_TESTED（C-096/C-097/H-049）。

## 4ah. E-039（2026-12-21，STK3x3x ALS/PS 驱动移植与 clean 云端构建；仅构建/静态，无设备操作）
| 文件 | 字节 | SHA-256 | 说明 |
|---|---:|---|---|
| kernel/patches/0014-input-misc-add-stk3x3x-als-ps-driver.patch | 163,467 | 2a6afc4e6e255100dcf7c767e1c0105d144da92f9980347abf786d17291b7c20 | LF-only/0 CRLF，5500 行，9 files +5440；Nubia STK3x3x+sensor_common，poll_delay 参考 ASUS，misc/ioctl/delay 按 stock 反汇编重建 |
| research/NOTES-039.md | 13,277 | 907067f963b411479aa3b505aedca1b8040ac394f16d03bf79ee1eb86ca4050e | 实验记录（E-040 历史更正） |
| scripts/stk_symbol_check.py | 7,580 | 3806002843f36d9b63c7ea02363639cd64da0014e099f7c8512d1dadfa641927 | STK/STK3X3X 符号/配置/DT 静态核对脚本 |
| research/evidence/2026-12-21/e039_build_summary.txt | 4,310 | 96f8d3736933e24d0764ffc63c8f60a524a7e6e860a18cf6a9724b953ea49001 | 构建摘要 |
| research/evidence/2026-12-21/e039_symbol_check.txt | 7,524 | 01336e6e8a6ecf58e9a56a1702c0271c720fc7e2e1f4ec9a9fe566df6d802e6a | 覆盖 STK 47/47 + STK3X3X 18/18，raw 缺 6 clone 变体 |
| research/evidence/2026-12-21/e039_missing_reconcile.txt | 6,587 | d70f4984bf3530bfde868da3d6d9a22ba288ea0b105b2e51850997b83c3de51f | 缺失对账 119→60 |
| research/evidence/2026-12-21/SHA256SUMS | 4,751 | c42dca9acb0e64e4503aa051b31b7e857e962d0d1ec1409dc18b2be0d6300815 | 52 项全过（E-040 后更新；E-039 时为 49 项 4,479 B cfc5694c…） |
| logs/E-039/SHA256SUMS | 1,669 | 0f4bc150bdd3896471099b994486c784504b2f31a7c19e384be41f437a693f26 | 20 文件全过（目录 21 文件含 SHA256SUMS） |
| logs/E-039/build.log | 120,254 | 9da015682e8857af8549642301099d40df0a788e2066fa467cad0cd327577fcf | GCC 4.9 最终构建 0 warning/0 error（早先失败日志已覆盖） |
| logs/E-039/resolved.config | 109,209 | 2289553f8fce06d43991354cfc52f92edcaa834bcf7ca402d3347d347447e0ff | 相对 E-038 仅多第 1620 行 CONFIG_INPUT_STK3X3X=y |
| logs/E-039/vmlinux.nm | 4,060,810 | ce7b80883eebd25f205ae4ec0fe0e387a2e0141fc419c5ca66dce7a3dd2adb94 | 96,060 行 |
| logs/E-039/e039_build.sh | 4,892 | fe0a0136d178f22f09564f113207a81d28cbb62e1b64845357d87c8912560c0c | VM 构建脚本 |

- 大产物不入公库：Image 17,354,848 B sha 5b46a1f80bb899903df2cf4d0ca0fba127c68e1dd707aad873dfa71ca19361c4、Image.gz 7,021,265 B sha 84343a5c37f6717ed3c8894bfafcaba60642bff2979c6d7e1d10ce922ec6e6c9、vmlinux 193,159,864 B sha 1a28d2087af453e76a9d006dfe0412c52bedf0848670a4844d0c50db6f0f7514、leds 266,344 B sha 0921afce0495bf61061ecfa33fbb2c0d01412a670afb42f38807878339053c75、vibrator 234,272 B sha af5be2808d41aa0a1e012c8f01193859d3cbbf003ef581b33fc0e324d75c430d；留 VM /home/drq-b/projects/qin2pro/out/E-039/ 与 out/e039-stk/。
- 构建/静态：clean-e039（Hadenix 02656cbf + 0001..0014）、qin2pro_fts_v22_defconfig、GCC 4.9、BUILD_RC=0/WARNINGS=0/ERRORS=0、release 4.4.147；候选 STK 文本符号 111（stk_ 81 + stk3x3x_ 30），基名覆盖 stock/设备 STK 47/47 + STK3X3X 18/18，raw 缺 6 个 clone 变体，额外 34+12；built-in missing 119→60（clone 21→26、base-absent 98→34：F2FS6/HEADSET4/I2C1/MIR3DA15/STK1/UNCLASSIFIED5/VMA2）；candidate text unique 39,930。已知差异：未实现 stock delay_store 对 +636/+640/+632 三 int 清零（E-040 历史更正：E-039 另外实际用 60 ms 下限；E-040 补丁 0015 修正为 110 ms 并清 fir.sum/number/idx）；dev_runtime.dts 无 STK/als_ps 节点（i2c4 tcs3430@39 disabled，compatible ams,tcs3430），device_modules 仅 tcs3430 Live，device_input_devices 无 STK/als_ps；未加载/运行/启动/测 ALS/PS/重封 boot/操作设备，runtime NOT_TESTED（C-098/C-099/H-050）。

## 4ai. E-040（2026-12-21，STK delay_store 110ms/FIR 对齐与 clean 云端构建；仅构建/静态，无设备操作）
| 文件 | 字节 | SHA-256 | 说明 |
|---|---:|---|---|
| kernel/patches/0015-align-stk-delay-and-fir-reset.patch | 717 | 71c193404993e1136ee3ebe464357def9f29feca9fd6b7d7d661ef13c361a2ff | LF-only/0 CRLF，22 行；仅改 stk3x3x_main.c：MIN_ALS_POLL_DELAY_NS 60000000→110000000；delay_store 清 fir.sum/number/idx |
| research/NOTES-040.md | 9,797 | f94916d3ed6a204953c157cbd8ea7c3a1736592e27159de497e5b745c41c91c7 | 实验记录 |
| scripts/stk_delay_check.py | 2,646 | b0d3ca838198303ccccabb59e55ac9994a560d1375e91d759e9d84237511de3c | STK delay_store/show 静态核对脚本，输出 STATIC_CHECK_PASS |
| research/evidence/2026-12-21/e040_build_summary.txt | 4,667 | 1b59c2a450368ea83a1271ea65205172338dc8c23bbef46a3c224b4f5699232a | 构建摘要 |
| research/evidence/2026-12-21/e040_static_check.txt | 1,939 | 4585eb8bfbb46c3e2ece76e3834eb02dcd4f573bd47c8408a74045b7e4bc4fa5 | 反汇编静态核对（阈值/FIR/指令数） |
| research/evidence/2026-12-21/e040_symbol_config_check.txt | 1,479 | bed89c720f3edee0fbea67bb15c4cced148ed8d2d8eb5ae84fd423a53a2796dd | 配置/符号/补丁/边界摘要 |
| research/evidence/2026-12-21/SHA256SUMS | 4,751 | c42dca9acb0e64e4503aa051b31b7e857e962d0d1ec1409dc18b2be0d6300815 | 52 项全过（含 E-040） |
| logs/E-040/SHA256SUMS | 2,244 | 068b072469dd853681b4c4f896b1539ac8995cebdb394f3bc35bd03063ce81ab | 26 项全过（README 已含 stock_stk3x3x_get_als_reading.dis） |
| logs/E-040/e040_build.sh | 4,975 | c1778161a9afbf6c4234846d035002b697bc341a0e3a718ae246f03dc24f7fa2 | VM 构建脚本（必须 bash 执行，VM sh 为 dash） |
| logs/E-040/build.log | 120,254 | 97f03b43cb1009dc80e11412793ea9450bcbf59b9dad2592a8f4899e1ae5dafd | GCC 4.9 clean 构建 0 warning/0 error |
| logs/E-040/resolved.config | 109,209 | 2289553f8fce06d43991354cfc52f92edcaa834bcf7ca402d3347d347447e0ff | 与 E-039 逐字节相同（config_vs_e039.diff 0 B） |
| logs/E-040/vmlinux.nm | 4,060,810 | 898348fada7b61fc9a7c286db33407aa5d2226838c055ab5a4806e7a4d56e7df | 96,060 行 |

- 大产物不入公库：Image 17,354,848 B sha 1f251c182d009b3c093087185554ef00569e9fa53dfb8d2ee7514d77c82abd15、Image.gz 7,020,952 B sha 35021eef5d8ed7c3fdcaa7749731f31965bf166c77434e0921d575658d05e8f5、vmlinux 193,159,864 B sha 6ebc352ae9f16ca83b5bb9278ea568237b36c09cd87d7e863bb6aba2b4ad7b96、leds 266,344 B sha d9ff63ae…、vibrator 234,272 B sha 80818b18…；留 VM /home/drq-b/projects/qin2pro/out/E-040/ 与 out/e040-stk/。
- 构建/静态：clean-e040（Hadenix 02656cbf + 0001..0015）、qin2pro_fts_v22_defconfig、GCC 4.9、BUILD_RC=0/WARNINGS=0/ERRORS=0、release 4.4.147；nm 96,060 行 name/type added 0 removed 0，12,812 unique type+name 地址平移；E-039 delay_store 实际 60ms/236B/无 FIR 零写 → E-040 110ms/248B/写 [x19,#792/#796/#800]；stock 110ms/256B/写 [#632/#640/#636]；delay_show 两侧各 23 条指令序列相同；残余日志差异（stock 2 次 printk vs E-040 1 次 dev_err、clamp 无日志）与 struct 偏移 +160 仍在；未加载/运行/启动/测 ALS/PS/IRQ/suspend-resume、未重封 boot/未操作设备，runtime NOT_TESTED（C-100/C-101/H-051）。

## 4aj. E-041（2026-12-21，MIR3DA step/enable 重建与 clean 云端构建；仅构建/静态，无设备操作）
| 文件 | 字节 | SHA-256 | 说明 |
|---|---:|---|---|
| kernel/patches/0016-mir3da-add-step-and-enable-functions.patch | 7,992 | b9fea2adf6a1c731d2b4bc50cc6f8eb239576507d96b68de4e0bb7bf45167790 | LF-only/0 CRLF，234 行；12 个 MIR3DA step/enable 函数与 sysfs（W250/stock 来源） |
| research/NOTES-041.md | 7,169 | f8b9d99b178678bf537259502b7119c4920233596edc94b911d6eb7d0319fb0e | 实验记录 |
| scripts/mir3da_step_compare.py | 2,354 | 002b9c83055b7edeac32f107c4a0be6731ac2871a94aab83ff9659502edaa102 | 新增函数 vs stock 反汇编对照脚本 |
| research/evidence/2026-12-21/e041_build_summary.txt | 2,112 | 508806d9cbb342ff9ffb688ce85f3433808c3b81aad11861b61f056831de8442 | 构建摘要与产物哈希 |
| research/evidence/2026-12-21/e041_missing_reconcile.txt | 6,320 | d47e57b731420e0049f67d0d131594b15fc52a4d571dde2e4b4163090d1748af | 设备 built-in 缺失对账（60→48） |
| research/evidence/2026-12-21/e041_static_compare.txt | 3,409 | 81719dd065f0a1a3c345728c1ace3bfd3f25f64c0d2dde59ef59f0b166b9b893 | 反汇编静态对照（9 同/3 差异） |
| research/evidence/2026-12-21/SHA256SUMS | 5,023 | e52f646e44dedd6d8cb2333e12b21924c4e969837e47e88110370f95b6e0df31 | 55 项全过（含 E-041） |
| logs/E-041/SHA256SUMS | 1,501 | 99d9c270b472e99b7ff6741fafc6498df261ba0ad44d77aab6319dc60165d26f | 18 文件全过 |
| logs/E-041/e041_build.sh | 4,919 | 8eca8066213fcf93f8c399b459d16f2ffb5b3308392c2775d17bb674495a20f4 | VM 构建脚本（必须 bash 执行） |
| logs/E-041/build.log | 120,260 | 1ae01e8bf34ac1a1c750fe020edfb285c1575d5da023b55b59e4ba33eeac96a5 | GCC 4.9 clean 构建 0 warning/0 error |
| logs/E-041/resolved.config | 109,209 | 2289553f8fce06d43991354cfc52f92edcaa834bcf7ca402d3347d347447e0ff | 与 E-040 逐字节相同（config_vs_e040.diff 0 B） |
| logs/E-041/vmlinux.nm | 4,061,405 | 6b62fce9ccefa4c1bad99c9cd4ac4b699469fbfced04589200bc7ecd1964237b | nm 符号表 |

- 大产物不入公库：Image 17,354,848 B sha 34d5774d9174efc5835de0e1695152ab1511485e33029fbc641515241a1174ea、Image.gz 7,022,384 B sha f0aacb278c43b9f6954489f5371eb107f51c3587d7ae57dcdad4b8a00f6a7a1c、vmlinux 193,169,200 B sha e24d345db909bed28656677ba2c39102a5e89b38bde70061dab4cbb463ff5a41、leds 266,352 B sha 693d968d…、vibrator 234,280 B sha 2dc4d1d9…；留 VM /home/drq-b/projects/qin2pro/out/E-041/ 与 out/e041-mir3da/。
- 构建/静态：clean-e041（Hadenix 02656cbf + 0001..0016）、qin2pro_fts_v22_defconfig、GCC 4.9、BUILD_RC=0/WARNINGS=0/ERRORS=0、release 4.4.147；resolved.config 109,209 B sha 2289553f… 同 E-040；符号 added 32/removed 17，missing 60→48（clone 26 + base-absent 22：F2FS6/HEADSET4/I2C1/MIR3DA3/STK1/UNCLASSIFIED5/VMA2），candidate text unique 39,942；9/12 函数助记符序列与 stock 一致，get_step_data/clear_step_data/irq_init 存在差异；DT 无 mir3da 节点、probe 路径 UNKNOWN；未加载/运行/测传感器/计步/suspend-resume、未重封 boot/未操作设备，runtime NOT_TESTED（C-102/C-103/H-052）。
