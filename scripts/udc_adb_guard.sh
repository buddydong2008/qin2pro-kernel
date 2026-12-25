#!/system/bin/sh
# udc_adb_guard.sh — device-side guard that restores ADB after system suspend/resume.
# Background (E-102..E-110): after a platform (noirq) resume the kernel does NOT unbind the
# gadget, yet adbd stops serving: host sees 18d1:4ee7 but adb stays offline. Writing '' to
# /config/usb_gadget/g1/UDC then the UDC name back re-delivers FUNCTIONFS_ENABLE and ADB
# returns in 1-3 s, same as a cable replug.
# v2 (E-111): trigger on the resume event itself; the 'unbind function' text only appears when
# a rebind is already being done. Default GUARD_TRIGGER=both watches PM suspend exit (primary)
# and the unbind line (fallback).
# Usage (device, root): nohup sh /data/local/tmp/udc_adb_guard.sh >/dev/null 2>&1 &
if [ -z "$UDC_NAME" ]; then UDC_NAME=musb-hdrc.0.auto; fi
if [ -z "$UDC" ]; then UDC=/config/usb_gadget/g1/UDC; fi
if [ -z "$LOG" ]; then LOG=/data/local/tmp/udc_adb_guard.log; fi
if [ -z "$INTERVAL" ]; then INTERVAL=2; fi
if [ -z "$GUARD_TRIGGER" ]; then GUARD_TRIGGER=both; fi
log(){ echo "$(date) $*" >> "$LOG"; }
rebind(){
  log "rebind: udc_before=$(cat $UDC 2>/dev/null)"
  echo '' > "$UDC" 2>>"$LOG"
  sleep 1
  echo "$UDC_NAME" > "$UDC" 2>>"$LOG"
  sleep 1
  log "rebind done: udc_after=$(cat $UDC 2>/dev/null)"
}
last_unbind(){ dmesg 2>/dev/null | grep "unbind function 'Function FS Gadget'" | tail -n 1; }
last_resume(){ dmesg 2>/dev/null | grep "PM: suspend exit" | tail -n 1; }
log "guard v2 start udc_name=$UDC_NAME interval=$INTERVAL trigger=$GUARD_TRIGGER"
LAST_U=$(last_unbind)
LAST_R=$(last_resume)
log "baseline unbind=[$LAST_U] resume=[$LAST_R]"
while true; do
  if [ "$GUARD_TRIGGER" != "unbind" ]; then
    cur_r=$(last_resume)
    if [ -n "$cur_r" ] && [ "$cur_r" != "$LAST_R" ]; then
      LAST_R="$cur_r"
      log "resume detected: $cur_r"
      rebind
      LAST_U=$(last_unbind)
      sleep "$INTERVAL"
      continue
    fi
  fi
  if [ "$GUARD_TRIGGER" != "resume" ]; then
    cur_u=$(last_unbind)
    if [ -n "$cur_u" ] && [ "$cur_u" != "$LAST_U" ]; then
      LAST_U="$cur_u"
      log "unbind detected: $cur_u"
      rebind
      sleep "$INTERVAL"
      continue
    fi
  fi
  sleep "$INTERVAL"
done
