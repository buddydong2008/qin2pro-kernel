#!/system/bin/sh
# E-077: runtime-diagnostic platform/noirq suspend marker for clean E-056 A/B.
# Usage on device (detached):
#   adb -s qin2pro shell 'nohup sh /data/local/tmp/e077_platform_diag_marker.sh >/dev/null 2>&1 &'
# After forced reboot inspect /data/local/tmp/e077_platform_diag_marker.txt:
#   only START -> kernel did not return from echo mem (hang in suspend/resume)
#   RETURNED   -> echo mem returned; dmesg tail appended (look for USB/adbd resume)
MARK=${1:-/data/local/tmp/e077_platform_diag_marker.txt}
CS=/sys/module/printk/parameters/console_suspend
PT=/sys/power/pm_print_times
log_state() {
  echo "$1 date=$(date) uptime=$(cat /proc/uptime) pm_test=$(cat /sys/power/pm_test 2>/dev/null) console_suspend=$(cat $CS 2>/dev/null) pm_print_times=$(cat $PT 2>/dev/null)" >> "$MARK"
}
echo "START $0" > "$MARK"
log_state START
echo "cmdline=$(cat /proc/cmdline 2>/dev/null)" >> "$MARK"
echo "uname=$(uname -a 2>/dev/null)" >> "$MARK"
echo "-- lsmod --" >> "$MARK"
lsmod >> "$MARK" 2>&1
echo "-- mounts (vendor|firmware) --" >> "$MARK"
mount | grep -E 'vendor|firmware' >> "$MARK" 2>&1
OLD_CS=$(cat $CS 2>/dev/null)
OLD_PT=$(cat $PT 2>/dev/null)
if [ -w $CS ]; then echo 0 > $CS 2>>"$MARK"; fi
if [ -w $PT ]; then echo 1 > $PT 2>>"$MARK"; fi
log_state ARMED
sync
echo platform > /sys/power/pm_test
echo mem > /sys/power/state
RC=$?
log_state "RETURNED rc=$RC"
echo none > /sys/power/pm_test 2>>"$MARK"
if [ -n "$OLD_CS" ]; then echo "$OLD_CS" > $CS 2>>"$MARK"; fi
if [ -n "$OLD_PT" ]; then echo "$OLD_PT" > $PT 2>>"$MARK"; fi
log_state RESTORED
echo "-- dmesg tail 200 --" >> "$MARK"
dmesg | tail -n 200 >> "$MARK" 2>&1
sync
