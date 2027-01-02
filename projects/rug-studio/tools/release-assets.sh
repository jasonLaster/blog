#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
py="$HOME/dining-rug-studio/.venv/bin/python"
"$py" tools/render-room.py check
test "$(find cache/atlas -name '*-graded.png'|wc -l)" -eq 36
test "$(find cache/rugs -name '*-graded.png'|wc -l)" -eq 33
"$py" tools/pack.py atlas rugs swatches cover cameras release strips
"$py" tools/mesh-audit.py
for f in rug-studio/dist/*.js; do node --check "$f"; done
"$py" tools/check-static.py
"$py" tools/proofs.py
node tools/offline.cjs
du -sh rug-studio/dist
