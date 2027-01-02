#!/bin/bash
# One GPU job at a time across threads, first come first served.
D=/Users/jasonlaster/dining-rug-studio-shared; L=$D/.gpu.lock; Q=$D/.queue
mkdir -p "$Q"
T="$Q/$(perl -MTime::HiRes=time -e 'printf "%.4f",time')_$$"; echo $$ > "$T"
trap 'rm -f "$T"' EXIT
sleep 4   # gives jobs already polling the lock a turn
first() { # oldest ticket whose process is alive
  for t in "$Q"/*; do p=${t##*_}; if kill -0 "$p" 2>/dev/null; then echo "$p"; return; else rm -f "$t"; fi; done; }
while true; do
  if [ "$(first)" = "$$" ] && mkdir "$L" 2>/dev/null; then echo $$ > "$L/pid"; break; fi
  p=$(cat "$L/pid" 2>/dev/null); if [ -n "$p" ] && ! kill -0 "$p" 2>/dev/null; then rm -f "$L/pid"; rmdir "$L" 2>/dev/null; continue; fi
  sleep 2
done
trap 'rm -f "$T" "$L/pid"; rmdir "$L" 2>/dev/null' EXIT
"$@"
