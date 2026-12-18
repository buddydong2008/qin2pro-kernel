#!/usr/bin/env bash
# capture-device.sh — Qin 2 Pro 只读取证采集（不写设备、不 root、不采集个人数据）
# 用法: scripts/capture-device.sh [-s SERIAL] [-o OUTDIR]
# 输出: OUTDIR（默认 logs/capture-<UTC时间戳>）/ 下每项一个 .txt + SHA256SUMS + REDACTION-NOTES.txt
# 约束: 仅执行 adb shell 只读命令；所有输出经 sed 脱敏（序列号/MAC/IMEI 形态串替换为 <REDACTED>）。
set -u
SERIAL=""
OUT=""
while getopts "s:o:" opt; do
  case "$opt" in
    s) SERIAL="$OPTARG" ;;
    o) OUT="$OPTARG" ;;
    *) : ;;
  esac
done
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
if [ -z "$OUT" ]; then OUT="$ROOT/logs/capture-$(date -u +%Y%m%dT%H%M%SZ)"; fi
mkdir -p "$OUT/raw"
if [ -n "$SERIAL" ]; then ADB="adb -s $SERIAL"; else ADB="adb"; fi
if ! command -v adb >/dev/null 2>&1; then echo "adb not found" >&2; exit 127; fi
STATE="$($ADB get-state 2>&1 | head -1)"
echo "adb state: $STATE" | tee "$OUT/00-state.txt"
if [ "$STATE" != "device" ]; then echo "device not in 'device' state; aborting (no writes performed)" | tee -a "$OUT/00-state.txt"; exit 1; fi

# 脱敏：MAC、8-16 位纯数字串、敏感键值
redact() {
  sed -E \
    -e 's/([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}/<MAC-REDACTED>/g' \
    -e 's/([0-9]{8,16})/<NUM-REDACTED>/g' \
    -e 's/(serialno|serial|android_id|imei|meid|iccid|wifi_mac|bt_mac)([=: ]+)[^ ]+/\1\2<REDACTED>/Ig'
}
save() { # save NAME COMMAND...
  local name="$1"; shift
  { echo "### cmd: $*"; "$@"; echo "### exit: $?"; } 2>&1 | redact > "$OUT/raw/$name.txt"
}

save uname sh -c 'uname -a'
save proc_version sh -c 'cat /proc/version'
save proc_cmdline sh -c 'cat /proc/cmdline'
save proc_cpuinfo sh -c 'cat /proc/cpuinfo'
save proc_partitions sh -c 'cat /proc/partitions'
save proc_mounts sh -c 'cat /proc/mounts'
save proc_modules sh -c 'cat /proc/modules'
save proc_devices sh -c 'cat /proc/devices'
save proc_interrupts sh -c 'cat /proc/interrupts'
save proc_iomem sh -c 'cat /proc/iomem'
save proc_bus_input sh -c 'cat /proc/bus/input/devices'
save proc_uptime sh -c 'cat /proc/uptime'
save by_name sh -c 'ls -l /dev/block/by-name'
save block_devices sh -c 'ls -l /dev/block'
save getprop sh -c 'getprop'
save boot_props sh -c 'getprop | grep -E "^\[(ro\.boot|ro\.product|ro\.build|ro\.hardware|ro\.treble|ro\.debuggable|ro\.secure|ro\.crypto|sys\.boot|persist\.sys\.usb)"'
save i2c_devices sh -c 'ls -l /sys/bus/i2c/devices 2>&1'
save i2c_device_names sh -c 'for d in /sys/bus/i2c/devices/*; do echo "== $d"; cat $d/name 2>/dev/null; done'
save input_devices sh -c 'ls -l /sys/class/input 2>&1'
save dt_base sh -c 'find /sys/firmware/devicetree/base -maxdepth 2 2>&1'
save dt_model sh -c 'cat /sys/firmware/devicetree/base/model 2>&1; echo; cat /sys/firmware/devicetree/base/compatible 2>&1 | tr "\0" " "'
save dt_compat sh -c 'find /sys/firmware/devicetree/base -name compatible -maxdepth 4 2>/dev/null | head -200 | while read f; do echo "$f: $(tr "\0" " " < $f)"; done'
save config_gz sh -c 'ls -l /proc/config.gz 2>&1; (zcat /proc/config.gz 2>&1 | head -5)'
save dmesg_tail sh -c 'dmesg 2>&1 | tail -400'
save dmesg_head sh -c 'dmesg 2>&1 | head -200'
save sys_block sh -c 'for b in /sys/block/mmcblk*; do echo "== $b"; cat $b/size 2>/dev/null; cat $b/device/name 2>/dev/null; done'
save sys_soc sh -c 'ls /sys/devices/soc0 2>&1; cat /sys/devices/soc0/machine 2>/dev/null; echo; cat /sys/devices/soc0/family 2>/dev/null'
save modules_dir sh -c 'ls -l /vendor/lib/modules /system/lib/modules /lib/modules 2>&1'
save firmware_ls sh -c 'ls -l /vendor/firmware /firmware 2>&1 | head -100'
save usb_gadget sh -c 'ls -l /sys/class/udc /sys/kernel/config/usb_gadget 2>&1'
save power_supply sh -c 'ls /sys/class/power_supply 2>&1; cat /sys/class/power_supply/*/model 2>/dev/null'
save display_sys sh -c 'ls /sys/class/backlight /sys/class/drm 2>&1'

{
  echo "capture_ts_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "redaction=MAC, 8-16位纯数字串, 含serialno/serial/android_id/imei/meid/iccid/wifi_mac/bt_mac键的值 已替换为 <...-REDACTED>"
  echo "note=getprop 原始输出已脱敏后存 raw/getprop.txt；原始未脱敏输出未落盘"
} > "$OUT/REDACTION-NOTES.txt"
( cd "$OUT/raw" && sha256sum *.txt > "$OUT/SHA256SUMS" )
echo "captured into $OUT"
ls "$OUT/raw" | wc -l
