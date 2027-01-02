#!/bin/bash
# Verify the staged bundle before replacing the managed files in the studio folder.
set -euo pipefail
cd "$(dirname "$0")/.."
out="${STUDIO_DIR:-$HOME/dining-rug-studio-web}"
py="$HOME/dining-rug-studio/.venv/bin/python"
build="$(cat cache/build-folder)"
mkdir -p "$out"
stage="$(mktemp -d "$PWD/cache/distribution.XXXXXXXX")"
src="$stage/Source"
app="$stage/Rug Studio.app"
mkdir -p "$src/engine/textures" "$src/rug-studio" "$src/cache/atlas" "$src/cache/logs" "$src/cache/previous" "$src/checks" "$src/references/wayfair"
cp -p "cache/Rug Studio Offline.html" "$stage/Rug-Studio-Offline.html"
cp -p cache/Dining-Room.blend README.md "$build/Open Rug Studio.command" "$stage/"
mkdir "$stage/Blender-views"
cp -p checks/native-lahjar-cycles.png "$stage/Blender-views/Lahjar-Navy-and-Gold-Sunny.png"
cp -p checks/native-fringed-cycles.png "$stage/Blender-views/Molly-and-Waville-Overcast.png"
cp -p checks/native-fit-cycles.png "$stage/Blender-views/Lahjar-Red-and-Molly-Evening.png"
cp -p checks/native-jute-cycles.jpg "$stage/Blender-views/Aevry-Sunny.jpg"
cp -p cache/furniture/renders/current__sidehall__overcast.jpg "$stage/Blender-views/Side-hall-Overcast.jpg"
cp -p cache/furniture/renders/current__credenza__overcast.jpg "$stage/Blender-views/Credenza-Overcast.jpg"
/usr/bin/python3 - "$stage/Open website.webloc" <<'PY'
import json, plistlib, sys
from pathlib import Path
url=json.loads(Path('checks/release.json').read_text())['url']
assert url=='https://rug.jlast.io'
Path(sys.argv[1]).write_bytes(plistlib.dumps(dict(URL=url)))
PY
/usr/bin/plutil -lint "$stage/Open website.webloc"
/usr/bin/ditto "$build/Rug Studio.app" "$app"
cp -p engine/*.py engine/rugs.json "$src/engine/"
cp -p engine/textures/*.png "$src/engine/textures/"
for tree in mac tools; do
  mkdir -p "$src/$tree"
  /usr/bin/rsync -a --exclude '__pycache__' --exclude '.DS_Store' --exclude 'rollout' --exclude 'roll-smoke.cjs' "$tree/" "$src/$tree/"
done
cp -p references/wayfair/*.{md,json,jpg} "$src/references/wayfair/"
cp -p server.py BUILD.md README.md "$src/"
cp -p cache/atlas/*.original "$src/cache/atlas/"
cp -p cache/previous/assets-sha256.json "$src/cache/previous/"
cp -p cache/logs/{release-live-all,release-gallery-all,suite-multiEngine} "$src/cache/logs/"
cp -p checks/{assets-sha256,compact-color,quality-color,footprints,webgl-bounds,packed-checks}.json "$src/checks/"
cp -p checks/{room-inputs,room-parts,dining-parts,mesh-audit,webgl-room,camera-validation}.json "$src/checks/"
cp -p checks/glazing-{chromium,webkit}.json "$src/checks/"
sed 's|  cache/Dining-Room.blend$|  ../Dining-Room.blend|' checks/furniture.sha256 >"$src/checks/furniture.sha256"
(cd "$src" && shasum -a 256 -c checks/furniture.sha256)
cp -p checks/README.md checks/release.json checks/custom-domain.json "$src/checks/"
cp -Rp rug-studio/dist "$src/rug-studio/"
/usr/bin/codesign --verify --deep --strict "$app"
"$app/Contents/MacOS/RugStudio" --check
diff -qr rug-studio/dist "$app/Contents/Resources/rug-studio/dist"
diff -qr rug-studio/dist "$src/rug-studio/dist"
cmp "cache/Rug Studio Offline.html" "$stage/Rug-Studio-Offline.html"
cmp cache/Dining-Room.blend "$stage/Dining-Room.blend"
cmp server.py "$app/Contents/Resources/server.py"
for file in live_render.py cycles_scene.py room.py rugs.json woven.py fringe.py dining.py piano.py lounge.py buffet.py side_hall.py finishes.py joinery.py millwork.py mural.py final_details.py;do
  cmp "engine/$file" "$app/Contents/Resources/engine/$file"
done
"$py" "$src/tools/check-static.py"
"$py" "$src/tools/mesh-audit.py" --tracks "$src/checks/camera-validation.json"
cmp checks/assets-sha256.json "$src/checks/assets-sha256.json"
cmp checks/mesh-audit.json "$src/checks/mesh-audit.json"
"$py" - "$out" "$stage" <<'PY'
from pathlib import Path
import sys
out,stage=map(Path,sys.argv[1:])
backup=stage/'previous'
names=[p.name for p in stage.iterdir()]
backup.mkdir()
if (out/'Source').resolve()==Path.cwd().resolve():
    names.remove('Source')
completed=[]
try:
    for name in names:
        old=out/name
        if old.is_symlink():raise ValueError(f'Unexpected link {old}')
        completed.append(name)
        if old.exists():old.rename(backup/name)
        (stage/name).rename(old)
except BaseException:
    for name in reversed(completed):
        if not (stage/name).exists() and (out/name).exists():(out/name).rename(stage/name)
        if (backup/name).exists():(backup/name).rename(out/name)
    raise
print('Previous edition preserved at',backup)
PY
/usr/bin/codesign --verify --deep --strict "$out/Rug Studio.app"
diff -qr rug-studio/dist "$out/Rug Studio.app/Contents/Resources/rug-studio/dist"
diff -qr rug-studio/dist "$out/Source/rug-studio/dist"
cmp "cache/Rug Studio Offline.html" "$out/Rug-Studio-Offline.html"
cmp cache/Dining-Room.blend "$out/Dining-Room.blend"
cmp checks/native-lahjar-cycles.png "$out/Blender-views/Lahjar-Navy-and-Gold-Sunny.png"
cmp checks/native-fringed-cycles.png "$out/Blender-views/Molly-and-Waville-Overcast.png"
cmp checks/native-fit-cycles.png "$out/Blender-views/Lahjar-Red-and-Molly-Evening.png"
cmp checks/native-jute-cycles.jpg "$out/Blender-views/Aevry-Sunny.jpg"
cmp cache/furniture/renders/current__sidehall__overcast.jpg "$out/Blender-views/Side-hall-Overcast.jpg"
cmp cache/furniture/renders/current__credenza__overcast.jpg "$out/Blender-views/Credenza-Overcast.jpg"
test "$(/usr/bin/plutil -extract URL raw -o - "$out/Open website.webloc")" = https://rug.jlast.io
du -sh "$out"/*
