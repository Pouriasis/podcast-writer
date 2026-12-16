#!/bin/sh
# podcast-writer hook launcher.
#   sh run-hook.sh <script.py>     (the hook's JSON arrives on stdin and is passed through)
# Uses the first of python3, python, py that really runs Python 3.9+ (a Windows Store alias that only
# opens the Store fails the probe and is skipped). With no usable Python it does nothing.
# Always exits 0, so a hook problem never blocks or breaks a session; decisions are made through the
# JSON the Python script prints.
DIR=$(CDPATH= cd -- "$(dirname -- "$0")" 2>/dev/null && pwd) || exit 0
[ -n "$1" ] && [ -f "$DIR/$1" ] || exit 0
for p in python3 python py; do
  if command -v "$p" >/dev/null 2>&1 &&
     "$p" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' </dev/null >/dev/null 2>&1; then
    "$p" "$DIR/$1" 2>/dev/null
    exit 0
  fi
done
exit 0
