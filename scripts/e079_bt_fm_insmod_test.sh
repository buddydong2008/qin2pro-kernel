#!/system/bin/sh
# E-079: BT/FM module load-only test for E-056 TWRP (prepared offline; NOT RUN yet).
# Usage: adb -s qin2pro shell 'sh /data/local/tmp/e079_bt_fm_insmod_test.sh /data/local/tmp/e079_run'
# Prerequisite: /data/local/tmp/e078/sprdbt_tty.ko and sprd_fm.ko are the E-078 modules
# (sha256 6fbae4f7... and df84fb7a...), NOT the vendor modules. Does NOT toggle rfkill/FM.
OUT=${1:-/data/local/tmp/e079_run}
MODDIR=${MODDIR:-/data/local/tmp/e078}
mkdir -p "$OUT" || exit 1
: > "$OUT/result.txt"
p() { echo "$*"; echo "$*" >> "$OUT/result.txt"; }
snap() {
  p "--- $1 ---"
  shift
  "$@" 2>&1 | tee -a "$OUT/result.txt"
}
p "=== E-079 BT/FM insmod test $(date) ==="
p "OUT=$OUT MODDIR=$MODDIR"
snap uname uname -a
snap cmdline cat /proc/cmdline
snap pm_test cat /sys/power/pm_test
snap loaded_before sh -c "grep -E '^(sprdwl_ng|sprdbt_tty|sprd_fm) ' /proc/modules || echo NONE"
snap modules_files sh -c "ls -l $MODDIR/sprdbt_tty.ko $MODDIR/sprd_fm.ko 2>&1"
snap rfkill_before sh -c "for d in /sys/class/rfkill/rfkill*; do [ -d \"\$d\" ] || continue; echo \"\$d name=\$(cat \$d/name 2>/dev/null) type=\$(cat \$d/type 2>/dev/null) state=\$(cat \$d/state 2>/dev/null) soft=\$(cat \$d/soft 2>/dev/null)\"; done"
snap dev_before sh -c "ls -l /dev/fm /dev/ttyBT* 2>&1 || true"

if [ ! -f "$MODDIR/sprdbt_tty.ko" ] || [ ! -f "$MODDIR/sprd_fm.ko" ]; then
  p "RESULT=ABORT missing module files"
  exit 2
fi

insmod "$MODDIR/sprdbt_tty.ko" > "$OUT/bt_insmod.log" 2>&1
BT_RC=$?
p "BT_INSMOD_RC=$BT_RC $(cat "$OUT/bt_insmod.log")"
sleep 1
insmod "$MODDIR/sprd_fm.ko" > "$OUT/fm_insmod.log" 2>&1
FM_RC=$?
p "FM_INSMOD_RC=$FM_RC $(cat "$OUT/fm_insmod.log")"
sleep 1

dmesg > "$OUT/dmesg_after.txt" 2>&1
dmesg 2>&1 | grep -iE 'stty|bluetooth|rfkill|marlin|wcn|sprd_fm|sprd-fm|fm:|fm_|register notifier|probe' | tail -n 120 > "$OUT/dmesg_filtered.txt"
p "dmesg_after_bytes=$(wc -c < "$OUT/dmesg_after.txt") dmesg_filtered_bytes=$(wc -c < "$OUT/dmesg_filtered.txt")"
p "--- dmesg_filtered (last 60) ---"
tail -n 60 "$OUT/dmesg_filtered.txt" | tee -a "$OUT/result.txt"

snap loaded_after sh -c "grep -E '^(sprdwl_ng|sprdbt_tty|sprd_fm) ' /proc/modules || echo NONE"
snap rfkill_after sh -c "for d in /sys/class/rfkill/rfkill*; do [ -d \"\$d\" ] || continue; echo \"\$d name=\$(cat \$d/name 2>/dev/null) type=\$(cat \$d/type 2>/dev/null) state=\$(cat \$d/state 2>/dev/null) soft=\$(cat \$d/soft 2>/dev/null)\"; done"
snap platform_devs sh -c "ls -l /sys/bus/platform/devices/wcn_bt /sys/bus/platform/devices/wcn_fm 2>&1; echo driver_bt=\$(readlink /sys/bus/platform/devices/wcn_bt/driver 2>/dev/null); echo driver_fm=\$(readlink /sys/bus/platform/devices/wcn_fm/driver 2>/dev/null)"
snap tty_nodes sh -c "ls -l /sys/class/tty/ttyBT* /dev/ttyBT* 2>&1 || true"
snap misc_fm sh -c "cat /sys/class/misc/fm/dev 2>&1; ls -l /dev/fm 2>&1; grep -w fm /proc/misc 2>&1 || true"
snap interrupts sh -c "grep -iE 'wcn|sipc|marlin|sprd' /proc/interrupts | head -n 40"
p "RESULT BT_INSMOD=$BT_RC FM_INSMOD=$FM_RC"
p "NOTE: modules left loaded if rc=0; recover clean state by reboot (BT stty_remove lacks rfkill cleanup)."
sync
exit 0
