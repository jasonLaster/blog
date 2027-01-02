#!/bin/bash
set -e
cd "$(dirname "$0")/.."
B="/Applications/Blender.app/Contents/MacOS/Blender"
GPU="$HOME/dining-rug-studio-shared/gpu.sh"
for rug in navy current gray tan charcoal aevry molly waville lahjarred lahjarnavy lahjargold; do
  "$GPU" "$B" -b --python-exit-code 1 -P engine/rug_maps.py -- "$rug" --lights overcast,sunny,evening >"cache/logs/rug-$rug" 2>&1
  tail -6 "cache/logs/rug-$rug"
done
