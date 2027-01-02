#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
# The entire private site and original scene travel with this app. The server
# binds to an unused loopback port only when launched, without installation.
BUILD="$(mktemp -d "$PWD/cache/macbuild.XXXXXXXX")"
APP="$BUILD/Rug Studio.app"
RES="$APP/Contents/Resources"
mkdir -p "$RES/engine" "$RES/rug-studio" "$APP/Contents/MacOS"
/usr/bin/swiftc -swift-version 5 -target arm64-apple-macos13.0 -O -framework AppKit mac/Launcher.swift -o "$APP/Contents/MacOS/RugStudio"
/usr/bin/swift mac/Icon.swift "$BUILD/Studio.iconset"
iconutil -c icns "$BUILD/Studio.iconset" -o "$RES/Studio.icns"
cp mac/Info.plist "$APP/Contents/Info.plist"
cp server.py "$RES/"
cp engine/{room.py,live_render.py,cycles_scene.py,woven.py,fringe.py,rugs.json,dining.py,finishes.py,joinery.py,piano.py,buffet.py,lounge.py,side_hall.py,millwork.py,mural.py,final_details.py} "$RES/engine/"
mkdir "$RES/engine/textures"
cp engine/textures/*.png "$RES/engine/textures/"
cp -R rug-studio/dist "$RES/rug-studio/"
find "$RES" -name .DS_Store -delete
/usr/bin/plutil -lint "$APP/Contents/Info.plist"
/usr/bin/codesign --force --sign - "$APP"
/usr/bin/codesign --verify --deep --strict "$APP"
"$APP/Contents/MacOS/RugStudio" --check
diff -qr rug-studio/dist "$RES/rug-studio/dist"
cp "mac/Open Rug Studio.command" "$BUILD/"
chmod +x "$BUILD/Open Rug Studio.command"
printf '%s\n' "$BUILD" >cache/build-folder
printf 'Built and verified %s\n' "$APP"
