# NOTES-035 — E-035：SPIDEV 配置/设备树静态核对（2026-12-21）

实验 ID / 日期 / 当前 commit：E-035 / 2026-12-21 / 724638cbab45065bdb4941e472e31cc2f5aaa2e1（E-034 文档提交）。

## 主假设及可证伪条件
- 主假设（H-046）：E-034 单变量开启 `CONFIG_SPI_SPIDEV=y` 只是把基线 `drivers/spi/spidev.c` 编入内核；设备 runtime DT / 基线 DTS 不存在 spidev of_match 节点（`rohm,dh2228fv`、`lineartechnology,ltc2488`），因此 E-034 不会 probe 设备 SPI 客户端 `spi-ir`（compatible `Silead,silead_fp`），也不修复 IR/SPI 功能。
- 可证伪条件：runtime DT 或基线 DTS 出现与 spidev of_match 匹配的节点；或 `spi-ir` compatible 与 spidev 匹配；或基线已含 `Silead,silead_fp` SPI 驱动源码。任一成立即推翻。

## 输入（只读，均为既有材料）
| 输入 | 路径 | SHA-256 |
|---|---|---|
| 设备 runtime DTS | `research/evidence/2026-12-19/dev_runtime.dts` | `c2a24bb9b6de7704aca576e6509bde80b1d03fa6fe3684c6e4ac01f279c92d7d` |
| 基线 spidev.c | `qin2pro-kernel-tree/drivers/spi/spidev.c` | `766c8dc56ea0e25f1bd332b70d1f2a3f6f3161012f6f9b7e325e95c425709b64` |
| stock 12117 nm | `qin2pro-local/work/e010_cmp/stock_12117_vmlinux.nm` | `468eec660518a4925be2f99380ea66cf556d925d50241b87d077ecc621d608f2` |
| 设备 kallsyms | `qin2pro-local/logs/device/kallsyms` | `e5a5bd998a954c5364d76348422ad1ddf8c779c41ed7a8589b10e38f37ad77a7` |
| E-034 vmlinux.nm | `logs/E-034/vmlinux.nm` | `39afd67e4f0b28cac8da5ac302819084ab412de8e2a763d9e4e61048f22643cd` |

## 构造与方法
- 对照：stock 12117、设备 built-in、E-034 候选（`CONFIG_SPI_SPIDEV=y`）。
- 唯一变量：无代码/配置改动、无构建；新增只读检查脚本 `scripts/spi_spidev_static.py` 扫描 runtime DT、基线 DTS、spidev of_match、configs、stock/设备/候选 nm 的 `spidev_*` 文本符号及基线源码兼容字符串。
- 命令：`PYTHONIOENCODING=utf-8 python scripts/spi_spidev_static.py`；`python -m py_compile` 通过；输出落盘 `research/evidence/2026-12-21/e035_spidev_dts_static.txt`（104 行，5,122 B，sha256 `e1a8cc7b6b68fb83f3ba25a2de76af645c385d4126b83a37c82e3029154fd54e`）。
- 脚本：`scripts/spi_spidev_static.py`（sha256 `fc55b6f7e4cefe6c5b59350086ded340e9f69c8c347cc38a636df25cca9a633c`）。

## 实际观察（全部来自本轮脚本输出）
1. **设备 runtime DT SPI 节点**（`research/evidence/2026-12-19/dev_runtime.dts`）：
   - `soc/ap-apb/spi@70a00000` status=okay，compatible=`sprd,spi-r4p0`，无子节点；
   - `spi@70b00000` status=okay，compatible=`sprd,spi-r4p0`，子节点 `spi-ir`（reg `<0x00>`，compatible `Silead,silead_fp`，源文件约 633–638 行）；
   - `spi@70c00000`、`spi@71400000` disabled；
   - `soc/aon/spi@41800000` status 缺失，compatible=`sprd,r4p0-adi`，子节点 `pmic@0`（reg `<0x00>`，compatible `sprd,sc2721`）。
2. **spidev of_match**：基线 `drivers/spi/spidev.c:695` `spidev_dt_ids[]` 仅 `rohm,dh2228fv`、`lineartechnology,ltc2488`；`:705` probe、`:716` of_match_device、`:824` register driver、`:831` module_init；`drivers/spi/Makefile:10` `obj-$(CONFIG_SPI_SPIDEV) += spidev.o`。runtime DT 中与 spidev of_match 匹配的节点：NONE；所有 compatible 含 `spidev`（大小写不敏感）：0；基线 `arch/arm64/boot/dts` 全树包含 spidev/两个匹配 compatible 的 DTS 文件：0。
3. **config**：`qin2pro-device-4.4.147.config:1750`、`qin2pro_stock_defconfig:1750` 均 `# CONFIG_SPI_SPIDEV is not set`（`CONFIG_SPI_MASTER=y` 在 1725、`CONFIG_SPI_SPRD=y` 在 1740、`CONFIG_SPI_SPRD_ADI=y` 在 1741）；E-034 resolved.config `:1737/:1752/:1753/:1762` 为 MASTER=y/SPRD=y/SPRD_ADI=y/SPIDEV=y。
4. **文本符号对比（脚本只计 T/t/W/w）**：
   - stock 12117：14 行 / 13 个唯一名（含两个 `spidev_release`：`spi.c` @`ffffff800856e9ec` 与 `spidev` @`ffffff8008571ec0`；`spidev_get_ioc_message.part.7` @`ffffff8008572ad4`；`spidev_ioctl.part.8` @`ffffff8008572b80`；`spidev_probe` @`ffffff80085737dc`；`spidev_init` @`ffffff8008cc4d80`）。
   - 设备 built-in：14 行 / 13 个唯一名（地址均为 0），与 stock 规范化集合相等。
   - E-034 候选：15 行 / 14 个唯一名（多 `spidev_exit` @`ffffff8008d0ce24`；part 后缀为 `.part.4`/`.part.5`）。规范化集合相对 stock 仅多 `spidev_exit`，stock 的 13 个名字均在候选；未规范化名相对 stock 多 `spidev_exit`、`spidev_get_ioc_message.part.4`、`spidev_ioctl.part.5`。因此 E-034 不能称为与 stock 符号集合完全等价（多 `spidev_exit`/part 编号差异）。
5. **Silead 源核对**：基线 C/H 对 exact compatible `Silead,silead_fp` 或 `sil,silead_fp` 命中 0；仅 `drivers/power/zte_misc.c:220 bool is_silead_fp(void)` 为 fingerprint chip-ID helper，非 SPI IR 驱动。

## 结论
- **PASS（静态）**：主假设成立——E-034 的 `CONFIG_SPI_SPIDEV=y` 只把 spidev 驱动编入内核并注册其 driver/class；设备 runtime DT/基线 DTS 没有 spidev of_match 节点，`spi-ir` 的 compatible 是 `Silead,silead_fp`，不在 spidev of_match 表内，所以不会 probe `spi-ir`，不会为该设备创建 `/dev/spidev`。E-034 不修复 IR/SPI 客户端功能。
- **独立缺口**：设备实际 SPI 客户端 `spi-ir`（`Silead,silead_fp`）的 SPI 驱动在基线无源码，属于独立于 SPIDEV 配置的厂商缺失；不能靠 spidev 补丁解决。
- **遗留矛盾**：stock/设备二进制包含 13 个 `spidev_*` 唯一文本名且无 `spidev.ko`，但 stock defconfig 为 `CONFIG_SPI_SPIDEV=n`；机制仍 UNKNOWN。E-034 与 stock 也不是完全等价的符号集合（多 `spidev_exit` 和 part 编号差异）。

## 替代解释 / 局限
- 仅静态 DT/源码/符号核对；未加载/运行内核、未实测 spidev probe/传输/IRQ/IR 功能，未重封 boot，未连接/写/刷写/重启设备。
- stock 中 spidev 符号的编译来源（配置矛盾）未解；E-034 多出的 `spidev_exit` 与 part 编号差异未进行指令级对照。
- runtime NOT_TESTED；实验结果只证明 DT 绑定关系与 config/符号层面事实，不代表 spidev/IR 在实机可用或不可用的运行时验证。

## 回退 / 下一步
- 无设备/代码改动，无需回退；E-034 补丁 0011 保留为独立历史实验。
- 下一步：保持 P3 等待用户恢复链/写入窗口确认；P2 剩余 base-absent（159）中 `spi-ir`/Silead 属厂商私有缺失，需要原厂源码或进一步取证；可另案核对 E-034 多出的 `spidev_exit`/part 差异是否只是编译器内联/版本差。
