# NOTES-113 / E-119：指纹路径定性——stock 用 spidev，微 array 驱动属另一颗指纹

实验 ID：E-119｜日期：2026-12-25｜commit：9ca2c41（本轮改动未提交前）
主假设：H-106 —— 这台机指纹的用户态接口是 spidev 字符节点，自研内核只要打开 SPIDEV 并匹配 DT 即可，无需移植 vendor 驱动。
可证伪条件：若 /dev/silead_fp_dev 由 microarray_fp.ko 或某个私有 ioctl 驱动提供，则必须移植驱动。
对照组：E-106 已证 microarray_fp.ko 与 E-056 ABI 全失配（mismatch 29/59）。
变量：运行态（stock #2 Android）观察设备节点归属与内核字符串；离线解析 .ko 符号/字符串；对比 stock Image 与 E-097 Image 字符串。
实测：/sys/dev/char/153:0 指向 .../spi1.0/spidev/silead_fp_dev，驱动仅 pmic/spidev；stock Image 含 'Silead,silead_fp' 与 'silead_fp_dev'，我们的 Image 均无；E-056 config 关闭 CONFIG_SPI_SPIDEV；HAL 由 libfprint-x*.so 直接操作该节点。
证据：research/evidence/2026-12-25/e119_fingerprint_path.txt
结论：PASS（H-106 CONFIRMED；C-188/C-189）。
局限：未在自研内核里验证（需 boot 分区内核 + Android 用户态，另行授权）；spidev 传输 bufsize 需求未实测。
回退：无写入；两次重启均回到 E-116（哈希已复核）。
下一步：E-120 给 drivers/spi/spidev.c 打三处补丁（Silead compatible、节点名、bufsiz）+ 打开 CONFIG_SPI_SPIDEV，构建后核对 Image 字符串；再评估把该内核装到 boot 做 Android 指纹实测。
