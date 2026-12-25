#!/bin/sh
# audio-window-gate.sh — enforce the user audio window (m15480): local 10:00-12:00 and 19:00-23:00.
# Usage: audio-window-gate.sh [--check HHMM] [--quiet]
# Exit 0 if inside window, 1 if outside, 2 on bad usage.
# 2026-12-26 E-150.

CHECK=""
QUIET=0
while [ $# -gt 0 ]; do
  case "$1" in
    --check) shift; CHECK="$1" ;;
    --quiet) QUIET=1 ;;
    -h|--help) echo "usage: $0 [--check HHMM] [--quiet]"; exit 0 ;;
    *) echo "bad arg: $1" >&2; exit 2 ;;
  esac
  shift
done

if [ -n "$CHECK" ]; then
  HHMM="$CHECK"
else
  HHMM=$(date +%H%M)
fi

case "$HHMM" in
  [0-9][0-9][0-9][0-9]) ;;
  *) echo "bad HHMM: $HHMM" >&2; exit 2 ;;
esac

N=$((10#$HHMM))
# inside: 1000 <= t < 1200  OR  1900 <= t < 2300
if { [ "$N" -ge 1000 ] && [ "$N" -lt 1200 ]; } || { [ "$N" -ge 1900 ] && [ "$N" -lt 2300 ]; }; then
  [ "$QUIET" -eq 1 ] || echo "IN_WINDOW $HHMM"
  exit 0
fi
[ "$QUIET" -eq 1 ] || echo "OUT_OF_WINDOW $HHMM"
exit 1
