#!/bin/bash
# All GPU work uses the existing serial queue. Finished files are resumable.
set -eu
cd "$(dirname "$0")/.."
B="/Applications/Blender.app/Contents/MacOS/Blender"
GPU="$HOME/dining-rug-studio-shared/gpu.sh"
mkdir -p cache/{logs,atlas,frames,rugs}
run_blender() {
  local script="$1" log="$2"; shift 2
  echo "Starting $script $log $(date)"
  if ! "$GPU" "$B" -b --factory-startup --disable-autoexec --python-exit-code 1 -P "engine/$script.py" -- "$@" > "cache/logs/$log" 2>&1; then
    tail -28 "cache/logs/$log"
    exit 1
  fi
  tail -4 "cache/logs/$log"
}
case "$1" in
  gallery) shift; for rug in "$@";do run_blender collection "collection-$rug" "$rug";done;;
  materials) shift; for rug in "$@";do run_blender rug_maps "surface-$rug" "$rug" --lights overcast,sunny,evening;done;;
  dining) shift; for rug in "$@";do
    for light in overcast sunny evening;do
      stem=dining-$rug-$light
      if test ! -s "cache/atlas/$stem-graded.png"; then
        run_blender atlas "$stem" --part dining --size 2688 --rug "$rug" --light "$light" --samples 96
        test -s "cache/atlas/$stem-graded.png"
        cmp cache/atlas/dining.bin cache/atlas/dining.original
      fi
    done
  done;;
  *) exit 64;;
esac
