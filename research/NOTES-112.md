# NOTES-112 / E-118：原厂 Android HAL 基线（自研内核需补的节点/模块清单）

实验 ID：E-118｜日期：2026-12-25｜commit：125d6ea（本轮改动未提交前）
主假设：H-105 —— 用户可见功能对内核的硬需求可由 Android 侧运行态枚举出来（节点+major+模块 refcount），据此给 P4 排优先级。
可证伪条件：若指纹/光感/GPU 在 stock 上不依赖任何 out-of-tree 模块或私有节点，则本假设无意义。
对照组：E-056 TWRP（同内核不同 ramdisk）只有 recovery 用户态，无 vendor HAL。
变量：引导到原厂 Android（stock #2 内核 + vendor 分区 9 HAL），只读采集；不写任何分区。
实测：8 个 vendor 模块全加载（pvrsrvkm refcount 41）；/dev/silead_fp_dev major 153 `sileadfp`；/dev/dri card0/renderD128/controlD64 + /dev/pvr_sync(misc 19)；tcs3430 驱动无 client 绑定；spi1.0/spi5.0 仅 pmic/spidev 驱动。
证据：research/evidence/2026-12-25/e118_android_hal_baseline.txt
结论：PASS（C-187 / H-105 CONFIRMED 观测层）。
局限：未验证指纹实际解锁、光感数值、GPU 渲染；GSI(Android 11) + vendor 9 组合本身非原厂完整系统。
回退：adb reboot recovery → E-116（已核验三分区哈希未变）。
下一步优先级：(1) 指纹 —— 自建 microarray_fp（找 4.4/4.9 源码，major 153 字符设备接口）；(2) 传感器/光感 —— 先确认 sensor hub 驱动在 E-056 是否可用；(3) GPU —— 4.4 rogue 极难，暂用软件渲染。
