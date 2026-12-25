#!/system/bin/sh
# udc_adb_guard.sh — device-side guard: rebind USB gadget when FunctionFS gets unbound after system suspend.
# Observed on Qin 2 Pro TWRP (E-102/E-104): after `pm_test platform` resume the kernel logs
#   configfs-gadget gadget: unbind function 'Function FS Gadget'
# and ADB stays offline until UDC is re-bound or VBUS toggled. This guard automates the rebind.
# Usage (device, root): nohup sh /data/local/tmp/udc_adb_guard.sh >/dev/null 2>&1 &
UDC_NAME=${UDC_NAME:-musb-hdrc.0.auto}
UDC=/config/usb_gadget/g1/UDC
LOG=${LOG:-/data/local/tmp/udc_adb_guard.log}
INTERVAL=${INTERVAL:-2}
LAST=""
log(){ echo "$(date) $*" >> "$LOG"; }
rebind(){
  log "rebind: udc_before=$(cat $UDC 2>/dev/null)"
  echo '' > "$UDC" 2>>"$LOG"
  sleep 1
  echo "$UDC_NAME" > "$UDC" 2>>"$LOG"
  sleep 1
  log "rebind done: udc_after=$(cat $UDC 2>/dev/null)"
}
log "guard start udc_name=$UDC_NAME interval=$INTERVAL"
# Baseline the newest existing unbind line so a pre-existing entry does not trigger a needless rebind
LAST=$(dmesg 2>/dev/null | grep "unbind function 'Function FS Gadget'" | tail -n 1)
log "baseline: ${LAST:-none}"
while true; do
  cur=$(dmesg 2>/dev/null | grep "unbind function 'Function FS Gadget'" | tail -n 1)
  if [ -n "$cur" ] && [ "$cur" != "$LAST" ]; then
    LAST="$cur"
    log "detected: $cur"
    rebind
  fi
  sleep "$INTERVAL"
done
