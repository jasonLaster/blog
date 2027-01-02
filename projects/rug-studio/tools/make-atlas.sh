#!/bin/bash
# Jobs share the existing render queue on this Mac and resume at a completed atlas.
set -eu
cd "$(dirname "$0")/.."
B="/Applications/Blender.app/Contents/MacOS/Blender"
GPU="$HOME/dining-rug-studio-shared/gpu.sh"
bake() {
  part=$1; key=$2; light=$3; size=$4; samples=$5
  target="cache/atlas/$part-$key-$light-graded.png"
  if test ! -f "$target"; then
    log="cache/logs/$part-$key-$light"
    echo "Starting $part $key $light"
    "$GPU" "$B" -b --python-exit-code 1 -P engine/atlas.py -- --part "$part" --light "$light" --rug "$key" --size "$size" --samples "$samples" > "$log" 2>&1
    tail -5 "$log"
    test -s "$target"
    cmp "cache/atlas/$part.bin" "cache/atlas/$part.original" || { echo 'Mesh parity check failed'; exit 2; }
  fi
}
for light in overcast sunny evening; do
  # Bake the common walls once. The dining floor, table and chairs are
  # baked together for each material to preserve color bounce and shadows.
  bake room current "$light" 3584 96
  bake dining navy "$light" 2688 96
  bake dining current "$light" 2688 96
done
for key in gray tan charcoal aevry molly waville lahjarred lahjarnavy lahjargold; do
  for light in overcast sunny evening; do
    bake dining "$key" "$light" 2688 96
  done
done
