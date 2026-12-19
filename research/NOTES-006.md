# NOTES-006 — E-006：AVB 链内公钥核对与 ResearchDownload R23.19.3301 配置/二进制静态分析（2026-12-19）

```text
实验 ID / 日期 / 当前 commit: E-006 / 2026-12-19 / 基于 main 87971db；本轮新增 scripts/avb_chain_check.py，修改 scripts/avb_inspect.py（chain descriptor 增加原始 public_key），本文件随文档提交
主假设及可证伪条件: H-016 — 用户听说的“IMEI 无法识别”bug 由整包刷写/重分区时 NV/IMEI 未备份/未恢复导致；若工具实际忽略 Repartition=1、或可靠备份/恢复 IMEI、或 use=0 不导致擦除，则该因果解释被削弱/否定。AVB 侧面：若 11 个 chain descriptor 公钥与子镜像内嵌公钥不一致，或 full-chain 全通过却仍报告 hash 失败，则相关判断被证伪。
对照组及已知状态: 静态对照：q2p 国际版 build 12117（E-005，与设备 vendor 层、dtb/dtbo/vbmeta/l_modem 一致）与国内 PAC build 251（E-004）；设备只读备份作为 l_modem 第三份对照。未使用实机在线状态（用户已拔 USB；Pi 上 adb 仅剩 10.144.144.7:5555 PLK110）。
唯一因果变量 / 其余组件是否哈希相同: 不适用（纯静态只读分析；未构建、未运行 ResearchDownload、未写实机、未重启）。
原厂/实验镜像 SHA-256 与大小: q2p 国际版 ZIP 1,473,412,138 B `5390e2791e25ef4d6e1cdbf6ef32afb3fd196333716222fa6b02edd11abbe243`；包内 ResearchDownload.ini 22,619 B `74223bff3b6531d651d59a67530337100ed6d518bc5f2b32b3f99a6cfe7103a5`（CRC32 0x5f5f8636，与 ZIP 条目字节相同）；ResearchDownload.exe 1,847,808 B `c324325e72c36178995ddc08109a914b2b842912f3d4a7db949eb52df304fe39`；BMAFrame9.dll 314,368 B `64bbb87baf384d42a3b5243a9a675cac7400f64538ecb37c7a57cd07c4b88843`；BMPlatform9.dll 306,688 B `5dfafe8d7bf6707fd6c08a3d25ef3252c404298a4d822b9f83569832169ffb85`；国际版 XML `s9863a1h10.xml` `2ed2592a13b62e81bfed6e52fa0c42e6727057df01a5a380350345477bf1359f`；国内 XML `Qin2Pro_Ver1.1.8.xml` `2bd0d675b37b3b651b97ac1b58d7096d433ddad019629b3190fa4d15d273c508`；顶层 vbmeta 1,048,576 B `bd46dd13b0472115c2a2893d4fd2af87462a940c07736608f8205f178e25072b`。
构建环境、命令、退出码: 未构建。Pi 10.144.144.2 Python3 + `/tmp/avbtool.py`（AOSP main avbtool，207,502 B，未入库）；链公钥比对用 `/tmp/avbcheck/avb_chain_check.py`（`--vbmeta <staging>/vbmeta.img --chain-dir <staging> --json <out>`）；full-chain 用 `python3 /tmp/avbtool.py verify_image --image <staging>/vbmeta.img --follow_chain_partitions`（staging 下按分区名建 `.img` 符号链接），日志见下；静态证据由 `/tmp/gen_e006_evidence.py` 只读生成（Python 解 GBK INI、输出 XML 摘录、扫描 PE 的 ASCII/UTF-16LE 字符串并解析 PE machine）。ResearchDownload 的 PE 均未执行（objdump 未使用）。
操作与真实设备身份/分区（脱敏）: 仅读取 Pi 上 ZIP、解包 XML、INI、PE 文件、AVB staging 符号链接与设备只读备份；未向设备发送任何写入/重启/快照命令；无 adb 在线依赖。未输出 IMEI/MAC/序列号。
预期结果: (1) 若顶层 vbmeta 与 11 个 chain 分区组成完整链，则 descriptor.public_key 与各子镜像内嵌公钥应逐字节一致，且 `--follow_chain_partitions` 应验证所有分区无错误；(2) 若包内工具配置与 XML 存在重分区且 IMEI 未备份，静态应能看到 Repartition/EraseAll/NVBackup/IMEI 相关键与警告字串，且能与 IMEI 丢失风险对应。
实际观察与完整日志链接: 见 §1–§4；证据文件位于 research/evidence/2026-12-19/：avb_chain_intl.json、avb_chain_domestic.json、chain_intl_verify.log、chain_domestic_verify.log、chain_domestic_remaining_verify.log、rd_ini_excerpt.txt、rd_xml_excerpt.txt、rd_static_strings.txt；原始二进制与 staging 在 Pi `/home/pi/spd-tools/q2p-intl/`、`/home/pi/spd-tools/qin2pro/`（私有，不入库）。
结论: INCONCLUSIVE（AVB 链内公钥关系 PASS：两包 11/11 key_match=true；但完整链在 l_modem digest mismatch 处 FAIL（C-030），且 OEM 根未锚定；ResearchDownload 的配置/字串证实 Repartition=1 与 IMEI use=0 的风险组合存在，IMEI 丢失因果仍未运行验证 ⇒ H-016 OPEN；eMMC 运行行为 UNKNOWN）。
替代解释 / 局限: `avbtool --follow_chain_partitions` 不比较子公钥与父 descriptor 公钥，只递归用子镜像内嵌公钥验证（本仓库脚本才做字节比较）；子镜像 header rollback_index_location=0 是 chain 语义，不等于 descriptor 的 1..11 不一致；l_modem mismatch 在三处共有，不能单独归因篡改；INI 的 Repartition=1 是保存的配置状态，工具启动/界面是否自动读取、是否在相同尺寸分区上也执行重分区，均未证实；静态字串不等于反汇编调用路径，SecBinPack9/SecBinPack9D/PortHoundd 等未能解读；未运行 Windows 工具、未实机测试。
回退结果: 不适用（无设备写操作、无重启、无配置改动）
下一步: 1) 继续禁止整包/分区写入，恢复链与 IMEI/NV 备份恢复未验证；2) 若需闭合 IMEI 风险，优先做离线/文档级调用点核验或可牺牲测试机实验（当前无）；3) P2 云构建按授权用 johnsmith gcloud 账号、隔离目录推进；4) 审计方核对 AVB 链结论与 ResearchDownload.ini/字符串证据是否足够，见 AUDIT.md。
```

## 1. AVB 链：方法、结果与失败点

- 顶层 `vbmeta`（两包相同，sha `bd46dd13…`，14,336 B，SHA256_RSA4096）公钥 sha256 为 `7728e30f50bfa5cea165f473175a08803f6a8346642b5aa10913e9d9e6defef6`，rollback_index=0、location=0；11 个 chain descriptors 在两包中名称、rollback_index_location、公钥均相同：boot(1)/recovery(2)/system(3)/vendor(4)/l_modem(5)/l_ldsp(6)/l_gdsp(7)/pm_sys(8)/dtbo(9)/product(10)/dtb(11)。
- 之前只对 vbmeta 做了签名结构自校验；`avbtool --follow_chain_partitions` 实际行为是：对 chain descriptor 打印 `Chained but ROLLBACK_SLOT (...) and KEY (...) not specified` 后，按镜像文件名递归验证子镜像，**使用子镜像内嵌公钥**，并不逐字节比较父 descriptor 公钥。因此新增 `scripts/avb_chain_check.py` 补足比较。
- 公钥比较（两包均 11/11 `key_match=true`）：
  - boot/dtbo/dtb descriptor key sha256 `eb0619c347731386b26d1a116a5705a437e3268d840d892d7fa83400ea89466f`；
  - system `754a54e3a8f4e8cc339cf7c55c708f9ae30bf3ee54e00bd7e935bda104ecdd6b`；vendor `db43fce3407465af0dee506d2318108d636a756d00cae1e0be9b725b58784c78`；
  - product `31d44f8f7baf629fcc00bfc7f9fceea1fbdfc7fe6139e5c418efe2fe0690ab68`；recovery `54b4e2a6902dddd7e128dab52127f4c34bd178c33ac66f2f61dca54cbf7e199d`；
  - l_modem/l_ldsp/l_gdsp/pm_sys `c1694a13baf4185f6dbc522c15393dffa23de9f1276ac1d7a0d42addcd5cc60f`。
- 说明：子镜像 vbmeta 头的 `rollback_index_location` 均显示 0、`rollback_index` 为 0；chain 分区的位置由顶层 chain descriptor 的 rollback_index_location 指定（1..11），两者的差异不是验证失败。
- `--follow_chain_partitions`（avbtool）：两包均通过 vbmeta、boot（hash 17,360,896 B）、system（sha1 hashtree：intl 3,096,010,752 B / domestic 4,227,117,056 B）、vendor（412,729,344 B）、product（103,116,800 B）、dtbo（5,933 B）、recovery（intl 25,376,768 B / domestic 24,096,768 B）；随后在 `l_modem` 报 `sha256 digest of l_modem.img does not match digest in descriptor` 并退出（日志 `chain_intl_verify.log` / `chain_domestic_verify.log`）。
- 剩余分区：国际版 l_ldsp/l_gdsp/pm_sys/dtb 在 E-005 已分别 verify_image 通过；国内版剩余 `chain_domestic_remaining_verify.log` 记录 l_ldsp 3,145,728 B、l_gdsp 5,242,880 B、pm_sys 149,180 B、dtb 153,600 B 全通过（RC=0）。
- l_modem 已知 mismatch（C-030）：三处 footer original_image_size=20,431,200、vbmeta_offset=20,434,944、vbmeta_size=2,112、descriptor image_size=14,156,208 (0xD801B0)。国际版与设备备份字节相同：expected digest `550b17cde698b9b3b85322c5cf7154c05e473803ce6ba12bcf11f3539961925f`、salt `2c3755d77447b976fd2e77149d27db1593ce2c9e78a51937db7fbcc1847260a8`，computed `e66012eb446667f7fe9a6986781c75624266fd2210e7ddc2c62189d2e5f337fc`（salt+前 14,156,208 B）；国内版 expected `88ad1b7efe1d05b39c108a9ad3fa5e0cd5e60a76219706262b34e49ceb2efb7c`、salt `06685fd8bc4cc6d5fb3fe8d727592d03b675d04dcf4153582cdf638d9bffb048`，computed `a9e01258f08416ad3c8b42e689e2af2d740883a67126b77c77983447d21878b3`。尝试无 salt、salted 全长/偏移等组合均不匹配；原因是 UNKNOWN。
- 根锚定：顶层公钥 `7728e30f…` 只与两包 vbmeta 内嵌值相同，未锚定到已知 OEM 根公钥；因此“包内签名/链内公钥自洽”≠“DuoQin 官方发行来源已证明”。

## 2. ResearchDownload.ini：ZIP 原始文件、保存的重分区状态与 NV 设置

- 证据 `rd_ini_excerpt.txt`：源为上传 ZIP 条目 `q2p/ResearchDownload_R23.19.3301/ResearchDownload.ini`，CRC32 `0x5f5f8636` 与本机解出文件相同，字节完全一致；GBK 解码；大小 22,619 B，sha `74223bff3b6531d651d59a67530337100ed6d518bc5f2b32b3f99a6cfe7103a5`。
- `[Selection]` L1–L2：`SelectProduct=PAC_s9863a1h10`；`[Options]` L4–L15：`Repartition=1`、`Reset=1`、`FlashPageType=0`、`EraseAll=0`、`KeepCharge=0`、`PowerOff=0`、`DDRCheck=0`、`SelfRefresh=0`、`ReadChipUID=0`、`CheckMatch=0`、`UartDownload=0`。
- `[NV]` L37–L42：`SaveToLocalFlag=0`（注释称保存到工具目录 NVBackup）；`FileNameWithSN=1`（注释 0=IMEI，1=SN）。`[GUI]` L65–L66 给出中文警告模板（擦除所有闪存会同时清除校准/IMEI；未选择备份 IMEI 时 IMEI 将被擦除并需重写）。`[Download_Packet]` L126–L130：`packet=D:\q2p\s9863a1h10_Natv-user-gms_SHARKL3_9863A_9.pac`。
- 静态解释（待运行验证）：该 INI 是出货包内的保存状态，不是通用默认模板；若工具按此 INI 恢复界面，则重分区选项为开启、EraseAll 为关闭。仅有配置不能证明点击 Start 就会重分区，也不能证明不备份 IMEI 时一定擦除。

## 3. PAC XML 两包对照（NV/IMEI/备份文件/分区）

- 证据 `rd_xml_excerpt.txt`：
  - 国际版 XML（sha `2ed2592a…`，752 行）：L15–L17 `<FlashTypeID>1`（注释 0=Nor，1=Nand）；L20 `<NVBackup backup="1">`；L28–L31 `NVItem name="IMEI"` 中 `ID=0xFFFFFFFF`、`BackupFlag use="0"`；L21–L26 `Calibration` 的 `BackupFlag use="1"`；方案中 `NV_LTE`（L367，backup=1，CheckCali=GSM,WCDMA,LTE）、`ProdNV`（L379，backup=1）、`PhaseCheck`（L391，backup=1）；L356–L366 FDL2 Type=NAND_FDL、描述为 `Second nand flash download image file`。
  - 国内版 XML（sha `2bd0d675…`，718 行）：L16–L18 FlashTypeID=1；L22 NVBackup backup=1；L30–L33 IMEI use=0；L333/L345/L357 对应 NV_LTE/ProdNV/PhaseCheck backup=1；L322–L331 FDL2 Type=NAND_FDL、描述 `Second nand flash download image file`。
  - 分区差异（MiB）：国际版 L312 logo=3、L313 fbootlogo=3、L330 system=3000、L336 userdata=0xFFFFFFFF，与设备 `device_sizes.txt` 一致；国内版 L278 logo=20、L279 fbootlogo=3、L296 system=0x1000（4096）、L302 userdata=0xFFFFFFFF，其中 system/logo 大于设备现网（system 3,145,728,000 B、logo 3,145,728 B）。
- 解释：两包的 NVBackup 均为 backup=1，但 IMEI 项 use=0、校准项 use=1；国际版含工具/INI 与其 XML 匹配设备现网分区，国内 PAC 仅 `.pac` 文件（`/home/pi/spd-tools/qin2pro/` 内未见工具/INI），其 XML 的分区尺寸与设备不同。不要把国内 PAC 的重分区需求与国际版工具 INI 混为一谈。

## 4. 二进制静态字串（PE32 x86，未执行/未反汇编）

- 证据 `rd_static_strings.txt`：三个目标均为 PE32（machine `0x014c`，x86）；未运行任何 Windows 工具，未用 objdump/gdb 反汇编；仅 Python 提取 ASCII/UTF-16LE 字串（每文件最多 80 个去重匹配，实际均未超限）。
- ResearchDownload.exe（sha `c324325e…`）关键字串及文件偏移：
  - `0x000c3c88` UTF-16LE：`You have not selected to backup IMEI item,IMEI will be erased and need to be rewritten,If continue?`
  - `0x000c3d78`：`You have selected [Erase All Flash], this will clear all data stored in the flash including calibration.IMEI will be erased too and need to be rewritten,If continue?`
  - `0x000c7c68`：`Selected repartition,but not any NV item to backup;`；`0x000c7cd8`：`Selected repartition,but not select all files to download;`；`0x000c7bf8`：`Selected backup nv items,but not input the NV file;`
  - `0x000c9138`：`Repartition`；`0x000c2868`：`EraseAll`；`0x000c5e30`：`REPARTITION`；`0x001c04ec`：`EMMC `；`0x000c6c68`：`%s flash=NAND`；`0x000c2808`：`NAND_FDL`；`0x000c5f1c`：`ReadNandBlockInfo`；`0x000c3c6c`：`EraseIMEIMsg`；`0x00104d48`：`Backup IMEI`；`0x00104d60`：`BackupPath`；`0x00104d78`：`SaveToLocalFlag`。
- BMAFrame9.dll（sha `64bbb87b…`）：UTF-16LE XML 标签字串 `BackupFlag`（0x361d0）、`NVItem`（0x36200）、`backup`（0x36210）、`NVBackup`（0x36220）、`FlashTypeID`（0x3631c）。
- BMPlatform9.dll（sha `5dfafe8d…`）：UTF-16LE `Repartition`（0x31014）、`ReadFlashType`（0x3102c）、`ReadNandBlockInfo`（0x312f0）、`ExecNandInit`（0x314e4）、`NAND_FDL`（0x31834）、`ForceRepartitionByID`（0x31c18）、`RepartitionByID`（0x31c44）、`ForceRepartition`（0x31c64）、`EraseFlashByID`（0x31c88）、`EraseFlash2`（0x31ca8）、`EraseFlash`（0x31d24）、`CheckEmmcPartition`（0x33d74）。
- 局限：SecBinPack9.dll / SecBinPack9D.dll / PortHoundd.dll 等可读字串很少（加壳/压缩/加密），本实验未解码；XML 标签与警告字串说明二进制中存在相应处理与提示，但未证明调用条件。

## 5. 结论、置信状态与不推断事项

- AVB：两包顶层签名结构有效；11/11 chain 公钥与子镜像内嵌公钥字节一致（C-032）；但完整链在 l_modem hash 检查失败（C-030），且无外部 OEM 根锚定；因此 C-031 从“未做链路”改为“链路公钥关系 PASS、完整链 FAIL/INCONCLUSIVE、OEM 根 UNKNOWN”。不得把链内自洽写成官方来源证明。
- ResearchDownload / IMEI：静态证据显示（a）包内 INI 保存 Repartition=1、EraseAll=0、NV SaveToLocalFlag=0；（b）两包 XML 的 IMEI BackupFlag use=0，而校准项多项 use=1；（c）exe 明确警告“未选择备份 IMEI 则 IMEI 会被擦除需重写”。这与 H-016 的“整包/重分区导致 IMEI 未备份而被擦除”方向一致，构成需认真对待的风险（C-033），但缺少运行时/调用点证据，不能断言该包在任何操作下必然擦除 IMEI，也不能把用户听说的 bug 归因于此。
- eMMC：XML 的 FlashTypeID=1/NAND_FDL 是旧命名；exe/BMPlatform9.dll 含 `EMMC`、`CheckEmmcPartition`、`ForceRepartition*` 等 eMMC 代码/字串，E-004 的 FDL2 也含 eMMC GPT/RPMB 字串。因此不能仅凭 NAND 标签断言不支持 eMMC；实际 eMMC 写入/重分区/救砖行为仍未验证（H-013、C-025/C-026）。
- 国内 PAC 的 system=4096 MiB、logo=20 MiB 大于设备现网成 3000 MiB/3 MiB；整包安装必然涉及分区布局变化（重分区或替代流程），在恢复链验证之前不得写入。

## 6. 审计与下一步

- 请审计方重点核对：本实验对 AVB 链公钥关系与 l_modem 失败的表述是否有过度/遗漏；ResearchDownload.ini 的 Repartition=1 是否能由运行行为或公开文档佐证；`BackupFlag use=0` 和 `SaveToLocalFlag=0` 的精确语义；FDL2/FDL1 对 eMMC 的支持结论是否可进一步由静态反汇编确定。
- 下一步不写实机；若要闭合 IMEI 风险，优先寻找官方 ResearchDownload 文档/源码或可牺牲设备受控实验；P2 用 johnsmith gcloud 账号做隔离云构建；继续 P0 的恢复链/冷启动日志缺口研究。
