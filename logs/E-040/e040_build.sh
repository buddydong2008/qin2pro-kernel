set -uo pipefail
ROOT="$PROJECT_ROOT"; CLEAN="$ROOT/clean-e040"; OUT="$PROJECT_OUT/e040-stk"; E="$PROJECT_OUT/E-040"
P="$ROOT/patches-e013"; P4="$ROOT/patches-e017"; P5="$ROOT/patches-e025"; P8="$ROOT/patches-e028"; P9="$ROOT/patches-e029"; P10="$ROOT/patches-e032"; P11="$ROOT/patches-e034"; P12="$ROOT/patches-e036"; P13="$ROOT/patches-e038"; P14="$ROOT/patches-e039"; P15="$ROOT/patches-e040"; T="$ROOT/toolchain/aarch64-linux-android-4.9"
mkdir -p "$P15" "$E"
export ARCH=arm64
export CROSS_COMPILE="$T/bin/aarch64-linux-android-"
export KBUILD_BUILD_TIMESTAMP="2026-12-22 00:00:00 UTC"
export KBUILD_BUILD_USER="builder"
export KBUILD_BUILD_HOST="qin2pro-build"
export KBUILD_BUILD_VERSION=1
cd "$PROJECT_SRC" || exit 1
git -c core.protectNTFS=false worktree remove --force "$CLEAN" >/dev/null 2>&1 || true
rm -rf "$CLEAN" "$OUT" "$E"; mkdir -p "$E"
git -c core.protectNTFS=false worktree add --detach "$CLEAN" 02656cbf2b9dfde4bbfc8fe584a02e25943d2144 > "$E/worktree-add.log" 2>&1 || { echo WORKTREE_FAIL; cat "$E/worktree-add.log"; exit 1; }
cd "$CLEAN" || exit 1
for p in 0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch 0002-sound-soc-codecs-add-aw87339-driver.patch 0003-e010-aw87339-receiver-and-board-hook.patch; do git apply --whitespace=nowarn "$P/$p" || { echo PATCH_FAIL:$p; exit 1; }; echo APPLIED:$p; done
git apply --whitespace=nowarn "$P4/0004-aw87339-restore-chained-firmware-loading.patch" || { echo PATCH_FAIL:0004; exit 1; }; echo APPLIED:0004
for p in 0005-fts-v22-enable-auto-lic-upgrade.patch 0006-fts-v22-add-ft8006p-support-and-export-crc16.patch 0007-fts-v22-align-stock-resume-work-and-features.patch; do git apply --whitespace=nowarn "$P5/$p" || { echo PATCH_FAIL:$p; exit 1; }; echo APPLIED:$p; done
for spec in "$P8/0008-fts-v22-add-ft8006p-chip-config-and-mapping.patch" "$P9/0009-fts-v22-use-stock-match-ft8006p-pramboot-v1-3.patch" "$P10/0010-fts-v22-align-ecc-poll-delay-with-stock.patch" "$P11/0011-arm64-config-enable-spi-spidev.patch" "$P12/0012-spi-spidev-add-silead-ir-extension.patch" "$P13/0013-input-misc-add-sprd-mir3da-accelerometer.patch" "$P14/0014-input-misc-add-stk3x3x-als-ps-driver.patch" "$P15/0015-align-stk-delay-and-fir-reset.patch"; do git apply --whitespace=nowarn "$spec" || { echo PATCH_FAIL:$spec; exit 1; }; echo APPLIED:$(basename "$spec"); done
cp arch/arm64/configs/qin2pro_aw87339_defconfig arch/arm64/configs/qin2pro_fts_v22_defconfig
sed -i 's/^# CONFIG_TOUCHSCREEN_FTS_V2_2 is not set$/CONFIG_TOUCHSCREEN_FTS_V2_2=y/; s/^CONFIG_TOUCHSCREEN_FTS_V3=y$/# CONFIG_TOUCHSCREEN_FTS_V3 is not set/' arch/arm64/configs/qin2pro_fts_v22_defconfig
git add -N drivers/input/misc/stk3x3x; git diff --stat > "$E/source-diff-stat.txt"; git diff -- drivers/input/misc/stk3x3x/stk3x3x_main.c > "$E/delay-patch-diff.txt" || true
make O="$OUT" LOCALVERSION= qin2pro_fts_v22_defconfig > "$E/defconfig.log" 2>&1 || { echo DEFCONFIG_FAIL; tail -40 "$E/defconfig.log"; exit 1; }
make O="$OUT" LOCALVERSION= olddefconfig > "$E/olddefconfig.log" 2>&1 || { echo OLDDEFCONFIG_FAIL; tail -40 "$E/olddefconfig.log"; exit 1; }
make O="$OUT" LOCALVERSION= -j"$(nproc)" Image modules > "$E/build.log" 2>&1
rc=$?; echo BUILD_RC=$rc
if [ $rc -ne 0 ]; then echo BUILD_FAIL; tail -180 "$E/build.log"; exit 1; fi
echo WARNINGS=$(grep -c 'warning:' "$E/build.log" || true) ERRORS=$(grep -c 'error:' "$E/build.log" || true)
cp "$OUT/arch/arm64/boot/Image" "$E/Image"; gzip -n -9 -c "$E/Image" > "$E/Image.gz"
cp "$OUT/.config" "$E/resolved.config"; cp "$OUT/include/config/kernel.release" "$E/kernel-release.txt"
"$CROSS_COMPILE"nm "$OUT/vmlinux" > "$E/vmlinux.nm"
grep -n 'STK' "$E/resolved.config" > "$E/resolved-stk-line.txt" || true
grep -Ei ' (stk3x3x_|stk_[A-Za-z0-9_]+|sensor_(create|remove)_sysfs|sensor_read_file|sensor_write_file)' "$E/vmlinux.nm" | sort -k3 > "$E/stk-symbols.txt" || true
echo STK_CONFIG; cat "$E/resolved-stk-line.txt"; echo STK_SYMBOLS; cat "$E/stk-symbols.txt"
if [ -f "$PROJECT_OUT/E-039/resolved.config" ]; then diff -u "$PROJECT_OUT/E-039/resolved.config" "$E/resolved.config" > "$E/config_vs_e039.diff" || true; fi
if [ -f "$PROJECT_OUT/E-039/vmlinux.nm" ]; then awk '{print $2, $3}' "$E/vmlinux.nm" | sort > "$E/nm-name-type.txt"; awk '{print $2, $3}' "$PROJECT_OUT/E-039/vmlinux.nm" | sort > "$E/e039-nm-name-type.txt"; comm -13 "$E/e039-nm-name-type.txt" "$E/nm-name-type.txt" > "$E/symbols_added_vs_e039.txt"; comm -23 "$E/e039-nm-name-type.txt" "$E/nm-name-type.txt" > "$E/symbols_removed_vs_e039.txt"; echo SYMBOLS_ADDED=$(wc -l < "$E/symbols_added_vs_e039.txt") SYMBOLS_REMOVED=$(wc -l < "$E/symbols_removed_vs_e039.txt"); fi
find "$OUT" -name '*.ko' -printf '%p\n' | sort > "$E/modules-list.txt"
while read ko; do modinfo "$ko" 2>/dev/null | grep -E '^(vermagic|filename):'; sha256sum "$ko"; done < "$E/modules-list.txt" > "$E/modules-info.txt"
sha256sum "$E/Image" "$E/Image.gz" "$OUT/vmlinux" "$E/resolved.config" "$E/vmlinux.nm" > "$E/sha256sums.txt"; cat "$E/sha256sums.txt"
echo E040_DONE
