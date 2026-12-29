# Qin 2 Pro 原厂固件清单（2026-12-29）

范围：DuoQin Qin 2 Pro（s9863a1h10 / SC9863A SharkL3 / Android 9）。只列实测存在并重算过 SHA-256 的文件；大文件为私有材料，不入公库。

## 1. 两套原厂完整固件（不同构建，不可混刷）

| 版本 | 构建 | 形态 | 大小 (B) | SHA-256（本轮实测） | 文件 |
|---|---|---|---|---|---|
| 国内版 Qin2Pro_Ver1.1.8 | build 251，2020-11-06，user/release-keys | 完整 PAC（ResearchDownload 可加载） | 4,987,432,615 | `04c213ec764d1383580c6ec67bf6f872fccfa51bc6a6505c2476c799e32486d7` | `Qin2Pro_Ver1.1.8_by_Sillage.pac`（同包 7z：`Qin2Pro_Ver1.1.8_by_Sillage.7z`，1,346,695,316 B，`96474d841adcb5582c35594205ad2f313f704fd83d4a3e204fdd07f4221efe68`） |
| 国际版（Natv-user-gms） | build 12117，Android 9 | ZIP 套件（内含 PAC + ResearchDownload R23.19.3301 + SPRD USB 驱动） | ZIP 1,473,412,138；内 PAC 3,551,458,525 | ZIP `5390e2791e25ef4d6e1cdbf6ef32afb3fd196333716222fa6b02edd11abbe243`；PAC `f3ad3d4e509528deaaecf4338442a5c12d27d10ae89f6ff07b83708222b2ce36` | `q2p国际版系统.zip`（内含 `q2p/s9863a1h10_Natv-user-gms_SHARKL3_9863A_9.pac`） |

- 核对：国内 PAC 与 MANIFEST §4 登记一致；国际 ZIP 由 Pi 拷回本机后重算一致；国际 PAC 本轮在 Pi 重算一致。
- 国内 PAC 的 XML 头注释由 Sillage 整理；整包 eMMC 刷写行为本库尚未实机验证（C-026）。
- 两套构建的 system/vendor/product 不同（MANIFEST §4/§4a），不可跨版本混刷。

## 2. 国际版提取子集（只要单分区时用）

- `qin2pro-q2p-intl-rescue-files.zip`：56,615,439 B，SHA-256 `88643c4cac9967626505b2991f414f7ffd04c835cf99b453a824a53844ff9184`。
- 88 项，解压共 188,490,046 B；`q2p-intl/extracted/` 含 boot.img 36,700,160 / recovery.img 41,943,040 / dtb.img、dtbo.img 各 8,388,608 / vbmeta-sign.img 1,048,576 / persist.img 2,097,152 / product.img 1,740,984 / modem 与 DSP 镜像 / PM_sharkl3_cm4.bin / tos-sign.bin / u-boot-sign.bin / fdl2-sign.bin / userdata.img 508,196，另含 ResearchDownload 与 USBDriver。

## 3. 同目录其他文件（非原厂，仅登记）

| 文件 | 大小 (B) | SHA-256 | 性质 |
|---|---|---|---|
| Qin2Pro_FDL Only-Nicholas Patch.pac | 677,221 | `4e38a2033a7193e2bcccb4fdde6d4cded2a5cafeb1ad8277394ab393c194a84c` | 仅 FDL 补丁，非完整固件 |
| qin2pro刷安卓11_By_FatCat.zip | 76,836,712 | `f01ca9bae884afdcd6c4342407bfc0b3b387658985591c34504c2f5995869116` | 第三方 Android 11 包（非原厂） |
| Qin2Pro_Magisk22.0+Twrp3.5.0_Patch_by_Sillage.exe（在 FatCat 目录内） | 38,660,096 | — | 第三方 Magisk/TWRP 补丁（非原厂） |

## 4. 位置

- 汇总目录：`D:\Downloads\qin2pro-firmware\`（前 4 个为硬链接，不额外占空间；rescue zip 为副本）。
- 原始 Windows 位置：`D:\Downloads\` 下的同名 PAC / 7z / ZIP。
- Pi（pi@10.144.144.2）：`/home/pi/spd-tools/q2p国际版系统.zip`、`/home/pi/spd-tools/q2p-intl/q2p/s9863a1h10_Natv-user-gms_SHARKL3_9863A_9.pac`、`/home/pi/spd-tools/qin2pro/Qin2Pro_Ver1.1.8_by_Sillage.pac`。
- 项目内：`C:\Users\drq-b\dsh\qin2pro-local\rescue\qin2pro-q2p-intl-rescue-files.zip`。

## 5. 参考

- research/MANIFEST.md §4、§4a；NOTES-004、NOTES-005；C-023、C-026。
## 6. boot / recovery 提取件副本（2026-12-29）
目录：`D:\Downloads\qin2pro-firmware\boot-recovery\`（4 个文件共 157,286,400 B，SHA-256 与 MANIFEST §4/§4a 一致）。

| 文件 | 大小 (B) | SHA-256 |
|---|---|---|
| domestic-build251-boot.img | 36,700,160 | `ee2bd8c9705755655a80f3047e216863ebd2ed3cbc999146f3c887deac7973b3` |
| domestic-build251-recovery.img | 41,943,040 | `c6ab4836e699a3643b4859d4095cf5bfb305d1ce7094234aa7d97d0c88ab3c8e` |
| intl-build12117-boot.img | 36,700,160 | `97a1ca7441910e59bc72527c2b046f741c9fe223f6b4eaa4e212d475a5033b8b` |
| intl-build12117-recovery.img | 41,943,040 | `cf5b8caf3f4d51ba0dfba71e47a55b811016e97d0865110ad671c1bc8157e5a9` |
