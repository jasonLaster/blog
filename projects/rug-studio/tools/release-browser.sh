#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
testcase(){
  name="$1";shift
  log="cache/logs/release-$name"
  echo "Testing $name"
  "$@" >"$log" 2>&1 || { tail -c 950 "$log";exit 1; }
  tail -c 260 "$log"
}
testcase footprints node tools/geometry-webgl.cjs
testcase raw-geometry env RAW_MESH=1 node tools/geometry-webgl.cjs
testcase glazing node tools/glazing.cjs
testcase room-orbits env STUDIO_PY="$HOME/dining-rug-studio/.venv/bin/python" node tools/sweep.cjs
testcase detail-tracks env STUDIO_PY="$HOME/dining-rug-studio/.venv/bin/python" node tools/detail-sweep.cjs
testcase door "$HOME/dining-rug-studio/.venv/bin/python" tools/mesh-audit.py --tracks checks/camera-validation.json
testcase detail-menu node tools/detail-views.cjs
testcase guide node tools/compare-links.cjs
testcase copy-view node tools/share.cjs
testcase choices node tools/catalog-layout.cjs
testcase fit node tools/fit-check.cjs
testcase gallery-all node tools/interactions.cjs gallery-all
testcase phone-gallery node tools/interactions.cjs phone-gallery
testcase phone-fallback node tools/interactions.cjs phone-fallback
testcase live-all node tools/interactions.cjs live-all
testcase phone-live node tools/interactions.cjs phone-live
testcase rush node tools/load-check.cjs desktop
testcase rush-mobile node tools/load-check.cjs mobile
testcase portable node tools/offline-check.cjs
testcase layout env LABEL=final- node tools/layout.cjs 1440x900 1280x800 1000x760 820x1180 844x390 390x844 360x740
