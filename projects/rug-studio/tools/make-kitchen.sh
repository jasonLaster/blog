#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
B="/Applications/Blender.app/Contents/MacOS/Blender"
GPU="$HOME/dining-rug-studio-shared/gpu.sh"
for key in navy current gray tan charcoal aevry molly waville lahjarred lahjarnavy lahjargold; do
  "$GPU" "$B" -b --python-exit-code 1 -P engine/live_render.py -- --kitchen "$key" > "cache/logs/kitchen-$key" 2>&1
  tail -4 "cache/logs/kitchen-$key"
done
