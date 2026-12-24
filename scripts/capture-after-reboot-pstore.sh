#!/usr/bin/env bash
# Read-only capture after a forced reboot following E-074 pm_test platform.
# Usage: capture-after-reboot-pstore.sh [OUTDIR] [SERIAL]
# Works on E-056 TWRP (root shell, serial qin2pro) or Android GSI (su -c).
set -u
ADB=${ADB:-/c/platform-tools/adb.exe}
OUT=${1:-/c/Users/drq-b/dsh/qin2pro-local/E-074/after_reboot_$(date +%Y%m%d_%H%M%S)}
SER=${2:-}

if [ -z "$SER" ]; then
  for i in $(seq 1 180); do
    SER=$("$ADB" devices -l 2>/dev/null | tr -d '\r' | awk '($2=="device" || $2=="recovery") && ($1=="qin2pro" || $1=="Qin2ProSM2001021418") {print $1; exit}')
    [ -n "$SER" ] && break
    sleep 2
  done
fi
if [ -z "$SER" ]; then echo 'NO_DEVICE'; exit 1; fi
mkdir -p "$OUT" || exit 1
echo "SERIAL=$SER OUT=$OUT" | tee "$OUT/summary.txt"

UID_OUT=$("$ADB" -s "$SER" shell 'id -u' 2>/dev/null | tr -d '\r\n')
if [ "$UID_OUT" = "0" ]; then ISROOT=1; else ISROOT=0; fi
echo "UID=$UID_OUT ISROOT=$ISROOT" >> "$OUT/summary.txt"

cap_shell() { # label, shell-command
  local label="$1" cmd="$2"
  echo "### $label ($cmd)" >> "$OUT/summary.txt"
  if [ "$ISROOT" = "1" ]; then
    "$ADB" -s "$SER" shell "$cmd" 2>&1 | tr -d '\r' >> "$OUT/summary.txt"
  else
    "$ADB" -s "$SER" shell "su -c '$cmd'" 2>&1 | tr -d '\r' >> "$OUT/summary.txt"
  fi
  echo >> "$OUT/summary.txt"
}
cap_cat() { # remote path, local name
  local rp="$1" lf="$OUT/$2"
  if [ "$ISROOT" = "1" ]; then
    "$ADB" -s "$SER" exec-out cat "$rp" > "$lf" 2>"$lf.err"
  else
    "$ADB" -s "$SER" exec-out "su -c 'cat $rp'" > "$lf" 2>"$lf.err"
  fi
}

cap_shell 'uname' 'uname -a'
cap_shell 'cmdline' 'cat /proc/cmdline'
cap_shell 'uptime' 'cat /proc/uptime'
cap_shell 'pm_test' 'cat /sys/power/pm_test'
cap_shell 'pm_state' 'cat /sys/power/state'
cap_shell 'printk' 'cat /proc/sys/kernel/printk'
cap_shell 'pstore_list' 'ls -l /sys/fs/pstore'
cap_shell 'pstore_size' 'du -a /sys/fs/pstore'
cap_shell 'part_hashes' 'sha256sum /dev/block/by-name/recovery /dev/block/by-name/boot /dev/block/by-name/vbmeta'
cap_cat /sys/power/pm_test pm_test.txt
cap_cat /proc/uptime uptime.txt
cap_cat /proc/cmdline cmdline.txt
cap_cat /proc/last_kmsg last_kmsg.txt
cap_cat /sys/fs/pstore/console-ramoops-0 console-ramoops-0.txt
cap_cat /sys/fs/pstore/console-ramoops console-ramoops.txt
cap_cat /sys/fs/pstore/dmesg-ramoops-0 dmesg-ramoops-0.txt
cap_cat /sys/fs/pstore/pmsg-ramoops-0 pmsg-ramoops-0.bin
cap_cat /sys/fs/pstore/ftrace-ramoops-0 ftrace-ramoops-0.txt

# Whole pstore tar as a binary-safe fallback.
if [ "$ISROOT" = "1" ]; then
  "$ADB" -s "$SER" exec-out tar -C /sys/fs/pstore -cf - . > "$OUT/pstore.tar" 2>"$OUT/pstore.tar.err"
else
  "$ADB" -s "$SER" exec-out "su -c 'tar -C /sys/fs/pstore -cf - .'" > "$OUT/pstore.tar" 2>"$OUT/pstore.tar.err"
fi
mkdir -p "$OUT/pstore" && tar -C "$OUT/pstore" -xf "$OUT/pstore.tar" 2>/dev/null || true
cap_cat /sys/kernel/debug/wakeup_sources wakeup_sources.txt
cap_cat /proc/interrupts interrupts.txt
cap_cat /proc/asound/cards asound_cards.txt

# E-083/E-084: copy suspend-test markers from /data/local/tmp (survive reboot).
cap_shell 'tmp_markers' 'ls -l /data/local/tmp/e074_resume_marker.txt /data/local/tmp/e077_platform_diag_marker.txt /data/local/tmp/e080_platform_diag.txt /data/local/tmp/e084_platform_diag.txt /data/local/tmp/e090_platform_diag.txt 2>&1'
cap_cat /data/local/tmp/e074_resume_marker.txt e074_resume_marker.txt
cap_cat /data/local/tmp/e077_platform_diag_marker.txt e077_platform_diag_marker.txt
cap_cat /data/local/tmp/e080_platform_diag.txt e080_platform_diag.txt
cap_cat /data/local/tmp/e080_run/console_suspend_before.txt e080_console_suspend_before.txt
cap_cat /data/local/tmp/e080_run/pm_print_times_before.txt e080_pm_print_times_before.txt
cap_cat /data/local/tmp/e080_run/printk_before.txt e080_printk_before.txt
cap_cat /data/local/tmp/e084_platform_diag.txt e084_platform_diag.txt
cap_cat /data/local/tmp/e084_run/dmesg_after.txt e084_dmesg_after.txt
cap_cat /data/local/tmp/e084_run/console_suspend_before.txt e084_console_suspend_before.txt
cap_cat /data/local/tmp/e084_run/pm_print_times_before.txt e084_pm_print_times_before.txt
cap_cat /data/local/tmp/e084_run/printk_before.txt e084_printk_before.txt
cap_cat /data/local/tmp/e090_platform_diag.txt e090_platform_diag.txt
cap_cat /data/local/tmp/e090_run/dmesg_after.txt e090_dmesg_after.txt
cap_cat /data/local/tmp/e090_run/console_suspend_before.txt e090_console_suspend_before.txt
cap_cat /data/local/tmp/e090_run/pm_print_times_before.txt e090_pm_print_times_before.txt
cap_cat /data/local/tmp/e090_run/printk_before.txt e090_printk_before.txt
cap_cat /data/local/tmp/e090_run/print_thread_enable_before.txt e090_print_thread_enable_before.txt
echo DONE | tee -a "$OUT/summary.txt"
