#!/system/bin/sh
# e107_guard_cycles.sh — verify scripts/udc_adb_guard.sh keeps ADB recoverable across suspend cycles
# Run ONLY as a detached process on the device:
#   adb -s qin2pro shell 'nohup sh /data/local/tmp/e107_guard_cycles.sh >/dev/null 2>&1 &'
# Then poll from the host: adb devices -l  (expect 'qin2pro recovery' to come back within ~3-5 s after each platform resume)
MARK=${MARK:-/data/local/tmp/e107_marker.txt}
OUT=${OUT:-/data/local/tmp/e107_run}
CYCLES=${CYCLES:-3}
GUARD=${GUARD:-/data/local/tmp/udc_adb_guard.sh}
UDC=/config/usb_gadget/g1/UDC
mkdir -p "$OUT"
say(){ echo "$*" >> "$MARK"; }
say "START uptime=$(cut -d' ' -f1 /proc/uptime) pm_test=$(cat /sys/power/pm_test) udc=$(cat $UDC 2>/dev/null)"
if [ -f "$GUARD" ]; then
  nohup sh "$GUARD" >/dev/null 2>&1 &
  GPID=$!
  say "GUARD_STARTED pid=$GPID"
else
  say "GUARD_MISSING $GUARD"
fi
n=1
while [ "$n" -le "$CYCLES" ]; do
  for m in devices platform; do
    echo "$m" > /sys/power/pm_test
    u0=$(cut -d' ' -f1 /proc/uptime)
    echo mem > /sys/power/state
    rc=$?
    u1=$(cut -d' ' -f1 /proc/uptime)
    say "CYCLE=$n MODE=$m RC=$rc UP0=$u0 UP1=$u1"
    sleep 3
    say "AFTER CYCLE=$n MODE=$m udc=$(cat $UDC 2>/dev/null) pm_test=$(cat /sys/power/pm_test)"
  done
  n=$((n+1))
done
echo none > /sys/power/pm_test
if [ -n "$GPID" ]; then kill "$GPID" 2>/dev/null; say "GUARD_STOPPED pid=$GPID"; fi
dmesg | tail -n 200 > "$OUT/dmesg_tail.txt"
[ -f /data/local/tmp/udc_adb_guard.log ] && cp /data/local/tmp/udc_adb_guard.log "$OUT/guard.log"
say "DONE uptime=$(cut -d' ' -f1 /proc/uptime) pm_test=$(cat /sys/power/pm_test) udc=$(cat $UDC 2>/dev/null)"
sync
