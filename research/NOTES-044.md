# NOTES-044 — E-044：stock-config 自研内核 recovery 最小启动候选（准备完成，NOT_RUN）

- 实验 ID：E-044 / 日期：2026-12-22 / 状态：NOT_RUN（设备当前不可达，等待用户强制重启回 Android）
- 基线：Hadenix 4.4.147 @02656cbf2b9dfde4bbfc8fe584a02e25943d2144（无补丁）；使用 E-007 已构建 Image（设备原厂 config 起点、GCC 4.9、release 4.4.147）。
- 主假设（H-055）：将 E-007 stock-like 配置自研内核替换进 E-042 TWRP recovery（ramdisk/DTBO/AVB 签名不变），设备应能启动到 TWRP 并经 USB ADB 提供 shell。
- 可证伪条件：刷入 E-044 signed 后 `adb reboot recovery`，若 180 s 内仍无 Windows ADB / USB 枚举 / fastboot，且 Android 重启循环不能回到已授权 Android，则 H-055 被削弱/否证。

## 为什么用 E-007 而非 E-039
- E-043 使用 E-039 内核（baseline + 0001..0014；`CONFIG_TOUCHSCREEN_ADAPTIVE=n`、`CONFIG_TOUCHSCREEN_FTS_V2_2=y`、`CONFIG_ZTE_TOUCHSCREEN=y`、`CONFIG_SPI_SPIDEV=y`、`CONFIG_INPUT_MIR3DA_I2C=y`、`CONFIG_INPUT_STK3X3X=y` 等），进 recovery 后无 ADB/USB 枚举。
- 从 E-042 TWRP 内核（offset 2048，len 17,357,464）提取 `IKCFG_ST`@9,668,352..`IKCFG_ED`@9,692,875 的 gzip 配置：108,482 B，与 stock `/proc/config.gz`（`qin2pro-local/logs/config.txt`）完全一致（3296 项）。TWRP 内核实际使用 `CONFIG_TOUCHSCREEN_ADAPTIVE=y` + `CONFIG_TOUCHSCREEN_ADAPTIVE_VENDOR_FOCALTECH=y`，未启用 FTS_V2_2/FTS_V3。
- E-039 vs stock/TWRP 配置：only_stock 4 项、only_e039 25 项、diff 2 项（`CONFIG_SPI_SPIDEV n→y`、`CONFIG_TOUCHSCREEN_ADAPTIVE y→n`）。
- E-007 配置（`qin2pro-local/E-007/config/build-gcc49.config`，108,866 B）与 stock/TWRP diff 0 项，only_stock 2（`CONFIG_INPUT_N2DM_I2C=n`、`CONFIG_INPUT_STK8BAXX_I2C=n`），only_e007 13 项均为 n（含 `CONFIG_ZTE_TOUCHSCREEN=n`、`CONFIG_ZTE_SENSOR_COMMON=n`、`CONFIG_USB_MAC=n` 等），保持 `CONFIG_TOUCHSCREEN_ADAPTIVE=y` 与 focaltech vendor。E-007 Image 17,080,928 B sha256 `0f83a8988a330546366088abfa7d8c9c8b62d10112b38eda955259277d1a7934`。
- 结论：E-044 是更接近 TWRP 内核配置的单变量对照，用于区分“自研基线内核不能启动”与“E-039 的触摸/新增驱动导致挂起”。

## 候选镜像（已生成，未刷写）
- template：`qin2pro-local/E-042/recovery/recovery-qin2pro-e042-signed.img`（41,943,040 B，sha256 `be7c24f361370637434b79f44a4356486e5d71d6a1e0d3dc448ffc809e5e842e`）
- kernel：`qin2pro-local/E-007/artifacts/Image`（17,080,928 B，sha256 `0f83a8988a330546366088abfa7d8c9c8b62d10112b38eda955259277d1a7934`）
- 打包命令：`python qin2pro-kernel/scripts/pack_bootimg_qin_full.py --template qin2pro-local/E-042/recovery/recovery-qin2pro-e042-signed.img --kernel qin2pro-local/E-007/artifacts/Image --out qin2pro-local/E-044/recovery/recovery-qin2pro-e044-unsigned.img`，RC=0。
- 打包结果：ramdisk_off 17,360,896→17,084,416；dtbo_off 31,270,912→30,994,432；new_end 31,000,576；ramdisk sha256 `aa93ef94d0d2f522b8faafb9203513068366c7e7ded3672c7eac83f8b1bc3b4a`、recovery_dtbo sha256 `67523e7baa3a6f5a1ccacb52f8844c3c339fd46d83b37909a28ddad19fb155af` 均保留；header_id `d468f036e2e8d33ec42be7ab03d9e5ea20b907b8000000000000000000000000`。
- 签名：`avbtool.py add_hash_footer --partition_size 41943040 --partition_name recovery --algorithm SHA256_RSA4096 --key qin2pro-local/keys/sign.pem --rollback_index 0 --flags 0 --salt 792b4a012f9b1a7f2b94791ee5cfbacf36eb26c65cd69bb9eb8df7a04ca05164 --internal_release_string 'avbtool 1.1.0'`，RC=0；`verify_image` RC=0（vbmeta footer + recovery 31,000,576 B sha256 校验通过）。
- 最终产物：`qin2pro-local/E-044/recovery/recovery-qin2pro-e044-signed.img`，41,943,040 B，sha256 `01b96b32a93f9a73b14d72d1236ff84eedd8123442c83f3b3f8ba35991387750`。
- 流水线自校验：用同一 `pack_bootimg_qin_full.py` 将 E-042 TWRP 内核重新打包回 E-042 signed template，得到 unsigned sha256 `86158632a1881ed8eccb5b388b5d703b643aaa3693fb9c90b6fc004dd35b4400`，与 `qin2pro-local/E-042/recovery/recovery-qin2pro-e042-unsigned.img` 逐字节相同；再用同一 `avbtool.py` 同密钥/同 salt 重签，得到 sha256 `be7c24f361370637434b79f44a4356486e5d71d6a1e0d3dc448ffc809e5e842e`，与 E-042 signed 逐字节相同（`cmp` 均 IDENTICAL）。证明打包/签名命令可复现且未引入格式偏移错误。
- 证据：`research/evidence/2026-12-22/e044_prep.txt`（sha256 `2989648dd49ccf690faed2f84acd0f3efe9d0c8f7131729626d14f15075c1f79`）；私有日志 `qin2pro-local/E-044/logs/{pack,verify,sign}.log`、`qin2pro-local/E-044/check/{repack,resign}.log`。

## 操作步骤（待设备恢复后执行）
1. 用户长按电源键约 10 秒强制重启，确认 Windows `adb devices -l` 出现 Android 设备。
2. 若设备仍停留在不可达状态，先保持不刷写；确认设备能进入 Android 后再继续。
3. Android ADB 在线后，先只读核对 boot/vbmeta/recovery 分区哈希（确认 boot 未受影响、当前 recovery 仍为 E-043）。
4. 方案 B 同私钥重签规则：直接 `adb reboot bootloader` → `fastboot flash recovery qin2pro-local/E-044/recovery/recovery-qin2pro-e044-signed.img` → `fastboot reboot`，等待 Android 启动后再 `adb reboot recovery`；不重刷 vbmeta、不写 boot。
5. 若 E-044 能进 TWRP 自动 ADB，则完成 P3 自研内核最小启动里程碑；若仍无 ADB，先强制重启回 Android，再重刷 E-042 signed recovery 恢复 TWRP 可达性，并将失败归因转向 E-007 内核本身/打包字段，而非触摸驱动。

## 结论：NOT_RUN
- 当前未刷写 E-044、未重启设备、未取得运行时证据；H-055 尚未验证。
- 设备当前仍处于 E-043 recovery 不可达状态（Windows `adb devices -l` 为空）。
