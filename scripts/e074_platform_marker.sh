#!/system/bin/sh
# E-074 follow-up: run pm_test=platform with a persistent post-return marker.
# Usage on device (detached): nohup sh /data/local/tmp/e074_platform_marker.sh >/dev/null 2>&1 &
# After a forced reboot inspect /data/local/tmp/e074_resume_marker.txt:
#   START only  -> kernel never returned from echo mem (hang in suspend/resume)
#   RETURNED    -> echo mem returned; inspect appended dmesg tail
MARK=/data/local/tmp/e074_resume_marker.txt
echo "START date=$(date) uptime=$(cat /proc/uptime) pm_test=$(cat /sys/power/pm_test)" > "$MARK"
echo platform > /sys/power/pm_test
echo mem > /sys/power/state
RC=$?
echo "RETURNED rc=$RC date=$(date) uptime=$(cat /proc/uptime) pm_test=$(cat /sys/power/pm_test)" >> "$MARK"
dmesg | tail -n 60 >> "$MARK"
sync
