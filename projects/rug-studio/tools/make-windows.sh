#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
B="/Applications/Blender.app/Contents/MacOS/Blender"
GPU="$HOME/dining-rug-studio-shared/gpu.sh"
for key in navy gray current tan charcoal aevry molly waville lahjarred lahjarnavy lahjargold; do
  "$GPU" "$B" -b --python-exit-code 1 -P engine/live_render.py -- --windows "$key" > "cache/logs/windows-$key" 2>&1
  tail -4 "cache/logs/windows-$key"
done
