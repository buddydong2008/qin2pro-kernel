#!/system/bin/sh
# Runs at late_start. Waits for Android boot completion, then requires a
# stability window before clearing the failed-boot counter.

RESCUE_DIR=/data/adb/qin2pro-rescue
COUNT_FILE=$RESCUE_DIR/boot_count
LOG_FILE=$RESCUE_DIR/rescue.log
STABLE_SECONDS=${QIN2PRO_RESCUE_STABLE_SECONDS:-60}
GETPROP=/system/bin/getprop
[ -x "$GETPROP" ] || GETPROP=getprop

log() {
  echo "$(date '+%Y-%m-%d %H:%M:%S') [service] $*" >> "$LOG_FILE" 2>/dev/null
}

[ -d "$RESCUE_DIR" ] || exit 0

i=0
while [ "$i" -lt 240 ]; do
  [ "$($GETPROP sys.boot_completed 2>/dev/null)" = "1" ] && break
  sleep 1
  i=$((i + 1))
done

if [ "$i" -ge 240 ]; then
  log "sys.boot_completed not reached within 240s; keeping counter"
  exit 0
fi

sleep "$STABLE_SECONDS"
if [ "$($GETPROP sys.boot_completed 2>/dev/null)" = "1" ]; then
  echo 0 > "$COUNT_FILE"
  log "boot completed and stable for ${STABLE_SECONDS}s; counter reset"
else
  log "boot_completed lost during stability window; keeping counter"
fi
