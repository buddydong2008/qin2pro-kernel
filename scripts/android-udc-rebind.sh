#!/system/bin/sh
# Rebind the configfs USB gadget to recover ADB after a platform-level suspend (E-161).
# Usage (root on device): sh /data/local/tmp/android-udc-rebind.sh [DELAY_SECONDS] [UDC_NAME]
DELAY="${1:-10}"
UDC="${2:-musb-hdrc.0.auto}"
G=/config/usb_gadget/g1
sleep "$DELAY"
[ -d "$G" ] || { echo "no gadget dir $G"; exit 1; }
echo > "$G/UDC" 2>/dev/null || true
sleep 2
echo "$UDC" > "$G/UDC"
echo "rebound UDC=$UDC rc=$?"
