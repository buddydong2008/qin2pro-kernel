# NOTES-004 — E-004：PAC 内容身份与存储适配静态复核（2026-12-19）

```text
实验 ID / 日期 / 当前 commit: E-004 / 2026-12-19 / 基于 main aaddf8a（随后文档提交）
主假设及可证伪条件: H-002rev — PAC v1.1.8 by Sillage 内的 system/vendor/product/boot/recovery/dtb/dtbo/vbmeta 是 Qin 2 Pro（s9863a1h10）Android 9 原厂发布构建（build 251 / 2020-11-06）；若 build.prop 指纹与产品名不符、含 GSI/Magisk/root 痕迹、AVB/DTB/DTBO 与设备不匹配，则否证。H-002b（eMMC 适配）— 该 PAC 可按其自身分区表整包用于本机 eMMC 64GB 设备；若工具/包仅支持 NAND、分区表不可写或镜像与设备硬件不符，则否证。
对照组及已知状态: 当前设备 Qin 2 Pro s9863a1h10，eMMC 64GB（mmcblk0 120,832,000 扇区 = 61,865,984,000 B），运行 Phh Treble vanilla GSI Android 11 SDK30 + Magisk 22；vendor 分区指纹 SPRD/s9863a1h10_Natv/s9863a1h10:9/PPR1.180610.011/12117:user/release-keys（2020-03-23）；当前 p30 system=3,145,728,000 B、p12 logo=3,145,728 B、p36 userdata=57,822,658,048 B。PAC 为同产品另一构建（Qin/…/251，2020-11-06）。
唯一因果变量 / 其余组件是否哈希相同: 不适用（静态只读材料比对；未构建、未刷写、未重启）
原厂/实验镜像 SHA-256 与大小: PAC 4,987,432,615 B sha256 `04c213ec764d1383580c6ec67bf6f872fccfa51bc6a6505c2476c799e32486d7`；system.img 4,294,967,296 B `8c717ec134938f219b2d76087f97cf2f2d2e661ec202f3436f522892384b1fed`；vendor.img 419,430,400 B `f343757f97466c18684e59e78e73f89f1a05731e17b239b2f5471ab9f88ca849`；product.img 104,857,600 B `5a68e8f10c0b7e84637391de4986a5bd282cca650848c49d4522e00804e0d4f7`；boot.img `ee2bd8c9705755655a80f3047e216863ebd2ed3cbc999146f3c887deac7973b3`；recovery.img `c6ab4836e699a3643b4859d4095cf5bfb305d1ce7094234aa7d97d0c88ab3c8e`；dtb.img `7ef51489d48d03bbde4988775be5dc08e6306977998fb33df540ef1defd2a547`；dtbo.img `1c433334bd6e6f01b8aafe882e0592ddb2ded69e4d34748d80913807eb508c4b`；vbmeta.img `bd46dd13b0472115c2a2893d4fd2af87462a940c07736608f8205f178e25072b`；XML 21,317 B `2bd0d675b37b3b651b97ac1b58d7096d433ddad019629b3190fa4d15d273c508`。
构建环境、命令、退出码: 未构建。Pi 10.144.144.2 上 debugfs 1.47.2（`sudo -n /sbin/debugfs`）、sha256sum、strings、Python 3 解析 AVB footer；设备经 Pi `adb -d shell su -c` 只读查询 getprop/blockdev；全部 exit 0。
操作与真实设备身份/分区（脱敏）: 只读取证；设备 Qin 2 Pro s9863a1h10；未输出 IMEI/MAC/serial。
预期结果: 若 PAC 为原厂 Qin 2 Pro Android 9 镜像，其 system/vendor/product 的 ro.*.build.fingerprint 应为 Qin 指纹且 release-keys；system/vendor/product 镜像应有 AVB footer；vbmeta/DTB/DTBO 应与实机备份一致或仅差构建增量；不应出现 GSI/Magisk/root 路径。
实际观察与完整日志链接: 见下节与 `research/evidence/2026-12-19/pac_identity_static.txt`（本轮新增，含所选字段与复现命令）。
结论: PASS（H-002rev：PAC 内容身份 = Qin 2 Pro Android 9 原厂发布构建；H-002b：eMMC 整包可用性仍为 OPEN，未验证刷写/工具行为）
替代解释 / 局限: build.prop 本身可被伪造；但 system/vendor/product 三层指纹一致、release-keys/user、无 su/magisk/phh 文件名、镜像带 AVB footer、vbmeta 与设备 vbmeta_bak 哈希一致、DTB/DTBO 与设备高度一致，合并支持“原厂构建内容”。`by_Sillage` 与 XML 头注释 `This firmware package is organized by Sillage` 说明 Sillage 是 PAC 整理/打包者，不等于镜像由第三方重编。尚未验证 AVB 公钥链/RSA 签名有效性、`unpac` 全量逐文件提取后的所有属性、ResearchDownload 对 eMMC 的实际选择逻辑、重分区与 NV 备份行为；未实测任何刷写。
回退结果: 不适用（本轮无写操作、无重启）
下一步: 1) 静态解析 vbmeta 公钥/描述符并核对 system/vendor/product AVB footer 与 vbmeta 的 chain；2) 核对 PAC XML 的 Partitions 是否由 ResearchDownload 用于重分区（当前实机 system 3GB/logo 3MB，而 PAC XML system 4GB/logo 20MB），并在无设备风险前提下做工具层/抓包/文档验证；3) 保留 NV/IMEI 备份前提，任何实机刷写另行授权；4) P2 用用户授权之 johnsmith gcloud 账号建立云端构建机，按 BASELINE 固定 commit 构建。
```

## 1. 结论与纠正

- **纠正上一轮 C-014 的定型**：上一轮把 `by_Sillage` 名称、XML NAND 字段、空 prodnv/全零 persist、NV 号段不同等合并推断为“第三方/通用打包固件、非原厂”，证据不足。E-004 的本地静态证据表明 PAC 内系统镜像就是 Qin 2 Pro Android 9 release-keys 构建 251（system/vendor/product 指纹一致，2020-11-06），且 VBMETA 与设备 `vbmeta_bak` 完全一致，DTB/DTBO 与设备同源。故旧结论中“内容为第三方、非原厂”部分应标记为 **REFUTED（证据不足的过度推断）**；原厂内容身份改为 **CONFIRMED**。
- **仍待验证的不是“是否原厂”，而是“在当前 eMMC 分区表上如何/能否整包写入”**：
  - 设备现网 eMMC 64GB（`/sys/block/mmcblk0/size` = 120,832,000 扇区 = 61,865,984,000 B）；现网 36 分区中有 `system 3,145,728,000 B`、`logo 3,145,728 B`、`userdata 57,822,658,048 B`。
  - PAC XML 的 `Partitions` 注释单位为 MBytes：`system size=0x1000`（4096 MB = 4,294,967,296 B）、`logo size=20`（20 MB），`userdata size=0xFFFFFFFF`（自动填充）；其余 33 个分区尺寸与现网一致。`system.img` 文件 4 GiB，AVB footer 内 `original_image_size=4,227,117,056 B`、`vbmeta_offset=4,294,090,752`、`vbmeta_size=2,624`，它要求落在 4 GiB 的 system 分区中；塞入当前 3 GB system 分区不可能（不是可直接 `dd` 的镜像）。
  - XML `FlashTypeID=1`（注释 0=Nor / 1=Nand）、`NAND_FDL`、`YAFFS_IMG2` 只是该包 XML 的类型标签；但 PAC 的 FDL2 二进制明确包含 eMMC 代码路径字符串（`eMMC`、`The Emmc partition config was used`、`Find gpt header from user partition,emmc was used`、`The Emmc rpmb partition was used`），FDL1 也含 `vddemmccore`/`vddsdio`。因此 **不能仅凭 FlashTypeID=1 判定 PAC 只能在 NAND 上使用**；ResearchDownload 是否会依据设备或 XML 选择 eMMC 模式、是否按 XML 重写分区表（从 3GB/3MB 变为 4GB/20MB），需用工具行为或文档/实验验证。
  - XML 含 `<NVBackup>` 块（Calibration/IMEI/LTE 校准项；`IMEI` 的 `BackupFlag use=0`，若干校准项 `use=1`）。完整刷写对 NV/IMEI 的影响取决于 ResearchDownload 的 NV backup 选项与工具实现，上一轮“必然覆盖 IMEI”表述过强，应改为“存在覆盖/丢失风险，未验证工具备份恢复行为”。
- 设备当前 vendor 分区来自 Android 9 构建 12117（SPRD 品牌指纹，2020-03-23），而 PAC 为 Qin 品牌指纹构建 251（2020-11-06）；两者同产品/同平台但构建不同。设备当前 GSI 是 Android 11（ro.build.version.release=11/SDK30，userdebug/test-keys）；当前 `/vendor` 仍是 9。这与用户所说“当前运行第三方 Android 11、PAC 内是原厂 Android 9”一致。

## 2. 逐项证据

### 2.1 原厂身份（system/vendor/product build.prop）

| 字段 | PAC system | PAC vendor | PAC product | 当前设备（GSI + 旧 vendor） |
|---|---|---|---|---|
| 构建号/增量 | `PPR1.180610.011` / `251` | `ro.vendor.build.fingerprint=Qin/…:9/…/251` | `ro.product.build.fingerprint=Qin/…:9/…/251` | GSI: `Phh/…:11/RD2A.211001.002/mohan10141749`；vendor: `SPRD/…:9/…/12117` |
| Android 版本/SDK | 9 / 28 | — | — | 11 / 30（vendor security_patch 2019-03-05） |
| 构建日期 | `Fri Nov 6 13:48:52 CST 2020`（utc 1604641732） | 同左 | 同左 | vendor `Mon Mar 23 17:15:59 CST 2020` |
| 类型/标签 | user / release-keys | — | — | userdebug / test-keys |
| 型号/品牌/设备 | Qin 2 Pro / Qin / s9863a1h10_Natv (s9863a1h10) / DuoQin | 同（product.board=sp9863a_1h10, platform=sp9863a, first_api=28） | 同 | ro.product.model=Phh-Treble vanilla；ro.product.vendor.model=s9863a1h10_Natv |

system/vendor/product 三个镜像的指纹字符串完全一致（`Qin/s9863a1h10_Natv/s9863a1h10:9/PPR1.180610.011/251:user/release-keys`）；system `/system/bin`、`/system/xbin` 中无 `su`、`magisk`、`phh`、`daemonsu` 文件名。

### 2.2 镜像完整性/AVB

六个分区镜像末尾都有 64 字节 AVB footer（magic `AVBf`，big-endian u64 字段）：

| 镜像 | 文件大小 (B) | original_image_size (B) | vbmeta_offset (B) | vbmeta_size (B) |
|---|---:|---:|---:|---:|
| system.img | 4,294,967,296 | 4,227,117,056 | 4,294,090,752 | 2,624 |
| vendor.img | 419,430,400 | 412,729,344 | 419,282,944 | 2,112 |
| product.img | 104,857,600 | 103,116,800 | 104,763,392 | 2,112 |
| boot.img | 36,700,160 | 17,360,896 | 17,362,944 | 2,112 |
| recovery.img | 41,943,040 | 24,096,768 | 24,096,768 | 2,112 |
| dtbo.img | 8,388,608 | 5,933 | 8,192 | 2,112 |

`vbmeta.img` 无 AVBf footer 属正常（自身即 vbmeta）；其 sha256 与设备 `vbmeta_bak`（p35）完全一致：`bd46dd13b0472115c2a2893d4fd2af87462a940c07736608f8205f178e25072b`。PAC DTB FDT 150,337 B sha `97cdb5f3…` 与设备 DTB FDT 150,305 B sha `4584d71b…` 仅 2 处属性差异；PAC DTBO entry FDT 与设备逐字节一致（前 5,933 B）。

### 2.3 存储与分区适配（本轮实测）

- 实机：`mmcblk0` = 60,416,000 KiB（120,832,000×512 B = 61,865,984,000 B），确认 eMMC 64GB 档；`/proc/partitions` 36 个分区；p27 boot 35,840 KiB，p28 dtb 8,192 KiB，p29 dtbo 8,192 KiB，p30 system 3,072,000 KiB，p31 cache 153,600 KiB，p32 vendor 409,600 KiB，p33 product 102,400 KiB，p34 vbmeta 1,024 KiB，p35 vbmeta_bak 1,024 KiB，p36 userdata 56,467,439 KiB。
- PAC XML：除 `logo`（20 MB）和 `system`（0x1000 MB=4096 MiB）外，其余分区尺寸与实机相同；`userdata` 0xFFFFFFFF 自动填充。若工具按 XML 重分区，64 GB eMMC 容量足够容纳 4 GB system；但会改变当前分区表并可能触发整盘擦除/用户数据清空。
- 上一轮 WARN“不可整包刷”可保留为操作层警告（未验证前不要刷），但删除“因此不是原厂/只能在 NAND 使用”的推断。

## 3. 待办（进入 P2 / 恢复链前）

1. 解析 `vbmeta.img` 公钥与 chain partition 描述符，确认其与 system/vendor/product footer 链的签名关系；有工具可用时做离线 AVB 校验。
2. 找/确认版本匹配的 ResearchDownload 及 `eMMC` 模式行为：是工具按设备自动识别 eMMC，还是被 XML `FlashTypeID/ NAND_FDL` 强制 NAND？是否重写分区表？NVBackup 是否生效？（静态/文档/本机离线验证优先，不碰实机）。
3. P2 云端构建（已获用户授权使用 Windows gcloud 的 johnsmith 账号）：先核对账号/项目/区域，随后用隔离构建目录编译 Hadenix 4.4.147 @02656cbf 的首次基线；构建属于资源消耗任务，先配置最小磁盘/CPU 与日志记录。
4. 实机写入/P3 一律另行明确授权；当前只读权限不等于刷写授权。
