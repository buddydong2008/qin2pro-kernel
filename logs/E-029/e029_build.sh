#!/bin/bash
set -uo pipefail
ROOT="$PROJECT_ROOT"; CLEAN="$ROOT/clean-e029"; OUT="$PROJECT_OUT/e029-pramboot"; E="$PROJECT_OUT/E-029"
P="$ROOT/patches-e013"; P4="$ROOT/patches-e017"; P5="$ROOT/patches-e025"; P8="$ROOT/patches-e028"; P9="$ROOT/patches-e029"; T="$ROOT/toolchain/aarch64-linux-android-4.9"
export ARCH=arm64
export CROSS_COMPILE="$T/bin/aarch64-linux-android-"
export KBUILD_BUILD_TIMESTAMP="2026-12-21 00:00:00 UTC"
export KBUILD_BUILD_USER="builder"
export KBUILD_BUILD_HOST="qin2pro-build"
export KBUILD_BUILD_VERSION=1
mkdir -p "$E"
cd "$PROJECT_SRC" || exit 1
git -c core.protectNTFS=false worktree remove --force "$CLEAN" >/dev/null 2>&1 || true
rm -rf "$CLEAN" "$OUT" "$E"
mkdir -p "$E"
git -c core.protectNTFS=false worktree add --detach "$CLEAN" 02656cbf2b9dfde4bbfc8fe584a02e25943d2144 > "$E/worktree-add.log" 2>&1 || { echo WORKTREE_FAIL; cat "$E/worktree-add.log"; exit 1; }
cd "$CLEAN" || exit 1
for p in 0001-arm64-dts-sprd-qin2pro-board-and-touch-config.patch 0002-sound-soc-codecs-add-aw87339-driver.patch 0003-e010-aw87339-receiver-and-board-hook.patch; do git apply --whitespace=nowarn "$P/$p" || { echo PATCH_FAIL:$p; exit 1; }; echo APPLIED:$p; done
git apply --whitespace=nowarn "$P4/0004-aw87339-restore-chained-firmware-loading.patch" || { echo PATCH_FAIL:0004; exit 1; }; echo APPLIED:0004
for p in 0005-fts-v22-enable-auto-lic-upgrade.patch 0006-fts-v22-add-ft8006p-support-and-export-crc16.patch 0007-fts-v22-align-stock-resume-work-and-features.patch; do git apply --whitespace=nowarn "$P5/$p" || { echo PATCH_FAIL:$p; exit 1; }; echo APPLIED:$p; done
git apply --whitespace=nowarn "$P8/0008-fts-v22-add-ft8006p-chip-config-and-mapping.patch" || { echo PATCH_FAIL:0008; exit 1; }; echo APPLIED:0008
git apply --whitespace=nowarn "$P9/0009-fts-v22-use-stock-match-ft8006p-pramboot-v1-3.patch" || { echo PATCH_FAIL:0009; exit 1; }; echo APPLIED:0009
cp arch/arm64/configs/qin2pro_aw87339_defconfig arch/arm64/configs/qin2pro_fts_v22_defconfig
sed -i 's/^# CONFIG_TOUCHSCREEN_FTS_V2_2 is not set$/CONFIG_TOUCHSCREEN_FTS_V2_2=y/; s/^CONFIG_TOUCHSCREEN_FTS_V3=y$/# CONFIG_TOUCHSCREEN_FTS_V3 is not set/' arch/arm64/configs/qin2pro_fts_v22_defconfig
grep -n 'FT8006P_Pramboot_V1.3_20180921' drivers/input/touchscreen/zte_touchscreen/focaltech_touch_V2_2/focaltech_flash/focaltech_upgrade_ft8006p.c > "$E/pramboot-include-after.txt"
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
"$CROSS_COMPILE"nm -S "$OUT/vmlinux" | grep -E ' pb_file_ft8006p$' > "$E/pramboot-symbol-size.txt" || true
grep -E ' [tT] fts_' "$E/vmlinux.nm" | sort -k3 > "$E/fts-symbols.txt"
echo FTS_TEXT_SYMBOLS=$(wc -l < "$E/fts-symbols.txt")
ADDR=$(awk '$3=="fts_get_chip_types.isra.3"{print $1}' "$E/vmlinux.nm")
echo CHIP_TYPES_ADDR=$ADDR
if [ -n "$ADDR" ]; then "$CROSS_COMPILE"objdump -d --start-address=$((0x$ADDR)) --stop-address=$((0x$ADDR + 0x400)) "$OUT/vmlinux" > "$E/chip_types_disasm_range.txt" 2> "$E/objdump_range.err" || true; fi
grep -n '0x86\|0x22\|0x11\|0x8622\|0x86220811' "$E/chip_types_disasm_range.txt" | head -40 > "$E/chip_types_disasm_grep.txt" || true
cat > "$E/extract_pramboot.py" <<'PY'
import struct,sys,hashlib
elf=sys.argv[1]; sym=sys.argv[2]; out=sys.argv[3]
d=open(elf,'rb').read()
e_phoff=struct.unpack_from('<Q',d,0x20)[0]; es=struct.unpack_from('<H',d,0x36)[0]; n=struct.unpack_from('<H',d,0x38)[0]
segs=[]
for i in range(n):
    off=e_phoff+i*es; p_type,p_flags,p_offset,p_vaddr,p_paddr,p_filesz,p_memsz,p_align=struct.unpack_from('<IIQQQQQQ',d,off)
    if p_type==1: segs.append((p_vaddr,p_vaddr+p_filesz,p_offset,p_filesz))
line=open(sym).read().strip().split()
addr=int(line[0],16); size=int(line[1],16)
for a,b,o,s in segs:
    if a<=addr and addr+size<=b:
        data=d[o+addr-a:o+addr-a+size]; open(out,'wb').write(data)
        print('pramboot_addr=%#x pramboot_size=%d sha256=%s first16=%s last16=%s'%(addr,size,hashlib.sha256(data).hexdigest(),data[:16].hex(),data[-16:].hex())); break
else: raise SystemExit('not mapped')
PY
if [ -s "$E/pramboot-symbol-size.txt" ]; then python3 "$E/extract_pramboot.py" "$OUT/vmlinux" "$E/pramboot-symbol-size.txt" "$E/candidate_pramboot_ft8006p.bin" > "$E/pramboot_candidate.txt" 2>&1 || true; fi
find "$OUT" -name '*.ko' -printf '%p\n' | sort > "$E/modules-list.txt"
while read ko; do modinfo "$ko" 2>/dev/null | grep -E '^(vermagic|filename):'; sha256sum "$ko"; done < "$E/modules-list.txt" > "$E/modules-info.txt"
sha256sum "$E/Image" "$E/Image.gz" "$OUT/vmlinux" "$E/resolved.config" > "$E/sha256sums.txt"
cat "$E/pramboot-symbol-size.txt" "$E/pramboot_candidate.txt" "$E/chip_types_disasm_grep.txt" "$E/sha256sums.txt"
echo E029_DONE