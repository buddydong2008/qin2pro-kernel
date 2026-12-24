# KNOWN-RISKS.md — 已知风险与限制（2026-12-25 E-097，Round 83）

1. **suspend/resume platform 阶段挂死（未解决）**：E-056 上 `pm_test devices` PASS，`pm_test platform` 后设备 ADB 失联、adbd 不恢复，只能长按电源 ~10 s 强制重启；watchdog 在 syscore 之前不触发，不会自动复位（C-143/C-158/H-081/H-089/H-090/H-092）。候选阻塞点：5 个 r8p0 `i2c-sprd-v2` 的 `i2c_lock_adapter`/clk prepare_lock、musb wakeup IRQ `synchronize_irq`、display genpd。→ 不影响正常开机/播放，但**不要**在候选上跑 `pm_test platform`，除非接受人工重启。
2. **P4 子系统未完成验证**：Android HAL/声学（人耳/麦克风/示波器）、相机实际取帧/ISP、modem 驻网/通话/数据、BT/FM 运行时（`sprdbt_tty.ko`/`sprd_fm.ko` 仅构建静态 PASS）、GPU（pvrsrvkm）、指纹（microarray_fp）、ALS（tcs3430）均 NOT_TESTED；这些 vendor 模块与自研内核 ABI/CRC 不一致（C-137/C-138/C-155，H-087）。
3. **音频测试口径**：内核 48 kHz 路径本身正常（E-066/E-068）；用阻塞式 tinyplay 且只稀疏读 `/proc/asound/.../status` 会测出 ~1/12 慢速——这是缺 period 唤醒下的测试工具假象（AON DMA 无 interrupts，C-132/C-163）。验证必须用 MMAP+NOIRQ 客户端或原厂 HAL 等价方式。
4. **模块加载限制**：`/vendor/lib/modules` 的原厂 `.ko` 对自研内核 modversions CRC 不匹配（sprdwl_ng 82/164、sprdbt_tty 40/70、sprd_fm 24/55），不能直接 insmod；Wi-Fi/BT/FM 需用自建模块（E-073/E-078）。
5. **诊断/取证风险**：宽范围 regmap 扫描会导致设备挂死（E-061 事故）；pstore console 只有 32 KB，`console_loglevel=7` 下约 80 s 被覆盖（C-161），长时间复现需降 loglevel/关 deep-print 线程。
6. **签名与分区约束**：vbmeta 已替换为自定义（E-021 `b8e0bf43…`，公钥 sha1 `2597c218…`）；同私钥重签 recovery 可直接刷，换密钥必须先刷 vbmeta。仅 recovery 分区允许写；boot/vbmeta/super/userdata/preloader 不写。
7. **未做长期稳定性/温控/多轮挂起/冷启动统计**：功能矩阵中相关项为 NOT_TESTED（`tests/TEST-MATRIX.md`）。
8. **设备可达性历史**：多次因 suspend 测试导致 `qin2pro offline`；恢复依赖长按电源；USB 枚举仍在但 ADB bulk 超时（E-074/E-088）。
