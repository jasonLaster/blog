#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export TEST_BROWSER=webkit
node tools/geometry-webgl.cjs
node tools/glazing.cjs
node tools/detail-views.cjs 1320x840 390x844
node tools/share.cjs
node tools/catalog-layout.cjs
node tools/fit-check.cjs
for run in live phone-gallery;do
  file="cache/logs/release-webkit-$run"
  node tools/interactions.cjs "$run" > "$file" 2>&1 || { tail -c 900 "$file";exit 1; }
  tail -c 170 "$file"
done
node tools/offline-check.cjs >cache/logs/release-webkit-offline 2>&1 || { tail -c 900 cache/logs/release-webkit-offline;exit 1; }
tail -c 200 cache/logs/release-webkit-offline
node tools/load-check.cjs desktop
node tools/load-check.cjs mobile
