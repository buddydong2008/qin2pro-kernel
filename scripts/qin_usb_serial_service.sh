#!/system/bin/sh
# Qin 2 Pro: persist USB gadget serial number for Windows adb.
# Installed at /data/adb/service.d/92-qin-usb-serial.sh (Magisk late_start service).
# Remove this file to revert.

LOG=/data/local/tmp/qin_usb_serial_persist.log
log() { echo "$(date '+%m-%d %H:%M:%S') $*" >> "$LOG" 2>/dev/null; }

SN="$(getprop ro.serialno)"
[ -n "$SN" ] || { log 'ro.serialno empty'; exit 0; }
G=/config/usb_gadget/g1
S=$G/strings/0x409/serialnumber

# Wait for boot and USB gadget configfs to be ready.
i=0
while [ $i -lt 180 ]; do
  if [ "$(getprop sys.boot_completed)" = "1" ] && [ -e "$S" ] && [ -d "$G" ]; then
    break
  fi
  i=$((i+1)); sleep 1
done
[ -e "$S" ] || { log 'serialnumber node missing'; exit 0; }

# Wait until the framework has bound a UDC, so an unbind/rebind is meaningful.
i=0
while [ $i -lt 30 ]; do
  [ -n "$(cat "$G/UDC" 2>/dev/null)" ] && break
  i=$((i+1)); sleep 1
done

CUR="$(cat "$S" 2>/dev/null)"
if [ "$CUR" = "$SN" ]; then
  log "serial already set"
  exit 0
fi

printf '%s' "$SN" > "$S" || { log 'write serialnumber failed'; exit 1; }
log "serialnumber written (len $(printf '%s' "$SN" | wc -c))"

# Force re-enumeration; Android framework normally re-binds immediately.
echo > "$G/UDC" 2>>"$LOG"
i=0
while [ $i -lt 10 ]; do
  [ -n "$(cat "$G/UDC" 2>/dev/null)" ] && break
  i=$((i+1)); sleep 1
done
if [ -z "$(cat "$G/UDC" 2>/dev/null)" ]; then
  UDC=$(ls /sys/class/udc 2>/dev/null | head -n 1)
  [ -n "$UDC" ] && printf '%s\n' "$UDC" > "$G/UDC" 2>>"$LOG"
fi
log "done UDC=$(cat "$G/UDC" 2>/dev/null)"
