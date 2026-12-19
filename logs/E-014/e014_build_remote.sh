#!/bin/sh
set -u
ROOT=/home/drq-b/projects/qin2pro
SRC=$ROOT/clean-e013
TC=$ROOT/toolchain/aarch64-linux-android-4.9/bin
export PATH="$TC:$PATH"
export ARCH=arm64
export CROSS_COMPILE=aarch64-linux-android-
export KBUILD_BUILD_TIMESTAMP='2026-12-19 00:00:00 UTC'
export KBUILD_BUILD_USER=builder
export KBUILD_BUILD_HOST=qin2pro-build
export KBUILD_BUILD_VERSION=1
OUT=$ROOT/out/E-014
rm -rf "$OUT"; mkdir -p "$OUT"
if [ ! -x "$TC/aarch64-linux-android-gcc" ]; then echo TC_MISSING; ls -la "$TC" | head; exit 2; fi
if [ ! -d "$SRC" ]; then echo SRC_MISSING; exit 2; fi
echo "HOST=$(hostname) DATE=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "GCC=$("$TC/aarch64-linux-android-gcc" --version | head -1)"
echo "MAKE=$(make --version | head -1)"
for n in 1 2; do
  O=$ROOT/out/e014-bid-$n
  rm -rf "$O"; mkdir -p "$O"
  echo "=== BUILD $n ==="
  make -C "$SRC" O="$O" LDFLAGS_BUILD_ID= qin2pro_aw87339_defconfig >"$OUT/defconfig-$n.log" 2>&1; rc1=$?
  make -C "$SRC" O="$O" LDFLAGS_BUILD_ID= olddefconfig >"$OUT/olddefconfig-$n.log" 2>&1; rc2=$?
  make -C "$SRC" O="$O" LDFLAGS_BUILD_ID= LOCALVERSION= -j8 Image modules >"$OUT/build-$n.log" 2>&1; rc3=$?
  gzip -n -9 -c "$O/arch/arm64/boot/Image" > "$OUT/Image-$n.gz"; rc4=$?
  echo "RC $n: defconfig=$rc1 olddefconfig=$rc2 build=$rc3 gzip=$rc4"
  echo "WARN $n: $(grep -c 'warning:' "$OUT/build-$n.log" || true) ERROR $n: $(grep -c 'error:' "$OUT/build-$n.log" || true)"
  (cd "$O" && sha256sum arch/arm64/boot/Image vmlinux) | sed "s#  #  #" > "$OUT/key-$n.sha"
  (cd "$O" && find . -name '*.ko' -type f | sort | xargs sha256sum) > "$OUT/modules-$n.sha"
  cat "$OUT/key-$n.sha"; cat "$OUT/modules-$n.sha"
  sha256sum "$OUT/Image-$n.gz"
  readelf -n "$O/vmlinux" > "$OUT/notes-$n.txt" 2>&1 || true
  echo "NOTES $n: $(grep -c 'Build ID' "$OUT/notes-$n.txt" || true) BuildID lines"
  grep -R -l -- '--build-id' "$O" --include='*.cmd' 2>/dev/null | sed "s#$O/##" | head -20 > "$OUT/flags-$n.txt" || true
  echo "FLAGFILES $n: $(wc -l < "$OUT/flags-$n.txt")"; cat "$OUT/flags-$n.txt"
done
echo "=== CROSS-O COMPARE ==="
O1=$ROOT/out/e014-bid-1; O2=$ROOT/out/e014-bid-2
cmp "$O1/arch/arm64/boot/Image" "$O2/arch/arm64/boot/Image" > "$OUT/image-cmp.txt" 2>&1; echo "IMAGE_CMP_RC=$?"
cmp "$O1/vmlinux" "$O2/vmlinux" > "$OUT/vmlinux-cmp.txt" 2>&1; echo "VMLINUX_CMP_RC=$?"
cmp "$OUT/Image-1.gz" "$OUT/Image-2.gz" > "$OUT/imagegz-cmp.txt" 2>&1; echo "IMAGEGZ_CMP_RC=$?"
echo "KEY_SHA_DIFF:"; diff "$OUT/key-1.sha" "$OUT/key-2.sha" || true
echo "MODULE_SHA_DIFF:"; diff "$OUT/modules-1.sha" "$OUT/modules-2.sha" || true
echo "DONE_E014"