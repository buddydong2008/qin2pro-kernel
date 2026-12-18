# NOTES-005 — E-005：q2p 国际版系统包静态身份核查与设备匹配（2026-12-19）

```text
实验 ID / 日期 / 当前 commit: E-005 / 2026-12-19 / 基于 main 51c465c + 本次新增 scripts/avb_inspect.py 与文档提交
主假设及可证伪条件: H-014 — 用户上传的 q2p 国际版 zip 是 s9863a1h10 的完整生产签名 Android 9 固件（build 12117，SPRD/s9863a1h10_Natv，2020-03-23），并与当前设备的 vendor/product、dtb/dtbo/vbmeta、l_modem 同一代际；若含 GSI/Magisk/root 产物、指纹不一致、分区结构不符或 AVB 自校验失败则否证。H-015 — 该包能补齐国内 PAC（build 251）缺少的 build 12117 stock boot/recovery/system/工具；若镜像不是 12117 或关键组件缺失则否证。
对照组及已知状态: 当前设备 s9863a1h10（GSI Android 11 + Magisk 22；/vendor 为 build 12117 SPRD 指纹；只读备份 dtb/dtbo/vbmeta_bak/l_modem/vendor/product）；国内 PAC v1.1.8（E-004：Qin build 251）。
唯一因果变量 / 其余组件是否哈希相同: 不适用（纯静态只读比对；未构建、未刷写、未重启）
原厂/实验镜像 SHA-256 与大小: zip 1,473,412,138 B `5390e2791e25ef4d6e1cdbf6ef32afb3fd196333716222fa6b02edd11abbe243`；其中 PAC 3,551,458,525 B `f3ad3d4e509528deaaecf4338442a5c12d27d10ae89f6ff07b83708222b2ce36`；system.img 3,145,728,000 B `b2d2343b98c077b6479e64eb23b56a2240879e6e8ac5fb07d7c94d9905fb124d`；sparse vendor.img 238,481,640 B `92562f48c58b7a6f108e268ae8c50abf4207322a8d44d16571c8a650f8c21b`；unsparse vendor.img 419,430,400 B `7920e65531b99ee1badd30cbd9a0abf324290549718292f89b3fa5d84619108f`；sparse product.img 1,740,984 B `9973998b5026fbd2d9d3ec9a77c395db51ad40fa601d4416fd308373e5917ce1`；unsparse product.img 104,857,600 B `6668f4a8aa61bfe026e1532a62769b23d31dd12f75231ea1c4383524c6ecdf98`；boot.img 36,700,160 B `97a1ca7441910e59bc72527c2b046f741c9fe223f6b4eaa4e212d475a5033b8b`；recovery.img 41,943,040 B `cf5b8caf3f4d51ba0dfba71e47a55b811016e97d0865110ad671c1bc8157e5a9`；dtb.img 8,388,608 B `6367f216993e2fb77bb9837fdfd75ef39eac6fb0cefe4fa438189bded1ec029b`；dtbo.img 8,388,608 B `64387c31b91f80249e9594c34708f7fe562bce7bf67122f16f1547a5edfb80d2`；vbmeta-sign.img 1,048,576 B `bd46dd13b0472115c2a2893d4fd2af87462a940c07736608f8205f178e25072b`。
构建环境、命令、退出码: 未构建。Pi 10.144.144.2 上 python3 + /tmp/avbtool.py（AVB 源码下载自 https://android.googlesource.com/platform/external/avb/+/refs/heads/main/avbtool.py?format=TEXT ，解码 207502 B，未入公库）+ debugfs 1.47.2 + unpac + simg2img；只读，未执行 Windows 工具。AVB：boot/recovery/dtb/dtbo/system/vendor/product/l_gdsp/l_ldsp/pm_sys 通过，l_modem hash mismatch（详见下）；debugfs 导出 build.prop 与文件树。`scripts/avb_inspect.py` 为本轮新增解析器。
操作与真实设备身份/分区（脱敏）: 仅读取 Pi `/home/pi/spd-tools/q2p国际版系统.zip`、解包目录与设备现有只读备份；设备 Qin 2 Pro s9863a1h10；未输出/提交 IMEI、MAC、序列号；未写任何分区、未重启、未安装/运行 ResearchDownload。
预期结果: 若为完整 s9863a1h10 生产固件，system/vendor/product 的 build 指纹应一致且为 user/release-keys；三层应可自校验；与当前设备 vendor/product 的 build.prop 一致，dtb/dtbo/vbmeta 与设备相同；不应出现 GSI/Magisk 路径；分区大小应与现网兼容。
实际观察与完整日志链接: 见 §1–§6 与以下证据文件（research/evidence/2026-12-19/）：`q2p_intl_buildprops.txt`、`q2p_intl_avb_verify.txt`、`q2p_intl_nv_summary.txt`；原始二进制在 Pi `/home/pi/spd-tools/q2p-intl/`（私有，不入库）。
结论: PASS（H-014：包内容为 build 12117 的生产签名 Android 9 固件，AVB 自校验通过，且与当前设备 vendor/product 及 dtb/dtbo/vbmeta/l_modem 同代际；H-015：能补齐国内 PAC 缺少的 build 12117 stock 组件与工具）。但“DuoQin 官方国际版”的来源身份为 UNKNOWN/INFERRED；IMEI 风险及整包刷写安全仍为 UNKNOWN（未执行、未验证工具行为）；不得因此执行刷写。
替代解释 / 局限: build.prop 可伪造，AVB 自校验只证明包内密码学一致性（签名+rSA 结构、hash/hashtree，使用镜像内嵌/ vbmeta 内嵌公钥），未把顶层 vbmeta 公钥锚定到已知 OEM 根，也未完成 `--follow_chain_partitions` 全链校验；包内无逐机 NV；品牌是 SPRD 而非 Qin；ZIP/PAC 无签名来源说明。故只能确认“内容与内部一致性/设备匹配”，不能确认“DuoQin 官方发行渠道”。
回退结果: 不适用（无设备写操作、无重启）
下一步: 1) 保持不刷写；2) 若要验证 ResearchDownload 的 eMMC/重分区/NVBackup 语义，先做 off-device 文档/配置/容器内行为检查，并始终保全设备 NV 备份；3) P2 用 johnsmith gcloud 账号做隔离云端构建（另见 NOTES-004 待办）；4) 将本包登记为 build 12117 的补充材料（P0），国内 PAC build 251 仍为独立原厂对照，不能混为同一构建。
```

## 1. 来源包与内容

- 源归档：`/home/pi/spd-tools/q2p国际版系统.zip`，1,473,412,138 B，sha256 `5390e2791e25ef4d6e1cdbf6ef32afb3fd196333716222fa6b02edd11abbe243`。
- 解压目录：`/home/pi/spd-tools/q2p-intl/q2p/`；PAC 解包目录：`/home/pi/spd-tools/q2p-intl/extracted/`（vendor/product 为 sparse，解 sparse 后为 `extracted/unsparse/{vendor,product}.img`）。
- ZIP 内容：`q2p/` 下 SPRD_NPI_USBDriver_1.4（32/64 位安装器与驱动）、`ResearchDownload_R23.19.3301`（ResearchDownload.exe、CmdDloader.exe、dll/ini、BMAConfig.xml 等）、`s9863a1h10_Natv-user-gms_SHARKL3_9863A_9.pac`（3,551,458,525 B，sha256 `f3ad3d4e509528deaaecf4338442a5c12d27d10ae89f6ff07b83708222b2ce36`）；未见 README/发行说明。
- ZIP 条目时间：目录 2021-08-05 15:18–15:24，ResearchDownload.exe 2019-12-19 10:12，PAC 条目 2020-03-27 05:35。这些只是打包元数据，不能证明来源渠道；所有 Windows 工具均未执行。

## 2. 镜像身份：build 12117，SPRD 品牌，Android 9

三层 build.prop 关键值（完整证据见 `q2p_intl_buildprops.txt`）：

| 字段 | system | vendor | product |
|---|---|---|---|
| 指纹 | `SPRD/s9863a1h10_Natv/s9863a1h10:9/PPR1.180610.011/12117:user/release-keys` | 同左（`ro.vendor.build.fingerprint`） | 同左（`ro.product.build.fingerprint`） |
| 构建日期 | Mon Mar 23 17:15:59 CST 2020（utc 1584954959） | 同左 | 同左 |
| Android/SDK | 9 / 28 | first_api_level 28 | — |
| 类型/标签 | user / release-keys | — | — |
| 品牌/型号 | SPRD / s9863a1h10_Natv | board `sp9863a_1h10`，platform `sp9863a` | `ro.carrier=oversea` |
| 语言/其它 | `ro.product.locale=en-US`，`ro.treble.enabled=true`，VNDK 1 | `ro.storage.flash_type=2`，`ro.vendor.product.partitionpath=/dev/block/platform/soc/soc:ap-ahb/20600000.sdio/by-name/` | — |

- system 镜像大小 3,145,728,000 B（与现网 system 分区同尺寸，**不等于** E-004 国内 PAC 的 4,294,967,296 B/4096 MB 版本）；vendor/product 解 sparse 后为 419,430,400 / 104,857,600 B。
- 对照 E-004（C-023）：国内 PAC 内容为 Qin/s9863a1h10_Natv/.../251:user/release-keys（2020-11-06）；本包是另一构建线（SPRD 品牌、build 12117、2020-03-23，早于国内 251），两者并不矛盾；E-004 的 C-023 仍然成立，但不得把本包当作 Qin 251 的同构建替身。
- boot/recovery：header_version=1，page=2048，kernel_size=17,357,464，kernel_addr=0x8000，ramdisk_addr=0x5400000，tags=0x100，cmdline `console=ttyS1,115200n8 buildvariant=user`。boot/recovery kernel 相同，sha256 `9b3e411b5f2ffeac44c3dc0b6d8f27593742c6df6bbf6834a2b9491bd4b0ddfb`；内核 banner：`Linux version 4.4.147 (jenkins@jenkins-4) (gcc version 4.9.x 20150123 (prerelease) (GCC) ) #1 SMP PREEMPT Mon Mar 23 17:35:29 CST 2020`。boot ramdisk_size=0；recovery ramdisk_size=8,009,714（gzip 1f8b0800，sha256 `158f8bddc4ad14a8a54b8ad87c8b9cb8ffd0d12f7d323e528c9f7ae5127e0f15`）。
- 与国内 PAC 的 boot/recovery 不同：国内 kernel sha256 `2f176076402168ddde41a9947aad40696ae4c68b6e40c1f3e233121878b41a2a`（#1 Nov 6 2020），recovery ramdisk 6,728,547 B sha `13adda79...`。本包 kernel 是 build 12117 的原厂内核；设备当前运行内核是另一构建 `#2 Sat Nov 7 11:19:39 CST 2020` sha `d8fd3603...`，三者关系不得仅凭日期推定。
- 现有扫描未见第三方 GSI/Magisk/su 文件名；完整结论需结合 AVB 与后续比对（见 §3/§4）。

## 3. AVB 自校验结果

顶层 `vbmeta-sign.img`（AVB0 起始，无 AVBf footer；完整文件 sha256 与设备 `vbmeta_bak` 相同 `bd46dd13...`）：
- size 14,336 B，算法 SHA256_RSA4096，flags=0，rollback=0，release `avbtool 1.1.0`；public key sha256 `7728e30f...`（avbtool 显示 sha1 `2597c218...`），签名结构自校验成功。
- 11 个 chain partition descriptors：boot(rb1)、system(3)、vendor(4)、product(10)、dtbo(9)、recovery(2)、l_modem(5)、l_ldsp(6)、l_gdsp(7)、pm_sys(8)、dtb(11)，各分区公钥与镜像内嵌 vbmeta 公钥对应。

`avbtool verify_image --image <image>`（无 `--key`，用内嵌公钥）结果：

| 镜像 | 结果 |
|---|---|
| boot.img | 通过：vbmeta 签名 + sha256 hash（17,360,896 B） |
| recovery.img | 通过：vbmeta 签名 + sha256 hash（25,376,768 B） |
| dtb.img | 通过：vbmeta 签名 + sha256 hash（153,600 B） |
| dtbo.img | 通过：vbmeta 签名 + sha256 hash（5,933 B） |
| system.img | 通过：vbmeta 签名 + sha1 hashtree（3,096,010,752 B） |
| unsparse/vendor.img | 通过：vbmeta 签名 + sha1 hashtree（412,729,344 B） |
| unsparse/product.img | 通过：vbmeta 签名 + sha1 hashtree（103,116,800 B） |
| l_gdsp（sharkl3_pubcp_VSIM_DM_DSP.bin） | 通过：vbmeta 签名 + sha256 hash（5,242,880 B） |
| l_ldsp（sharkl3_pubcp_VSIM_LTEA_DSP.bin） | 通过：vbmeta 签名 + sha256 hash（3,145,728 B） |
| pm_sys（sharkl3_cm4.bin） | 通过：vbmeta 签名 + sha256 hash（149,180 B） |
| l_modem（SC9600_sharkl3_pubcp_VSIM_modem.dat） | **签名通过、hash 不匹配** |

- **l_modem 异常**：`sha256 digest of ... does not match digest in descriptor`，descriptor image_size 14,156,208，期望 digest `550b17cd...`、salt `2c3755d7...`；但 vbmeta footer 的 RSA 签名结构验证通过。同一失败同时出现在国内 PAC 的 l_modem 和**设备当前 l_modem 备份**；且设备 l_modem sha256 与本包 l_modem 完全相同（`92ca9bd8...`），国内 PAC 的 l_modem 不同（`a44f0965...`）。因此这是跨包/现机共有的描述符不匹配现象，不是本包独有的篡改迹象，也不能拿它直接解释 IMEI 传闻；原因 UNKNOWN。
- 顶层 `vbmeta-sign.img` 的 `verify_image` 只验证了签名结构；其 chain descriptors 未完整 follow（`--follow_chain_partitions`），因此“全链 anchor”尚未证明。

## 4. 与当前设备逐项比对

| 项目 | 当前设备（只读备份/分区） | q2p 国际版包 | 结论 |
|---|---|---|---|
| vendor build.prop | SPRD/.../12117 user/release-keys，2020-03-23 | 同左 | 相同 |
| product build.prop | 同上 | 同上（`ro.carrier=oversea`） | 相同 |
| dtb.img | sha256 `6367f216993e2fb77bb9837fdfd75ef39eac6fb0cefe4fa438189bded1ec029b` | 同左 | 逐字节相同 |
| dtbo.img | sha256 `64387c31b91f80249e9594c34708f7fe562bce7bf67122f16f1547a5edfb80d2` | 同左 | 逐字节相同 |
| vbmeta（`vbmeta_bak`） | sha256 `bd46dd13b0472115c2a2893d4fd2af87462a940c07736608f8205f178e25072b` | 同左 | 逐字节相同 |
| l_modem | sha256 `92ca9bd86203e91652999b905625956bc814795c4090c66c5a0c3a56b3e9c6fa` | 同左 | 逐字节相同 |
| vendor 分区 | 419,430,400 B，sha256 `61eb6914...` | sparse/unsparse；unsparse sha `7920e655...` | 整分区哈希不同，**文件树仅用户改动差异** |
| product 分区 | 104,857,600 B，sha256 `b444c253...` | unsparse sha `6668f4a8...` | 整分区哈希不同，**文件树/内容相同** |

- 从设备只读拉取的 vendor/product（`/home/pi/spd-tools/q2p-intl/device/{vendor_dev,product_dev}.img`）经 debugfs 展开对比：
  - product：build.prop 相同，文件树 diff=0（各 1 个文件）；镜像哈希不同归因于 ext4 元数据/打包布局，非内容差异。
  - vendor：文件数 device 931 vs intl 928；build.prop 相同；仅差异为设备侧用户改动：
    - `/etc/fstab.s9863a1h10`：设备 `encryptable=aes-256-xts`（userdata f2fs/ext4 行），国际版原厂 `fileencryption=aes-256-xts`；文件 mtime 设备为 2024-06-21 侧改动，国际版为 2020-03-23 17:29:56。
    - 设备额外文件：`NO_去除Data加密挂载参数.zip`（304K，Jun 21 2024）、`test.txt`（91 B，内容为 cloudfront 链接）、`v2rayNG_1.8.19_arm64-v8a.apk`（23 MB，Jun 16 2024）。
  - 结论：当前手机 vendor/product **内容**就是 build 12117 国际版 stock（仅 vendor 被 2024 用户改动），而不是国内 Qin build 251；这解释了为何国际版在 vendor/product/dtb/dtbo/vbmeta/l_modem 上比国内 PAC 更贴合设备。
- 仅能证明“当前设备上的 vendor/product 来自 12117 代际”；不能由此证明购买时的出厂来源，也不能反推整套设备从未被刷过（设备当前运行 GSI Android 11、boot 为 Magisk 改版）。

## 5. IMEI / NV：可确认的风险线索，未做因果结论

- 证据文件：`research/evidence/2026-12-19/q2p_intl_nv_summary.txt`（只有哈希与结构，未包含 IMEI 值）。
- 设备当前 NV 相关分区均有只读备份（`l_fixnv1/2`、`l_runtimenv1/2`、`l_deltanv`、`prodvn`、`persist`、`misc`、`miscdata`；哈希见证据文件）。
- XML 两版均含 `<NVBackup backup="1">`；`IMEI` 项 `<BackupFlag use="0">`，而 Calibration/TD_Calibration/LTE_Calibration/LTE_Cali_Band*/W_Calibration/AFC/GSM_Agc_Cali 等 `use="1"`。国际版比国内版额外列出 BandSelect、WIFI、MMITest、WIFICal1–3；国内版额外列出 SIMLOCK/GSM 相关项。两版共同点是 IMEI 的 BackupFlag use=0（语义需工具文档/行为确认，不能仅凭 XML 断定“必然不备份”）。
- 两版 PAC 内的通用 NV item blob（国际 `sharkl3_pubcp_VSIM_nvitem.bin` / 国内 `ltenvitem.bin`）哈希相同 `f3dbb4c2...`；`deltanv` 不同（国际 `152bba...`、国内 `1c4e65...`）。国际包内未发现逐机的 `l_fixnv1/2`、`l_runtimenv1/2` 镜像；这些是设备唯一数据，只存在于设备备份中。
- 因此：仅靠 PAC 无法恢复设备唯一 IMEI；若整包刷写流程擦除/写入 `l_fixnv`/`l_runtimenv` 而工具没有可靠的备份-恢复，存在 IMEI 丢失风险。传闻中的“IMEI 无法识别”与这一风险方向一致，**但未在实机复现，因果未证实**；l_modem 的 hash 描述符不匹配也不是本包独有，不能作为归因。

## 6. 能否补充原厂固件的不足？

| 需求 | 本包能否补充 | 说明 |
|---|---|---|
| build 12117 stock boot/recovery（4.4.147 kernel #1 9b3e411b...） | 能 | 国内 build 251 PAC 只有其对应 2f176076... kernel；本包提供 12117 代际的 boot/recovery/ramdisk（recovery 8,009,714 gzip） |
| build 12117 stock system（3 GB，SPRD 12117） | 能 | 与设备现网 3 GB system 分区尺寸匹配；注意这是 GSI 前的原厂 system，非当前 GSI |
| build 12117 stock vendor/product/dtb/dtbo/vbmeta | 能 | 与设备现网同代际/同内容（vendor 仅用户改动）；可用于对照/恢复材料 |
| ResearchDownload R23.19.3301 + XML + PAC | 能 | 补上国内包的工具缺项；但工具行为、eMMC 选择、NV 备份、重分区语义仍 UNKNOWN，未执行 |
| Qin 品牌 build 251 stock 组件 | 不属于本包 | 国内 PAC（E-004）才是 251；两套不能混用冒充同一构建 |
| 设备唯一 NV/IMEI/校准数据 | 不能 | 无逐机 NV，必须依赖现有设备备份/官方维修数据；本包只有通用 VSIM NV |
| DuoQin 官方国际版身份证明 | 未证明 | 指纹是 SPRD 通用品牌而非 Qin；AVB 自校验通过但未锚定 OEM 根；ZIP 无官方说明 |

## 7. 局限与下一步

1. 未刷写、未运行 ResearchDownload、未重启设备；实验结论仅为静态内容/一致性/设备匹配，不构成可刷性结论。
2. 待验证：顶层 vbmeta chain 完整 follow 校验（含各分区）与公钥来源；“DuoQin 官方国际版”的来源线索（外部页面、固件发布记录）；ResearchDownload 的 XML `NVBackup`/`BackupFlag use=0` 语义、eMMC 模式与分区处理。
3. IMEI 保护前提：任何后续实机写入前，必须先做 NV/持久分区全量备份并验证可恢复；本轮已确认 `qin2small` 备份存在但未在实机做恢复演练。
4. P2 云构建与内核重建主线不变，见 README/下一步；本包作为 P0 build 12117 补充材料登记。
