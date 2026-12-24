#!/system/bin/sh
# E-090: platform/noirq suspend diagnostic for PM-at-KERN_ERR kernel + console_loglevel=4.
# Purpose: with console_loglevel=4 only levels 0-3 reach ramoops console, so pr_info battery/
# deep-sleep spam is dropped while PM calling/returned lines (patched to pr_err in E-090) persist.
# Also disables the 30 s sprd deep-sleep print thread when the debugfs knob exists.
# Marker format is compatible with scripts/e083_parse_pm_pstore.py (START/ARMED/RETURNED/RESTORED).
# Usage (detached):
#   adb -s qin2pro shell "nohup sh /data/local/tmp/e090_platform_diag_pstore_err.sh >/dev/null 2>&1 &"
# Optional env: AUTO_REBOOT_SYSRQ=1 (default 0) triggers sync + sysrq-b ONLY if echo mem returned
# and ConfigFS UDC state (/sys/class/udc/*/state != configured or g1/UDC empty) after wait.
MARK=${1:-/data/local/tmp/e090_platform_diag.txt}
OUT=${2:-/data/local/tmp/e090_run}
AUTO_REBOOT_SYSRQ=${AUTO_REBOOT_SYSRQ:-0}
LOGLEVEL=${LOGLEVEL:-4}
CS=/sys/module/printk/parameters/console_suspend
PT=/sys/power/pm_print_times
PK=/proc/sys/kernel/printk
DBG=/sys/kernel/debug
PTE=$DBG/power/print_thread_enable
mkdir -p "$OUT"
log_state() {
  echo "$1 date=$(date) uptime=$(cat /proc/uptime) pm_test=$(cat /sys/power/pm_test 2>/dev/null) console_suspend=$(cat $CS 2>/dev/null) pm_print_times=$(cat $PT 2>/dev/null) printk=$(cat $PK 2>/dev/null) print_thread_enable=$(cat $PTE 2>/dev/null)" >> "$MARK"
}
snap_usb_wdt() {
  local tag="$1"
  echo "-- usb/wdt $tag --" >> "$MARK"
  if [ -r "$DBG/sprd_wdt/info" ]; then cat "$DBG/sprd_wdt/info" >> "$MARK" 2>&1; fi
  if [ -r /config/usb_gadget/g1/UDC ]; then echo "configfs_g1_udc=$(cat /config/usb_gadget/g1/UDC 2>/dev/null)" >> "$MARK"; fi
  echo "usb_props config=$(getprop sys.usb.config 2>/dev/null) state=$(getprop sys.usb.state 2>/dev/null) ffs_ready=$(getprop sys.usb.ffs.ready 2>/dev/null) ctrl=$(getprop sys.usb.controller 2>/dev/null)" >> "$MARK"
  echo "adbd_pid=$(pidof adbd 2>/dev/null)" >> "$MARK"
  for udc in /sys/class/udc/*/state; do [ -r "$udc" ] && echo "udc $udc=$(cat "$udc" 2>/dev/null)" >> "$MARK"; done
}
echo "START $0" > "$MARK"
log_state START
echo "cmdline=$(cat /proc/cmdline 2>/dev/null)" >> "$MARK"
echo "uname=$(uname -a 2>/dev/null)" >> "$MARK"
echo "-- mounts --" >> "$MARK"
mount | grep -E "vendor|firmware|debugfs|pstore" >> "$MARK" 2>&1
echo "-- lsmod --" >> "$MARK"
lsmod >> "$MARK" 2>&1
if ! grep -q " /sys/kernel/debug " /proc/mounts 2>/dev/null; then
  mount -t debugfs none "$DBG" 2>>"$MARK" || echo "debugfs mount failed" >> "$MARK"
fi
if [ -r "$DBG/pm_genpd/pm_genpd_summary" ]; then
  echo "-- pm_genpd_summary before --" >> "$MARK"
  cat "$DBG/pm_genpd/pm_genpd_summary" >> "$MARK" 2>&1
fi
snap_usb_wdt before
OLD_CS=$(cat $CS 2>/dev/null)
OLD_PT=$(cat $PT 2>/dev/null)
OLD_PK=$(cat $PK 2>/dev/null)
OLD_PTE=$(cat $PTE 2>/dev/null)
echo "$OLD_CS" > "$OUT/console_suspend_before.txt"
echo "$OLD_PT" > "$OUT/pm_print_times_before.txt"
echo "$OLD_PK" > "$OUT/printk_before.txt"
echo "$OLD_PTE" > "$OUT/print_thread_enable_before.txt"
if [ -w $CS ]; then echo 0 > $CS 2>>"$MARK"; else echo "WARN console_suspend not writable" >> "$MARK"; fi
if [ -w $PT ]; then echo 1 > $PT 2>>"$MARK"; else echo "WARN pm_print_times not writable" >> "$MARK"; fi
if [ -n "$OLD_PTE" ] && [ -w "$PTE" ]; then echo 0 > "$PTE" 2>>"$MARK"; else echo "WARN print_thread_enable absent or not writable" >> "$MARK"; fi
echo "$LOGLEVEL 4 1 7" > $PK 2>>"$MARK"
log_state ARMED
sync
echo platform > /sys/power/pm_test
echo mem > /sys/power/state
RC=$?
log_state "RETURNED rc=$RC"
echo none > /sys/power/pm_test 2>>"$MARK"
if [ -n "$OLD_CS" ]; then echo "$OLD_CS" > $CS 2>>"$MARK"; fi
if [ -n "$OLD_PT" ]; then echo "$OLD_PT" > $PT 2>>"$MARK"; fi
if [ -n "$OLD_PK" ]; then echo "$OLD_PK" > $PK 2>>"$MARK"; fi
if [ -n "$OLD_PTE" ]; then echo "$OLD_PTE" > "$PTE" 2>>"$MARK"; fi
log_state RESTORED
snap_usb_wdt after
dmesg | tail -n 300 > "$OUT/dmesg_after.txt" 2>&1
echo "-- dmesg tail 300 --" >> "$MARK"
cat "$OUT/dmesg_after.txt" >> "$MARK"
if [ -r "$DBG/pm_genpd/pm_genpd_summary" ]; then
  echo "-- pm_genpd_summary after --" >> "$MARK"
  cat "$DBG/pm_genpd/pm_genpd_summary" >> "$MARK" 2>&1
fi
sync
if [ "$AUTO_REBOOT_SYSRQ" = "1" ]; then
  sleep 5
  UDC_PATH=/sys/class/udc/musb-hdrc.0.auto/state
  if [ ! -r "$UDC_PATH" ]; then
    for u in /sys/class/udc/*/state; do [ -r "$u" ] && UDC_PATH="$u" && break; done
  fi
  UDC_ST=$(cat "$UDC_PATH" 2>/dev/null)
  G1_UDC=$(cat /config/usb_gadget/g1/UDC 2>/dev/null)
  echo "SELFHEAL_CHECK udc_path=$UDC_PATH udc_state=$UDC_ST g1_udc=$G1_UDC" >> "$MARK"
  sync
  if [ "$UDC_ST" != "configured" ] || [ -z "$G1_UDC" ]; then
    if [ -w /proc/sysrq-trigger ]; then
      echo "SELFHEAL_SYSRQ_B triggering" >> "$MARK"
      sync
      echo b > /proc/sysrq-trigger
    fi
  fi
fi
