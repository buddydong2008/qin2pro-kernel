#!/system/bin/sh
# Qin 2 Pro bootloop rescue (userspace/Magisk layer).
# Runs early in Android boot after /data is mounted. Increments a counter;
# after MAX_BOOTS attempts without a successful boot, writes the Android
# bootloader_message command 'boot-recovery' into misc and reboots.

RESCUE_DIR=/data/adb/qin2pro-rescue
COUNT_FILE=$RESCUE_DIR/boot_count
LOG_FILE=$RESCUE_DIR/rescue.log
MISC=/dev/block/by-name/misc
MAX_BOOTS=${QIN2PRO_RESCUE_MAX_BOOTS:-3}

mkdir -p "$RESCUE_DIR" 2>/dev/null
chmod 700 "$RESCUE_DIR" 2>/dev/null

log() {
  echo "$(date '+%Y-%m-%d %H:%M:%S') [post-fs-data] $*" >> "$LOG_FILE" 2>/dev/null
}

[ -e "$MISC" ] || MISC=/dev/block/platform/soc/soc:ap-ahb/20600000.sdio/by-name/misc

count=0
if [ -f "$COUNT_FILE" ]; then
  raw=$(cat "$COUNT_FILE" 2>/dev/null)
  case "$raw" in
    ''|*[!0-9]*) count=0 ;;
    *) count=$raw ;;
  esac
fi
count=$((count + 1))
log "boot attempt $count/$MAX_BOOTS"

if [ "$count" -lt "$MAX_BOOTS" ]; then
  echo "$count" > "$COUNT_FILE"
  exit 0
fi

log "threshold reached; preparing BCB boot-recovery"
if [ ! -e "$MISC" ]; then
  log "misc device missing: $MISC"
  echo 0 > "$COUNT_FILE"
  exit 0
fi

BACKUP=$RESCUE_DIR/misc.backup
if [ ! -s "$BACKUP" ]; then
  if ! dd if="$MISC" of="$BACKUP" bs=4096 count=256 2>/dev/null; then
    log "backup misc failed; aborting fallback"
    echo 0 > "$COUNT_FILE"
    exit 0
  fi
  chmod 600 "$BACKUP" 2>/dev/null
fi

TMP=$RESCUE_DIR/bcb.tmp
# TWRP toybox dd has conv=notrunc disabled, so build a complete 32-byte
# command field (13 bytes text + 19 NULs) and overwrite the first 32 bytes.
if ! printf 'boot-recovery' > "$TMP" 2>/dev/null; then
  log "create bcb temp failed; aborting fallback"
  echo 0 > "$COUNT_FILE"
  exit 0
fi
if ! dd if=/dev/zero bs=1 count=19 >> "$TMP" 2>/dev/null; then
  log "pad bcb temp failed; aborting fallback"
  rm -f "$TMP"
  echo 0 > "$COUNT_FILE"
  exit 0
fi
if ! dd if="$TMP" of="$MISC" bs=32 count=1 2>/dev/null; then
  log "write misc failed; aborting fallback"
  rm -f "$TMP"
  echo 0 > "$COUNT_FILE"
  exit 0
fi
sync
got=$(dd if="$MISC" bs=1 count=13 2>/dev/null)
rm -f "$TMP"
if [ "$got" = "boot-recovery" ]; then
  log "BCB written and verified; rebooting to recovery"
  echo 0 > "$COUNT_FILE"
  date +%s > "$RESCUE_DIR/fallback_at"
  sync
  SETPROP=/system/bin/setprop
  [ -x "$SETPROP" ] || SETPROP=setprop
  $SETPROP sys.powerctl reboot 2>/dev/null || /system/bin/reboot 2>/dev/null || reboot 2>/dev/null
else
  log "BCB verify failed; got=[$got]"
  echo 0 > "$COUNT_FILE"
fi
