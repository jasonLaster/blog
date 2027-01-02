#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
py="$HOME/dining-rug-studio/.venv/bin/python"
for name in quality compact;do
  if test "$name" = compact; then export COMPACT=1; size=600,800; else unset COMPACT; size=1200,1600; fi
  samples=()
  for light in overcast sunny evening; do
    for rug in navy current gray tan charcoal aevry molly waville lahjarred lahjarnavy lahjargold; do
      if test ! -f "rug-studio/dist/model/dining-$rug-$light.webp"; then continue;fi
      if test -n "${RESUME:-}" && test -f "checks/$name-$rug-$light.png"; then continue;fi
      samples+=("$name-$rug-$light,$rug,$light,entry,1.55,1,0,0,$size")
    done
  done
  if (("${#samples[@]}" > 0)); then
    node tools/views.cjs "${samples[@]}" >> "cache/logs/$name-views" 2>&1
  fi
  "$py" tools/color-check.py "$name"
done
