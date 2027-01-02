#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p cache/atlas
for part in room dining; do
  size=3584
  if test "$part" = dining; then size=2688; fi
  for spec in current:overcast charcoal:sunny tan:evening; do
    rug=${spec%:*}; light=${spec#*:}
    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P engine/atlas.py -- --part "$part" --size "$size" --rug "$rug" --light "$light" --dir "check-$light" --skip
    shasum "cache/check-$light/$part.bin"
    cmp "cache/check-$light/$part.bin" "cache/check-overcast/$part.bin"
    cmp "cache/check-$light/$part-charts.json" "cache/check-overcast/$part-charts.json"
    cmp "cache/check-$light/$part-parts.json" "cache/check-overcast/$part-parts.json"
  done
  cp "cache/check-overcast/$part.bin" "cache/atlas/$part.original"
  cp "cache/check-overcast/$part-parts.json" "checks/$part-parts.json"
done
