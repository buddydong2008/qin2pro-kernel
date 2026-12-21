# E-036 logs (2026-12-21)

Silead SPI IR extension reconstruction and clean build of Hadenix 4.4.147 baseline
(02656cbf2b9dfde4bbfc8fe584a02e25943d2144) + patches 0001..0012 with GCC 4.9.

Files:
- e036_build.sh — VM build script (clean-e036 worktree, qin2pro_fts_v22_defconfig).
- build.log — full kernel build log (BUILD_RC=0, WARNINGS=0, ERRORS=0).
- defconfig.log, olddefconfig.log — configuration logs.
- resolved.config — generated .config (same 109,160 B / sha 9ac7f0b2... as E-034).
- vmlinux.nm — full nm output used for symbol reconciliation.
- ir-symbols.txt — 9 reconstructed IR/spidev Silead functions.
- spidev-ir-symbols.txt — filtered spidev/IR/data symbol subset.
- ir-strings.txt — reconstructed strings found in vmlinux (strings -a).
- symbols_added_vs_e034.txt, symbols_removed_vs_e034.txt — nm name/type delta vs E-034.
- config_vs_e032.diff — resolved config diff vs E-032 (only SPI_SPIDEV line).
- sha256sums.txt, modules-info.txt, modules-list.txt.
- stock_ir_disassembly.txt — annotated Capstone disassembly of stock 12117 vmlinux
  functions around the spidev/Silead IR extension (private ELF sha 57468574...).

Artifacts (large binaries kept in VM /home/drq-b/projects/qin2pro/out/E-036 and out/e036-ir):
- Image 17,269,472 B sha256 17e6bf01e29c174e3dc5907d37ce888ea4c22a8da62e95a3c23e1ddff115c946
- Image.gz 6,986,989 B sha256 e962729e2fdbe60d2e72dae5cc86d2731ce02435f80f952b629c781b711123a4
- vmlinux 192,743,648 B sha256 a4a9ab2c3d38842e11459f77b513fd793adeaa66e47d07998cd74a85eb4de853
- leds-sprd-bltc-rgb.ko 266,344 B sha256 1b8cbf138db815b323a66bf965cd70960597bbb546601199f2340c014d59c199
- sprd_vibrator.ko 234,272 B sha256 c8368e118886eec5392e8bf41cbc4b6727033676942599f29f268a8849e19287
