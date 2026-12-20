#!/bin/bash
set -uo pipefail
ROOT="$PROJECT_ROOT"; CLEAN="$ROOT/clean-e026"; OUT="$PROJECT_OUT/e026-resume"; E="$PROJECT_OUT/E-026"
P="$ROOT/patches-e013"; P4="$ROOT/patches-e017"; P5="$ROOT/patches-e025"; T="$ROOT/toolchain/aarch64-linux-android-4.9"
export ARCH=arm64
export CROSS_COMPILE="$T/bin/aarch64-linux-android-"
export KBUILD_BUILD_TIMESTAMP="2026-12-21 00:00:00 UTC"
export KBUILD_BUILD_USER="builder"
export KBUILD_BUILD_HOST="qin2pro-build"
export KBUILD_BUILD_VERSION=1
mkdir -p "$E"
cd "$PROJECT_SRC" || exit 1
git -c core.protectNTFS=false worktree remove --force "$CLEAN" >/dev/null 2>&1 || true
rm -rf "$CLEAN" "$OUT"
git -c core.protectNTFS=false worktree add --detach "$CLEAN" 02656cbf2b9dfde4bbfc8fe584a02e25943d2144 > "$E/worktree-add.log" 2>&1 || { echo WORKTREE_FAIL; cat "$E/worktree-add.log"; exit 1; }
cd "$CLEAN" || exit 1
for p in 0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch 0002-sound-soc-codecs-add-aw87339-driver.patch 0003-e010-aw87339-receiver-and-board-hook.patch; do
  git apply --whitespace=nowarn "$P/$p" || { echo PATCH_FAIL:$p; exit 1; }; echo APPLIED:$p
done
for p in 0004-aw87339-restore-chained-firmware-loading.patch; do
  git apply --whitespace=nowarn "$P4/$p" || { echo PATCH_FAIL:$p; exit 1; }; echo APPLIED:$p
done
for p in 0005-fts-v22-enable-auto-lic-upgrade.patch 0006-fts-v22-add-ft8006p-support-and-export-crc16.patch; do
  git apply --whitespace=nowarn "$P5/$p" || { echo PATCH_FAIL:$p; exit 1; }; echo APPLIED:$p
done
git apply --whitespace=nowarn "$P5/0007-fts-v22-align-stock-resume-work-and-features.patch" || { echo PATCH_FAIL:0007; exit 1; }; echo APPLIED:0007
cp arch/arm64/configs/qin2pro_aw87339_defconfig arch/arm64/configs/qin2pro_fts_v22_defconfig
sed -i 's/^# CONFIG_TOUCHSCREEN_FTS_V2_2 is not set$/CONFIG_TOUCHSCREEN_FTS_V2_2=y/; s/^CONFIG_TOUCHSCREEN_FTS_V3=y$/# CONFIG_TOUCHSCREEN_FTS_V3 is not set/' arch/arm64/configs/qin2pro_fts_v22_defconfig
grep -n 'FTS_AUTO_LIC_UPGRADE_EN\|FTS_AUTO_UPGRADE_EN\|FTS_DEBUG_EN\|FTS_PINCTRL_EN\|FTS_POWER_SOURCE_CUST_EN' drivers/input/touchscreen/zte_touchscreen/focaltech_touch_V2_2/firmware_config/firmware_default/focaltech_config.h > "$E/features-after.txt"
git diff --stat > "$E/source-diff-stat.txt"
make O="$OUT" LOCALVERSION= qin2pro_fts_v22_defconfig > "$E/defconfig.log" 2>&1 || { echo DEFCONFIG_FAIL; tail -40 "$E/defconfig.log"; exit 1; }
make O="$OUT" LOCALVERSION= olddefconfig > "$E/olddefconfig.log" 2>&1 || { echo OLDDEFCONFIG_FAIL; tail -40 "$E/olddefconfig.log"; exit 1; }
make O="$OUT" LOCALVERSION= -j"$(nproc)" Image modules > "$E/build.log" 2>&1
rc=$?; echo BUILD_RC=$rc
if [ $rc -ne 0 ]; then echo BUILD_FAIL; tail -100 "$E/build.log"; exit 1; fi
echo WARNINGS=$(grep -c 'warning:' "$E/build.log" || true) ERRORS=$(grep -c 'error:' "$E/build.log" || true)
cp "$OUT/arch/arm64/boot/Image" "$E/Image"; gzip -n -9 -c "$E/Image" > "$E/Image.gz"
cp "$OUT/.config" "$E/resolved.config"
cp "$OUT/include/config/kernel.release" "$E/kernel-release.txt"
"$CROSS_COMPILE"nm "$OUT/vmlinux" > "$E/vmlinux.nm"
grep -E ' [tT] fts_' "$E/vmlinux.nm" | sort -k3 > "$E/fts-symbols.txt"
echo FTS_TEXT_SYMBOLS=$(wc -l < "$E/fts-symbols.txt")
echo CHECK8:
grep -E ' [tT] (fts_crc16_calc_host|fts_ft8006p_[a-z_]+|fts_lic_upgrade|fts_resume_work)$' "$E/fts-symbols.txt" || true
"$CROSS_COMPILE"objdump -d --disassemble=fts_resume_work "$OUT/vmlinux" > "$E/candidate_resume.dis" 2> "$E/objdump-resume.err" || true
grep -E ' [tT] (fts_resume_work|fts_tpd_resume_work_callback|fts_ts_resume|fts_tpd_suspend|fts_power_source_ctrl|fts_pinctrl_select_normal|fts_gesture_resume)$' "$E/vmlinux.nm" > "$E/resume-related.nm" || true
find "$OUT" -name '*.ko' -printf '%p\n' | sort > "$E/modules-list.txt"
while read ko; do modinfo "$ko" 2>/dev/null | grep -E '^(vermagic|filename):'; sha256sum "$ko"; done < "$E/modules-list.txt" > "$E/modules-info.txt"
sha256sum "$E/Image" "$E/Image.gz" "$OUT/vmlinux" "$E/resolved.config" > "$E/sha256sums.txt"
cat "$E/sha256sums.txt"
echo E026_DONE
