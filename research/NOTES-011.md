# NOTES-011 — E-011：stock 12117 与 stock 251 的 AW87339/board hook 函数级反汇编对照（静态）

- 实验 ID：E-011
- 日期：2026-12-19
- 当前 commit：`968bfafea7256bb6010c6cd9d5dd8fe6f01571d9`（E-010；本轮证据后续提交）

## 主假设及可证伪条件
- H-022：国际版 build 12117 与国内版 build 251 的 stock 内核中，AW87339 主/副驱动与 SPRD board hook（select_mode/hook_spk_aw87xx/hook_rcv_switch_ctrl）在指令级语义等价，差异仅为 rodata/data 指针重定位。
- 可证伪条件：同函数区间出现除数据指针立即数以外的指令差异（控制流、调用目标、比较常量、写寄存器序列不同），或默认寄存器表/关键字符串不同。

## 对照组及已知状态
- control：stock 251 内核 `C:/Users/drq-b/dsh/qin2pro-local/work/boot_pac/kernel`，sha256 `2f176076402168ddde41a9947aad40696ae4c68b6e40c1f3e233121878b41a2a`，17,357,464 B；E-010 已做符号化反汇编与 hook/驱动还原。
- 对照：stock 12117 内核 `C:/Users/drq-b/dsh/qin2pro-local/work/intl-boot/kernel`，sha256 `9b3e411b5f2ffeac44c3dc0b6d8f27593742c6df6bbf6834a2b9491bd4b0ddfb`，17,357,464 B；此前仅做过 strings 对照（C-043）。
- 两者均为 4.4.147；本实验不改变源码树、不改配置、不构建、不操作设备。

## 唯一因果变量 / 其余组件哈希相同
- 变量：内核构建版本 251 vs 12117（两版原厂独立构建）。其余不作运行时对照；静态反汇编使用同一工具链（Pi `/usr/bin/aarch64-linux-gnu-objdump`）与同一符号恢复流程。
- 本实验无镜像构建、无刷写、无回退步骤。

## 构建环境、命令、退出码
- 符号恢复（本机）：`vmlinux-to-elf.exe intl-boot/kernel stock_12117_vmlinux.elf`，rc=0；输出 37,679 symbols，`kallsyms_names` 文件偏移 `0x00a5c700`，kernel base 推定 `0xffffff8008080000`，生成 19,019,574 B ELF。251 的同类 ELF 已存在（E-010，同 37,679 symbols / 同 base / 同 names offset）。
- 反汇编（Pi /home/pi/qin-re）：`aarch64-linux-gnu-objdump -d --start-address=... --stop-address=... stock_12117_vmlinux.elf` 生成 main 1834 行、receiver 1812 行、hook 722 行；251 同样三区间生成 1834/1812/722 行。
- 归一化比较（本机）：`python scripts/norm_disasm_diff.py A.dis B.dis LABEL EXIT_FILE`；屏蔽 adrp 页地址、add/sub 数据指针低立即数、branch/call 绝对地址后逐指令比较。

## 操作与真实设备身份/分区（脱敏）
- 未操作设备；仅使用已留存的本地/Pi 内核镜像文件。无实机身份/分区写入。

## 预期结果
- 两版同一组函数的符号地址一致，调用目标一致；归一化后指令序列 0 差异；默认表与关键字符串一致。

## 实际观察与完整日志链接
- 关键符号地址两版完全相同：`aw87339_audio_kspk` `0xffffff800854f8c8`、`aw87339_audio_drcv` `0xffffff800854f984`、`aw87339_audio_abrcv` `0xffffff800854fb64`、`aw87339_audio_rcvspk` `0xffffff800854fd44`、`aw87339_audio_off` `0xffffff800854ff24`、main probe `0xffffff800855026c`；receiver `aw87339_audio_kspk_receiver` `0xffffff8008551300`、`drcv_receiver` `0xffffff80085513bc`、`abrcv_receiver` `0xffffff8008551a84`、`rcvspk_receiver` `0xffffff8008551c64`、`off_receiver` `0xffffff80085518f0`、receiver probe `0xffffff8008550f64`；`select_mode_store` `0xffffff80087b6b34`、`hook_spk_aw87xx` `0xffffff80087b6c4c`、`hook_rcv_switch_ctrl` `0xffffff80087b6e00`、`sprd_asoc_card_parse_ext_hook` `0xffffff80087b6f1c`、`hook_gpio_pulse_control.constprop.1` `0xffffff80087d3580`。
- 逐指令归一化结果：main 1773/1773 条指令、receiver 1757/1757 条指令、hook 699/699 条指令，`normalized_mismatches=0`（三个脚本退出文件均为 0）。未归一化时的差异全部是 `adrp`/`add xN,xN,#imm` 的 rodata/data 指针偏移（例如 251 `add x20,x1,#0x918` vs 12117 `#0x888`）；调用目标一致，包括 `aw87339_audio_kspk`/`_receiver`、`gpio_to_desc`、`gpiod_set_raw_value`、`msleep`、`printk`、`hook_gpio_pulse_control.constprop.1`。
- 默认寄存器表 rodata 区间 VA `0xffffff8008a1f970..0xffffff8008a1fa50` 在两版内核中逐字节相同，sha256 `49e77ed83af59a4a8e965002790db65a9e4b7324c0630f5d0d7b1e759c5b4b73`；`aw87339_kspk_reg_val` 两版均以 `adrp 0x8a1f000; add x1,#0x900; ldrb [x0,#112]` 访问表（4 组表：kspk `39 0e a3 06 05 10 09 52 06 08 96`、drcv `39 0a ab 06 05 00 0f 52 09 08 97`、abrcv `39 0a af 06 05 00 0f 52 09 08 97`、rcvspk `39 0e b3 06 05 00 07 52 06 08 96`）。
- 关键字符串 `[ASoC:BOARD] select_mode=%d headset_status=%d left_pa_status=%d` 两版均存在（文件偏移 251 `12080194`、12117 `12079610`，重定位后地址不同）；此前 E-009/C-043 已记录两版各有 52 条 AW87339/extpa 唯一字符串。
- 证据：`research/evidence/2026-12-19/e011_stock_12117_vs_251.txt`（sha256 `1f8219b98a56d28db99a1520fbe4bf5c9eb3f42abd189abfa98032400895d5d0`）；脚本 `scripts/norm_disasm_diff.py`（sha256 `7a8d99b19bdab46baf5bc163a52938a60bcba8bf939e40055457f3fb32235005`）；原始 dis 文件保留在 `qin2pro-local/work/e010_cmp/`（不入公库）。

## 结论
- **PASS（仅静态；函数级指令等价）**。E-010 由 251 还原的主/副驱动与 board hook 对 12117 同样适用；两版主要差异是 rodata/data 布局重定位。

## 替代解释 / 局限
- 仅证明两版二进制在所选函数区间的指令序列等价与默认表/关键字符串一致；不是源码同一性或完整内核等价证明（两版其他区域有 2933 个 4K 页不同）。
- 依赖 kallsyms 恢复的 ELF 符号地址；地址与 251 完全一致且函数边界/调用关系自洽，但仍属于重建 ELF，不是原厂带符号 vmlinux。
- 函数区间按 main `0x854e918..0x85504cc`、receiver `0x85504cc..0x8552040`、hook `0x87b6900..0x87b73ec` 选取；区间外未比较。
- 运行时行为、音频/I2C/GPIO/固件加载仍 NOT_TESTED（H-021 OPEN）；未刷写、未重启、未操作设备。

## 下一步
- 将 12117 对照结果补入 C-047/H-022 与 MANIFEST/AUDIT；随后制作 P3 最小启动候选镜像（当前可启动 boot 模板 + E-010/E-011 内核，保留 stock ramdisk）并整理恢复链/授权材料包，等待用户授权后再进行实机写入。
