#!/system/bin/sh
# E-080: platform/noirq suspend marker + per-device PM callback logging.
# Intended for the E-080 low-loglevel diagnostic recovery (cmdline: loglevel=0
# no_console_suspend initcall_debug), but safe to run on any TWRP recovery.
# Usage (detached):
#   adb -s qin2pro shell 'nohup sh /data/local/tmp/e080_platform_diag_pstore.sh >/dev/null 2>&1 &'
# Marker: /data/local/tmp/e080_platform_diag.txt (START/ARMED, optional RETURNED).
# If the kernel hangs, reboot into the E-080 recovery via the recovery key combo
# so the boot loglevel stays 0 and the previous pstore console is preserved; then
# run e080_dump_pstore.sh.
MARK=${1:-/data/local/tmp/e080_platform_diag.txt}
OUT=${2:-/data/local/tmp/e080_run}
CS=/sys/module/printk/parameters/console_suspend
PT=/sys/power/pm_print_times
PK=/proc/sys/kernel/printk
DBG=/sys/kernel/debug
mkdir -p "$OUT"
log_state() {
  echo "$1 date=$(date) uptime=$(cat /proc/uptime) pm_test=$(cat /sys/power/pm_test 2>/dev/null) console_suspend=$(cat $CS 2>/dev/null) pm_print_times=$(cat $PT 2>/dev/null) printk=$(cat $PK 2>/dev/null)" >> "$MARK"
}
echo "START $0" > "$MARK"
log_state START
echo "cmdline=$(cat /proc/cmdline 2>/dev/null)" >> "$MARK"
echo "uname=$(uname -a 2>/dev/null)" >> "$MARK"
echo "-- mounts --" >> "$MARK"
mount | grep -E 'vendor|firmware|debugfs|pstore' >> "$MARK" 2>&1
echo "-- lsmod --" >> "$MARK"
lsmod >> "$MARK" 2>&1
if ! grep -q ' /sys/kernel/debug ' /proc/mounts 2>/dev/null; then
  mount -t debugfs none "$DBG" 2>>"$MARK" || echo 'debugfs mount failed' >> "$MARK"
fi
if [ -r "$DBG/pm_genpd/pm_genpd_summary" ]; then
  echo '-- pm_genpd_summary before --' >> "$MARK"
  cat "$DBG/pm_genpd/pm_genpd_summary" >> "$MARK" 2>&1
fi
OLD_CS=$(cat $CS 2>/dev/null)
OLD_PT=$(cat $PT 2>/dev/null)
OLD_PK=$(cat $PK 2>/dev/null)
echo "$OLD_CS" > "$OUT/console_suspend_before.txt"
echo "$OLD_PT" > "$OUT/pm_print_times_before.txt"
echo "$OLD_PK" > "$OUT/printk_before.txt"
if [ -w $CS ]; then echo 0 > $CS 2>>"$MARK"; else echo 'WARN console_suspend not writable' >> "$MARK"; fi
if [ -w $PT ]; then echo 1 > $PT 2>>"$MARK"; else echo 'WARN pm_print_times not writable' >> "$MARK"; fi
# Raise console loglevel to 7 so PM pr_info callback lines reach the pstore console.
echo '7 4 1 7' > $PK 2>>"$MARK"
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
log_state RESTORED
dmesg | tail -n 300 > "$OUT/dmesg_after.txt" 2>&1
echo '-- dmesg tail 300 --' >> "$MARK"
cat "$OUT/dmesg_after.txt" >> "$MARK"
if [ -r "$DBG/pm_genpd/pm_genpd_summary" ]; then
  echo '-- pm_genpd_summary after --' >> "$MARK"
  cat "$DBG/pm_genpd/pm_genpd_summary" >> "$MARK" 2>&1
fi
sync