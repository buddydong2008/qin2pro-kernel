#!/bin/sh
# p4-android-baseline.sh — collect Android-environment P4 baseline evidence over adb.
# Usage: sh scripts/p4-android-baseline.sh [-s SERIAL] [-o OUTDIR]
# Requires: adb on PATH or ADB env var; device booted to Android with adb authorized.
# Read-only: never writes partitions, never clears credentials, never clears lock.
set -u
ADB="${ADB:-adb}"
SERIAL=""
OUTDIR=""
while [ $# -gt 0 ]; do
  case "$1" in
    -s) SERIAL="$2"; shift 2;;
    -o) OUTDIR="$2"; shift 2;;
    -h|--help) sed -n '2,7p' "$0"; exit 0;;
    *) echo "unknown arg: $1" >&2; exit 2;;
  esac
done
if [ -n "$SERIAL" ]; then A="$ADB -s $SERIAL"; else A="$ADB"; fi
if [ -z "$OUTDIR" ]; then OUTDIR="logs/p4/$(date +%Y%m%d-%H%M%S)"; fi
mkdir -p "$OUTDIR" || exit 1
log() { echo "=== $1" >> "$OUTDIR/p4-baseline.txt"; }
run() { log "$1"; eval "$2" >> "$OUTDIR/p4-baseline.txt" 2>&1; }
: > "$OUTDIR/p4-baseline.txt"

log "meta"
{ date '+%Y-%m-%d %H:%M:%S %z'; $A get-state; $A shell getprop ro.build.version.release; $A shell getprop ro.product.name; $A shell uname -a; } >> "$OUTDIR/p4-baseline.txt" 2>&1

log "keyguard (read-only; do NOT guess pattern)"
$A shell dumpsys lock_settings 2>/dev/null | grep -E 'CredentialType|mSeparate' >> "$OUTDIR/p4-baseline.txt" 2>&1
$A shell dumpsys window 2>/dev/null | grep -oE 'mDreamingLockscreen=[a-z]+|isKeyguardShowing=[a-z]+' >> "$OUTDIR/p4-baseline.txt" 2>&1
$A shell dumpsys power 2>/dev/null | grep -E 'mWakefulness=' | head -2 >> "$OUTDIR/p4-baseline.txt" 2>&1

log "wlan"
$A shell cmd wifi status 2>&1 | head -6 >> "$OUTDIR/p4-baseline.txt"
$A shell cmd wifi start-scan 2>&1 | head -2 >> "$OUTDIR/p4-baseline.txt"
sleep 5
$A shell cmd wifi list-scan-results 2>&1 | head -8 >> "$OUTDIR/p4-baseline.txt"
$A shell cat /proc/net/wireless 2>&1 | head -5 >> "$OUTDIR/p4-baseline.txt"

log "bluetooth"
$A shell dumpsys bluetooth_manager 2>&1 | grep -E 'enabled:|state:|address:|Name:' | head -6 >> "$OUTDIR/p4-baseline.txt"

log "sensors"
$A shell dumpsys sensorservice 2>&1 | grep -E 'Total [0-9]+ h/w sensors' | head -2 >> "$OUTDIR/p4-baseline.txt"
$A shell dumpsys sensorservice 2>&1 | sed -n '/Recent Sensor events/,/Active sensors/p' | head -20 >> "$OUTDIR/p4-baseline.txt"

log "input devices"
$A shell getevent -p 2>&1 | grep -E 'add device|name:|ABS \(0003\): 0035|ABS \(0003\): 0036' | head -20 >> "$OUTDIR/p4-baseline.txt"
$A shell "su -c 'grep -E \"^N: Name=|^S: Sysfs=\" /proc/bus/input/devices'" 2>&1 | head -20 >> "$OUTDIR/p4-baseline.txt"

log "camera"
$A shell dumpsys media.camera 2>&1 | grep -E 'Number of camera devices|Camera Provider HAL|HAL device|Facing:|Orientation:|Has a flash unit' | head -8 >> "$OUTDIR/p4-baseline.txt"
$A shell dumpsys media.camera 2>&1 | grep -A1 -E 'pixelArraySize|activeArraySize|sensitivityRange|exposureTimeRange' | head -12 >> "$OUTDIR/p4-baseline.txt"

log "vibrator"
$A shell dumpsys vibrator 2>&1 | head -12 >> "$OUTDIR/p4-baseline.txt"

log "audio services"
$A shell getprop 2>&1 | grep -E 'init.svc.audioserver|init.svc.vendor.audio-hal' >> "$OUTDIR/p4-baseline.txt"
$A shell dumpsys media.audio_flinger 2>&1 | grep -E 'Output thread|numTracks' | head -8 >> "$OUTDIR/p4-baseline.txt"

log "suspend"
$A shell "su -c 'cat /sys/power/state; cat /sys/kernel/debug/suspend_stats | head -4; cat /sys/power/wake_lock'" >> "$OUTDIR/p4-baseline.txt" 2>&1
$A shell "su -c 'dmesg | grep -E \"PM:[[:space:]]|suspend[[:space:]]OK\" | tail -6'" >> "$OUTDIR/p4-baseline.txt" 2>&1

log "thermal/battery"
$A shell dumpsys battery 2>&1 | grep -E 'level|temperature|voltage|status' | head -6 >> "$OUTDIR/p4-baseline.txt"

echo "wrote $OUTDIR/p4-baseline.txt"
echo "note: camera capture and AudioFlinger playback require the device to be UNLOCKED by the user; this script stays read-only."
