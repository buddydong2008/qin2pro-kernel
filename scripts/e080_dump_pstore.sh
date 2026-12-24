#!/system/bin/sh
# E-080: dump the ramoops pstore console after booting the low-loglevel
# diagnostic recovery (boot cmdline loglevel=0 keeps boot logs from overwriting
# the previous suspend console).
OUT=${1:-/data/local/tmp/e080_pstore}
mkdir -p "$OUT"
if ! grep -q ' /sys/fs/pstore ' /proc/mounts 2>/dev/null; then
  mount -t pstore pstore /sys/fs/pstore 2>>"$OUT/mount.log" || echo 'pstore mount failed' >> "$OUT/mount.log"
fi
ls -la /sys/fs/pstore > "$OUT/ls.txt" 2>&1
for f in /sys/fs/pstore/*; do
  [ -f "$f" ] && cp "$f" "$OUT/" 2>>"$OUT/copy.log"
done
cat /proc/cmdline > "$OUT/cmdline.txt" 2>&1
uptime >> "$OUT/cmdline.txt" 2>&1
for f in /sys/fs/pstore/console-ramoops*; do
  [ -f "$f" ] && tail -n 400 "$f" > "$OUT/console_tail.txt"
done
sync