#!/sbin/sh
# udc_adb_guard.sh v4 - restore ADB after system resume.
# v3: ignore aborted suspends (delta < MIN_SUSPEND_S).
# v4: default trigger=resume (unbind is caused by our own rebind -> loop); unbind trigger
#     now has a COOLDOWN guard so self-induced purges never re-trigger a rebind.
UDC_NAME=${UDC_NAME:-musb-hdrc.0.auto}
UDC=${UDC:-/config/usb_gadget/g1/UDC}
LOG=${LOG:-/data/local/tmp/udc_adb_guard.log}
INTERVAL=${INTERVAL:-2}
GUARD_TRIGGER=${GUARD_TRIGGER:-resume}
MIN_SUSPEND_S=${MIN_SUSPEND_S:-1}
COOLDOWN=${COOLDOWN:-25}
mkdir -p $(dirname $LOG) 2>/dev/null
log(){ echo "$(date) $*" >> "$LOG"; }
LAST_REBIND=0
rebind(){ log "rebind: udc_before=$(cat $UDC 2>/dev/null)"; echo '' > $UDC 2>>$LOG; sleep 1; echo "$UDC_NAME" > $UDC 2>>$LOG; sleep 1; LAST_REBIND=$(date +%s); log "rebind done: udc_after=$(cat $UDC 2>/dev/null)"; }
ts(){ echo "$1" | awk '{for(i=1;i<=NF;i++) if($i ~ /^[0-9]+\.[0-9]+/) {v=$i; break} gsub(/\]/,"",v); print v+0}'; }
last_exit=$(dmesg | grep 'PM: suspend exit' | tail -1)
last_ub=$(dmesg | grep "unbind function 'Function FS Gadget'" | tail -1)
log "guard v4 start trigger=$GUARD_TRIGGER cooldown=${COOLDOWN}s uid=$(id -u)"
while :; do
  case "$GUARD_TRIGGER" in resume|both)
    cur=$(dmesg | grep 'PM: suspend exit' | tail -1)
    if [ "$cur" != "$last_exit" ] && [ -n "$cur" ]; then
      et=$(ts "$cur")
      st=$(ts "$(dmesg | grep 'PM: suspend entry' | tail -1)")
      dms=$(awk -v a="$et" -v b="$st" 'BEGIN{printf "%d", (a-b)*1000}')
      [ -z "$dms" ] && dms=0
      if [ "$dms" -lt $((MIN_SUSPEND_S * 1000)) ]; then
        log "skip aborted suspend delta_ms=$dms"
      else
        log "resume detected delta_ms=$dms"
        rebind
      fi
      last_exit="$cur"
    fi
  ;; esac
  case "$GUARD_TRIGGER" in unbind|both)
    cu=$(dmesg | grep "unbind function 'Function FS Gadget'" | tail -1)
    if [ "$cu" != "$last_ub" ] && [ -n "$cu" ]; then
      now=$(date +%s)
      if [ $((now - LAST_REBIND)) -gt "$COOLDOWN" ]; then log "unbind detected (external): $cu"; rebind; else log "unbind ignored (cooldown)"; fi
      last_ub="$cu"
    fi
  ;; esac
  sleep $INTERVAL
done
