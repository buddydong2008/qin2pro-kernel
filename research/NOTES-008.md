# NOTES-008.md — E-008：Qin 2 Pro 板级 DTS/DTBO 重建、FTS V3 配置构建与 boot.img 静态封装

> 实验 ID：E-008 ｜ 日期：2026-12-19 ｜ 项目基线 commit：`70f60ff30f328144025656887207b711cf4a3d77`（E-007；E-008 改动随后续提交入库） ｜ 阶段：P2 构建/静态（非启动）

## 元数据（按 AGENTS.md §4 模板）
- **主假设及可证伪条件**：
  - H-017：设备 base DTB 与 DTBO overlay 可由 Hadenix 4.4.147 树经 Qin 板级覆盖精确重建。证伪条件：与设备 FDT 语义差分出现任何 real diff 或节点/属性缺失。
  - H-018：Qin bringup defconfig（ZTE_TOUCHSCREEN + FTS_V3 + firmware_default，关闭 adaptive）可编译出与设备 V3 符号一致的触摸实现。证伪条件：构建失败、V3-only 符号缺失或 adaptive 符号被编入。
  - H-011（部分）：最小适配后可生成与 stock 版图一致的 unsigned boot.img 静态封装。证伪条件：header 除 kernel_size 外有变化、载荷哈希不符或尺寸不符。
  - **本轮不主张**：自编内核可启动、触摸可工作、音频可工作、镜像可被 stock AVB 验证。
- **对照组及已知状态**：设备只读提取的 `dev_dtb.fdt`（150,305 B，sha256 `4584d71bed4dad1c89f70cc017eb61620b8e00247fc5f6f0a7536e69bfccafca`）、`dev_dtbo.fdt`（5,869 B，sha256 `3560bb2b2db030ad36d77d4d469b6ca65d0e8b3815877539bc8596de0ec95c39`）；stock 国内 PAC `extracted/boot.img`（36,700,160 B，sha256 `ee2bd8c9705755655a80f3047e216863ebd2ed3cbc999146f3c887deac7973b3`）；E-007 的 stock-config 构建（Image `0f83a898…`）。
- **唯一因果变量 / 其余组件**：本实验为静态对照，非实机 A/B 启动。DTS/DTBO 对照仅改变板级 DTS/overlay 源（设备原厂 FDT 为对照）；构建对照在 stock config 上仅改触摸相关配置块并以独立 `build-bringup` 输出；boot.img 封装仅替换 kernel 载荷并更新 `kernel_size`，其余 header 字段保留 stock 模板（stock id 保留，见 §3 异常）。
- **构建环境、命令、退出码**：云端 los-b1（Ubuntu 22.04 x86_64，8 vCPU，31 GiB；用户授权的 johnsmith gcloud 账号/项目 cloud-engine-4999，经 `cloud-idle/project-build.sh --project qin2pro`）；源 Hadenix 4.4.147 @`02656cbf2b9dfde4bbfc8fe584a02e25943d2144`；LineageOS AOSP GCC 4.9（commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc`，版本串 `gcc version 4.9.x 20150123 (prerelease) (GCC)`）；`GNU Make 4.3`、`nproc=8`。
  - DTB：`make O=$PROJECT_OUT/build-gcc49 -j8 ARCH=arm64 CROSS_COMPILE=$TC LOCALVERSION= sprd/sp9863a-1h10-qin2pro-native.dtb` → 生成 `qin_native.dtb`。
  - DTBO：`cpp -nostdinc -Iarch/arm64/boot/dts -Iarch/arm64/boot/dts/include -Idrivers/of/testcase-data -undef -D__DTS__ -x assembler-with-cpp -o /tmp/pre.dts arch/arm64/boot/dts/sprd/sp9863a-1h10-qin2pro-overlay.dts`，再 `dtc -q -I dts -O dtb -b 0 -@ -i arch/arm64/boot/dts/sprd -o $PROJECT_OUT/E-008/qin_overlay.dtbo /tmp/pre.dts`；`fdtoverlay -i qin_native.dtb -o qin_merged.dtb qin_overlay.dtbo` → `FDTOVERLAY_OK`。
  - 内核：`make O=$BD ARCH=arm64 CROSS_COMPILE=$TC LOCALVERSION= qin2pro_bringup_defconfig`；`olddefconfig`；`make O=$BD ARCH=arm64 CROSS_COMPILE=$TC LOCALVERSION= -j8 Image modules` → 增量复测 `MAKE_IMAGE_MODULES_RC=0`，日志 0 warning/0 error；`make ... Image.gz` → `MAKE_IMAGEGZ_RC=0`。
  - 说明：首次 `make Image` 不生成 `Image.gz`，需单独 `make Image.gz`；早期构建脚本在 `set -o pipefail` 下对 `gcc --version | head -1` 触发 SIGPIPE rc=141（已改为只对 make 段开 pipefail）。
- **操作与真实设备身份/分区**：**无实机操作**；未连接/写入/重启设备，未刷写任何分区。所有设备数据来自既有只读副本（`qin2pro-local`）。
- **原厂/实验镜像 SHA-256 与大小**：
  - `qin_native.dtb` 150,305 B `570e2add5cb3804ad09cbd3b8711e6b2f0a2b54d6d299b9361c66a0e556bb2d0`
  - `qin_overlay.dtbo` 5,869 B `6704c44d8025a902cc114d7b71b8a5933a05dfd1ed811f0cdab7e470d97b0ca2`
  - `qin_merged.dtb` 153,901 B `7a82b573c0108436ffae79bb23dcc2beeedc3a28199cad30adff1f0736308334`
  - `Image` 17,287,520 B `04d688911968b8d242e6eeda06e4d5dcf02f0d2142e6f70be8ddf747c9026b74`
  - `Image.gz` 6,991,795 B `ca31058ffd8ccb0a2167799a81974afccf9e8a646403830649b98f9c2e63a5a0`
  - `drivers/leds/leds-sprd-bltc-rgb.ko` 266,240 B `f8b81dcde9460785a30d1ceb09cfa18944166f61d68cbdcdd6040307987e1b6b`
  - `drivers/soc/sprd/sprd_vibrator.ko` 234,168 B `4ff29dc76fec491e04494a91ecca0bcd929d30aadb3076f771dc9467cc6918e8`
  - `boot-qin2pro-e008-unsigned.img` 36,700,160 B `20a3b350aaf89cdcf347daff6c9e01dac3c6e7e0a876201a36b7350a07c62d3c`
- **预期结果**：(1) base DTB/DTBO 语义差分 0 real diff；(2) bringup 配置构建成功、0 warning，产出的 vmlinux 含设备 V3-only 符号且无 `ats_probe`；(3) boot img 大小同模板、header 仅 kernel_size 字节变化、载荷哈希一致、尾部无 AVB footer。
- **实际观察与完整日志链接**：见下 §1–§3；完整日志在 `logs/E-008/`，证据在 `research/evidence/2026-12-19/e008_*`，补丁在 `kernel/patches/0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch`。
- **结论**：**PASS（仅构建/静态层面）**。P3 启动、触摸 probe/IRQ/坐标、音频、AVB 签名验证均为 NOT_TESTED。
- **替代解释 / 局限**：
  - DTB 语义差分对 phandle 数值重编号视为等价（按节点路径映射）；`skipped` 的顶层元数据/符号节点不参与比较。
  - runtime merged FDT 与 `qin_merged.dtb` 存在 bootloader/动态差异（§1），不能据此判 base DTS 错误，也不能反过来说 runtime 全部由静态 DT 决定。
  - boot.img 保留 stock header id（其算法未知），无 AVB footer ⇒ 未签名，不能用 stock vbmeta 验证；bootloader 是否接受 unsigned/是否强制 AVB 未验证（设备 bootloader unlocked/orange，但未实机测试）。
  - 未做逐字节可复现（Image 含 UTS_VERSION/用户/主机/时间）；需固定 `KBUILD_BUILD_TIMESTAMP/USER/HOST`。
- **回退结果**：未涉及实机写入，无需设备回退。源码改动可由补丁反向应用或回退 E-008 提交；实验输出在 VM `$PROJECT_OUT/E-008` 与本地 `qin2pro-local/E-008/`，未覆盖原厂原件。
- **下一步**：提交 E-008 证据与文档并推送；审计方核对 DTS 值来源、V3 判定与 boot img 静态封装；随后（仍需独立授权/恢复链确认）设计 P3 最小启动，P4 前补齐 aw87339 与触摸运行时验证。

## 1. 板级 DTS/DTBO 重建
- 不在 Hadenix 原 `sp9863a-1h10-native.dts`/`sp9863a-1h10-overlay.dts` 上直接改设备参数后沿用其名字；新增独立板级源：`device/dts/sp9863a-1h10-qin2pro-native.dts`（23,308 B，sha256 `cb3f07c6a6e446f0dfdfc2a8aac50235c004b39a75090947badbcea83505d525`）与 `device/dts/sp9863a-1h10-qin2pro-overlay.dts`（4,243 B，sha256 `aebe9fe4ccfc247c7854bcfba5121e0be0117173b8f0390b196e5f6b9a740624`），`arch/arm64/boot/dts/sprd/Makefile` 增加 `sp9863a-1h10-qin2pro-native.dtb` 与 `sp9863a-1h10-qin2pro-overlay.dtbo` 目标。
- **PWM 节点修正**：设备 base DT 只有一个 okay 的 `/soc/aon/pwm@40260000`，`__symbols__/pwms` 指向它；Hadenix `sharkl3.dtsi` 的 `pwms: pwm@40260020` 与设备不符。patch 将 `sharkl3.dtsi` 的 `pwms` 改为 `pwm@40260000`、reg `0x40260000`（使 `&pwms` 与 overlay 的 `pwm-backlight` 引用设备正确实例）。
- **Native 覆盖**（全部取自设备 `dev_dtb.dts`/`dev_dtb.fdt`，不取自 Hadenix）：
  - `/battery` 23 项参数（adapt 支持/功能、充放电电流、终止电压、RINT/CNOM、温度表、OCV 表、`battery-id-gpio=<&ap_gpio 17 0>`、weike 表等）；
  - `/lcds/lcd67191@67191` 576×1440 时序/porch、10 B init-data、`power-on/off-sequence`（0x83 起始）、完整 sleep-in，并 `/delete-node/ oled-backlight`；
  - 备用屏 `/lcds/lcd98814@98814` 的尺寸/时序/init-data/oled-backlight 等差异也按设备值覆盖（设备未用，但消除残余 diff）；
  - `sensor_main2@6C` 的 `dvdd-gpios=<&ap_gpio 62 0>`；`ams_tcs3430@39`、`flash-ic@63` 标为 disabled；
  - `spi1` 的 `dmas=<&ap_dma 13 &ap_dma 14>`；`csi2` `interrupts=<0 156 4 0 157 4>`；`sound@0` 的 spk-ext-pa-info/gpio/names、widgets、routing；`sprd-headset` jack-type=1、6 项 GPIO（增加 `ap_gpio 85 1`）、debounce 250、6 个 gpio-names。
- **Overlay 重建**（对应设备 `dev_dtbo.dts`）：`spi-ir` Silead 指纹（disabled 的 `fingerprint@0` 保留）、4 键 gpio-keys（volumedown ap_gpio 76、volumeup ap_gpio 124、voice ap_eic 15、power pmic_eic 1）、`aw3641@0`（sprd,flash-wd3124da、ap_gpio 72/73）、`sprd_backlight`（247 levels）、`&i2c3` focaltech-touchscreen@38（`focaltech,fts`、display-coords 576×1440、reset 145/irq 144、max-touch 10）、`&i2c4` fan54015_chg、`&i2c5` `aw87339@59`/`aw87339_receiver@58`（reset ap_gpio 9/33）、`&ddr_dfs` 场景+频率（933/311/233/400/622/933）、`&spi1` 及 `spi-ir`（Silead,silead_fp、en_gpio ap_gpio 7、0x124f800）。
- **语义差分（`scripts/dts_diff.py`，忽略 phandle 数值重编号）**：
  - `dev_dtb.fdt` vs `qin_native.dtb`：nodes 653/653、phandles 467/467、common 653、props_compared 3421、**real_diffs=0**、phandle_only_diffs=4（证据 `e008_dts_native_semantic_diff.txt`）；
  - `dev_dtbo.fdt` vs `qin_overlay.dtbo`：nodes 32/32、phandles 5/5、common 32、props_compared 84、**real_diffs=0**（`e008_dts_overlay_semantic_diff.txt`）；
  - **runtime FDT vs qin_merged.dtb**：nodes 674 vs 668、only_A 为 `/scproc@f000` 下 7 个动态子节点（cpcmdline/deltanv/fixnv/gdsp/ldsp/modem/runnv）、only_B 为 `/reserved-memory/iq-mem@98100000`、real_diffs=10，全部归因于 bootloader 动态填充：`/chosen` bootargs + initrd-start/end；`/memory@80000000` reg（runtime `0x7ffc0000` vs DTB `0x80000000`，少 256KB）；`/scproc@f000` 的 #address-cells/#size-cells/ranges/reg/sprd,iram-data/iram-dsize（`e008_dts_merged_runtime_semantic_diff.txt`，已脱敏 serialno）。
- 结论：静态 base/overlay 与设备原厂 DT 语义一致；运行时差异为 bootloader 动态数据，不是 Qin 板级源残留差异。

## 2. FTS V3 触摸配置与带触摸内核构建
- 判定依据：设备 kallsyms 含 V3-only 符号 `fts_crc16_calc_host`（V2_2 0 次/V3 3 次）及 `fts_ft8006p_get_hlic_ver`/`_upgrade_mode`/`_param_upgrade`/`_upgrade`/`_lic_upgrade`（V2_2 0 次/V3 有），且设备无 `ats_*`；设备 config 中的 ADAPTIVE 键与运行时 fts_ts 矛盾 ⇒ 以 kallsyms+RUNTIME DT 为准。
- 新配置 `kernel/configs/qin2pro_bringup_defconfig`（由 stock config 复制，仅触摸 8 行改动，见 `e008_defconfig_change.txt`）：关闭 `CONFIG_TOUCHSCREEN_ADAPTIVE`、`CONFIG_TOUCHSCREEN_ADAPTIVE_VENDOR_FOCALTECH`；新增 `CONFIG_ZTE_TOUCHSCREEN=y`、`CONFIG_TS_FIRMWARE="firmware_default"`、`# CONFIG_TOUCHSCREEN_FTS_V2_2 is not set`、`CONFIG_TOUCHSCREEN_FTS_V3=y`、`CONFIG_TOUCHSCREEN_FTS_DIRECTORY="focaltech_touch"`。V3 `focaltech_common.h:34` 固定 include `firmware_config/firmware_default/focaltech_config.h`（`FTS_CHIP_TYPE=_FT8006P`），Makefile 的 `-I.../$(CONFIG_TS_FIRMWARE)/` 需要非空串。
- olddefconfig 后配置（`qin2pro_bringup_resolved.config`）：3296→3313 键、1192→1193 enabled；唯一 value mismatch `CONFIG_TOUCHSCREEN_ADAPTIVE=y→n`；相对 stock 新增的 enabled 为 `CONFIG_SECURITY_SELINUX_POLICYPROC=y`（olddefconfig 引入）、`ZTE_TOUCHSCREEN`、`FTS_V3`，另 FTS_DIRECTORY/TS_FIRMWARE 字符串与大量 disabled 新符号（`e008_config_diff.txt`）。
- 构建结果（`logs/E-008/build-bringup.log`，远端 `build-bringup` 目录）：`MAKE_IMAGE_MODULES_RC=0`、`MAKE_IMAGEGZ_RC=0`、0 warning/0 error；Image 17,287,520 B sha `04d68891…`；Image.gz 6,991,795 B sha `ca31058f…`；模块 sha 见上。vmlinux 符号（VM 抓取 `touch-symbols.txt`）含 `fts_crc16_calc_host`、`fts_ft8006p_get_hlic_ver`、`fts_ft8006p_upgrade_mode`，`ats_probe` 未命中（V3-only 符号出现、adaptive 不编入）。
- Image 静态核验（`scripts/kernel_image_check.py`，`e008_kernel_image_check.txt`）：ARM64 magic `ARMd`、text_offset 524288、header_image_size 19,329,024、flags 10、version `Linux 4.4.147 (<user>@los-b1) (gcc version 4.9.x 20150123 (prerelease) (GCC) ) #1 SMP PREEMPT Sat Dec 19 07:07:27 UTC 2026`、IKCONFIG 文本 109,105 B sha `2784187e…`（gzip sha `96039222…`），与构建 `.config` 相同。
- 局限：只证明配置/构建/符号层面；未验证 probe、IRQ、坐标、fwupgrade、休眠恢复；旧配置 ADAPTIVE=y 矛盾记为已解释但仍需运行时确认；新配置启用 `POLICYPROC` 的唯一增量来自 olddefconfig，暂未证明对启动/SELinux 的影响。

## 3. boot.img 静态封装（unsigned）
- 模板：stock 国内 PAC `extracted/boot.img`（36,700,160 B，sha `ee2bd8c9…`），header v1、page 2048、header_size 1648、`kernel_size=17,357,464`、ramdisk/second/recovery_dtbo=0、kernel_addr 0x8000、ramdisk_addr 0x5400000、second_addr 0xf00000、tags 0x100、cmdline `console=ttyS1,115200n8 buildvariant=user`、os_version_raw 0x12000133；kernel 为 raw ARM64 Image（非 gzip）；尾部 64 B 是 AVB footer（`AVBf`，local_hash）。
- 新增 `scripts/pack_bootimg_qin.py`：读模板前 1648 B header，仅把 offset 8 的 `kernel_size` 改为新 kernel 大小，其余字段保留；输出按模板总大小 36,700,160 B 零填充，kernel 置于 offset 2048，不写 AVB footer。
- 实测：`boot-qin2pro-e008-unsigned.img`（本地私有 `qin2pro-local/E-008/boot/`）36,700,160 B sha `20a3b350…`；page0 header diff 仅 offset [8,9,10]（kernel_size 17,357,464→17,287,520）；`payload_sha256_matches=True`；无 ramdisk/second/recovery_dtbo；尾部 64 B 全零、`avbtool` 检测 kind None（无 footer）。证据：`e008_boot_img_pack.txt`、`e008_boot_img_inspect.txt`、`e008_boot_img_avb_inspect.txt`。
- **观察到的未解异常**：stock header `id=6ac71db763eda771d3dc664ff3839d6b88cd6d9d000...` 不等于 `sha1(kernel)=7fd695f5…`，也不等于试算的 sha1(kernel+ramdisk+second+recovery_dtbo)/page-padded sha1/sha256 等；vendor 的 id 约定 UNKNOWN。为避免引入未验证算法，打包器保留 stock id 不动；bootloader 是否校验 id 未验证。
- 局限：输出为 **unsigned**（无 AVB footer），不能用 stock vbmeta 验证；即使 header 版图一致，bootloader 的 AVB/verifiedboot 行为、kernel 可启动性均未测试；不能把“静态封装成功”写成“可刷/可启动”。

## 4. 证据与文件位置
- 项目仓库（C:/Users/drq-b/dsh/qin2pro-kernel）：`device/dts/`（两份 DTS）、`kernel/patches/0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch`（5222 行，sha `1a0191a3…`，包含 Makefile/sharkl3.dtsi/两份 DTS/bringup defconfig；本地树 `git apply --check --reverse` 通过）、`kernel/configs/qin2pro_bringup_defconfig`、`logs/E-008/`、`research/evidence/2026-12-19/e008_*`、`scripts/dts_diff.py`、`scripts/pack_bootimg_qin.py`。
- 本地私有（不入公库）：`C:/Users/drq-b/dsh/qin2pro-local/E-008/artifacts/`（Image、Image.gz、两模块）、`E-008/config/`、`E-008/boot/`；VM los-b1 `/home/drq-b/projects/qin2pro/out/E-008/` 保存构建日志/DTB/DTBO/merged DTB/符号表。
- 原始设备对照：`qin2pro-local/work/dts/{dev_dtb.fdt,dev_dtbo.fdt}`、`qin2pro-local/logs/device/runtime_fdt.bin`；runtime 语义差分文件已把 serialno 脱敏为 `<REDACTED>`。

## 5. 下一步
1. 将 E-008 证据、日志、DTS 与补丁提交推送，并更新 CLAIMS/HYPOTHESES/AUDIT/MANIFEST/LANDMINES。
2. 审计方核对：DTS 值是否全部来自设备、V3 判定与 bringup 配置、boot img 静态封装与 AVB 边界、stock id 异常。
3. P3 最小启动需用户明确授权/恢复链确认；P4 前仍需解决 aw87339（H-009）并做触摸运行时验证（P4 门槛）。