#!/system/bin/sh
# e112_platform_adb_probe.sh — discriminate H-101: after a platform resume, is adbd alive but
# no longer serving (stale FunctionFS endpoints), and does a UDC rebind revive the SAME adbd pid?
# MUST run detached:
#   adb -s qin2pro shell 'nohup sh /data/local/tmp/e112_platform_adb_probe.sh >/dev/null 2>&1 &'
# Then from the host poll: adb devices -l   (expect the link to drop during platform resume and
# come back after the script's rebuild step).
MARK=/data/local/tmp/e112_marker.txt
OUT=/data/local/tmp/e112_run
UDC=/config/usb_gadget/g1/UDC
mkdir -p "$OUT"
say(){ echo "$*" >> "$MARK"; }
snap(){
  tag="$1"
  pid=$(pidof adbd 2>/dev/null)
  svc=$(getprop init.svc.adbd 2>/dev/null)
  ready=$(getprop sys.usb.ffs.ready 2>/dev/null)
  st=$(getprop sys.usb.state 2>/dev/null)
  udc=$(cat "$UDC" 2>/dev/null)
  ffs=$(ls /dev/usb-ffs/adb 2>/dev/null | tr '\n' ',')
  say "$tag uptime=$(cut -d' ' -f1 /proc/uptime) adbd_pid=$pid init.svc.adbd=$svc ffs.ready=$ready usb.state=$st udc=$udc ffs_dir=$ffs"
  dmesg 2>/dev/null | grep -iE 'adbd|ffs|functionfs|unbind function' | tail -n 12 >> "$OUT/dmesg_$tag.txt"
}
say "START date=$(date) pm_test=$(cat /sys/power/pm_test)"
snap BEFORE
echo platform > /sys/power/pm_test
u0=$(cut -d' ' -f1 /proc/uptime)
echo mem > /sys/power/state
rc=$?
u1=$(cut -d' ' -f1 /proc/uptime)
say "RETURNED rc=$rc UP0=$u0 UP1=$u1 pm_test=$(cat /sys/power/pm_test)"
sleep 2
snap AFTER_RESUME
say "REBIND_START udc_before=$(cat $UDC 2>/dev/null)"
echo '' > "$UDC" 2>>"$OUT/rebind.err"
sleep 1
echo musb-hdrc.0.auto > "$UDC" 2>>"$OUT/rebind.err"
sleep 2
snap AFTER_REBIND
echo none > /sys/power/pm_test
snap RESTORED
say "DONE uptime=$(cut -d' ' -f1 /proc/uptime)"
sync
