# Rug Studio source

The site lives in `rug-studio/dist`. It includes all gallery images, meshes, lighting maps, product photos, the catalog and the font license. All internal asset URLs are relative. The app, website and standalone edition use the same viewer.

## Running on this Mac

For everyday use, open the app in the parent folder. For source work, run `/usr/bin/python3 -IB server.py` from this directory. It opens your browser and enables new Cycles renders. Press Control-C in Terminal to quit. The server binds only to 127.0.0.1 and accepts render jobs from its own page. The hosted page can pass viewer settings to the Mac app using the diningrugstudio URL scheme. Rendering requires a click in the local window.

The examples below use Bash, Blender 5.3.1, Node, cwebp, the local Python environment and the shared render queue. Set PLAYWRIGHT and ESBUILD to the absolute directories of your Node packages if the existing package paths change.

```bash
py="$HOME/dining-rug-studio/.venv/bin/python"
gpu="$HOME/dining-rug-studio-shared/gpu.sh"
blender=/Applications/Blender.app/Contents/MacOS/Blender
```

## The model

The room shell, five earlier rugs and their source textures came from the v5 study in `~/dining-rug-studio-v4`. The catalog is in `engine/rugs.json`. The other six materials use the [saved product references](references/wayfair/README.md). To regenerate those textures, swatches and product photos, run `"$py" tools/materials.py`. The selected size and pile pass through `engine/woven.py`. The knotted and cut ends in `engine/fringe.py` are mesh geometry.

`engine/room.py` assembles the room. The table and chair assemblies are in `dining.py`. The other furniture modules are `piano.py`, `buffet.py`, `lounge.py` and `millwork.py`. The separate `side_hall.py` cuts the opening between the mural wall and kitchen. The front door and the opening beyond the refrigerator are separate. `mural.py`, `finishes.py` and `joinery.py` supply the drawn wall pattern, surface materials and shaped components. `final_details.py` applies the refinements to the table joints and chair posts, moves the softboxes clear of the trim and sets up the five window panes. Coordinates are in metres. The tabletop measures 0.97 × 1.83 m in this model. The opening width and the visible door geometry are photo estimates. The Blender file, light maps, gallery, live geometry and local renderer all use the same piano position at X = 0.215 m. A 31 mm move toward the table would clear a small intersection behind the piano at the sill. That placement change was deferred to keep the verified editions aligned.

`engine/cycles_scene.py` configures Cycles and the color correction. `engine/live_render.py` translates camera settings, cuts away the ceiling and pendant for overhead views and extends the exterior at wide angles. `tools/windows.json`, `tools/kitchen.json` and `tools/details.json` define fixed cameras. The five detail views use the same bases for Blender and the browser. The live framing adapts to screen shape. In `space.js`, the Side hall camera follows the clear aisle. The fit diagrams use a 1200 × 1400 plan projection with a 5.6 m vertical span and a scale of 250 pixels per metre.

`engine/atlas.py` exports evaluated geometry with packed UVs. Each binary starts with eight 32-bit unsigned integers giving the vertex count and seven index counts. Each vertex stores five 32-bit floats for xyz and uv. The triangle indices are 32-bit integers. A separate draw layer supplies the mirror outline. Browsers with native gzip support can stream smaller copies of the binaries. Both paths decode the same data. A separate reflection pass displays the moving room in the exterior glazing, with a softer reflection in the leaded pane above the piano.

One light map per scenario covers the room. Cycles bakes the floor, table and chairs together for each rug and light. `engine/rug_maps.py` captures the rug surface, shadows and transparent gaps. The browser updates floor and mirror reflections as you move.

## Rebuilding the web assets

Editing controls requires no 3D rebuild. For a complete rebuild, start in a copy of this source folder. The large intermediate renders are omitted. The render driver resumes finished files, checks input hashes, and uses the GPU queue internally. Preserve the old cache before a geometry or material change. Begin a new render set with empty `cache/furniture`, `cache/frames` and `cache/rugs` directories and no graded PNGs in `cache/atlas`. The geometry check regenerates the reference binaries. Leave `cache/previous/assets-sha256.json` in place to compare with the preceding release.

```bash
bash tools/check-geometry.sh
"$py" -u tools/render-room.py all
bash tools/release-assets.sh
```

For a quick first set use `"$py" tools/render-room.py gallery current --lights overcast` before the full run. The complete set has 165 JPEGs, 33 thumbnail strips, a cover, three room maps, 33 dining maps and 33 rug maps. The packer generates full and compact resolutions, the camera module and the public progress file. The five full-room images for each scene come from Cycles. The camera thumbnails show all ten views using the web renderer in Chromium. Only the five room cameras appear in the gallery. The release check reads the v5 directory, the saved product references and the earlier manifest. It checks all 397 files, unchanged catalog data, replacement of the previous room assets, and exclusion of the original room photographs.

## Local editions

- Run `node tools/offline.cjs` to embed the complete gallery, lightweight maps and full geometry in `cache/Rug Studio Offline.html`. The web release script also runs this step.
- Run `bash mac/build.sh` with the Apple command line tools to build the locally signed Apple silicon app. The build path is saved in `cache/build-folder`.
- The editable file uses `tools/blender-studio.py` and `tools/edition.py`. It has 33 linked scenes with ten timeline bookmarks per scene, separate furniture groups, 22 packed textures, light-specific white balance and a compositor color correction. The website keeps its own copy of the model.

```bash
"$blender" -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/blender-studio.py
"$gpu" "$blender" -b --disable-autoexec cache/Dining-Room.blend --python-exit-code 1 -P tools/check-blender.py -- all
"$py" tools/packed-colors.py
```

## Verification

The final Blender command reopens the portable file with automatic scripts disabled and renders all 33 scenes at 480 × 360 and eight samples. The color check compares those images with the corresponding Windows camera renders. The original delivered model and eleven source modules can be verified with `shasum -a 256 -c checks/furniture.sha256` from the Source directory.

```bash
"$blender" -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/size-check.py
"$py" tools/check-static.py
bash tools/release-browser.sh
"$gpu" bash tools/release-webkit.sh
(
  set -e
  for browser in webkit firefox; do
    "$gpu" env TEST_BROWSER="$browser" node tools/interactions.cjs live-all
    "$gpu" env TEST_BROWSER="$browser" node tools/interactions.cjs gallery-all
  done
) >cache/logs/suite-multiEngine
"$gpu" env TEST_BROWSER=firefox node tools/offline-check.cjs
bash tools/check-color-views.sh
bash tools/native-qa.sh fringed lahjar fit jute
```

The browser tests read the local files and check all rug footprints, geometry uploads, the ten cameras, comparison links, touch controls, loading, downloads and offline viewing. The Chromium run also checks 99 positions in the hall against the actual triangles. To repeat that geometry check on the supplied assets, run `"$py" tools/mesh-audit.py --tracks checks/camera-validation.json`. The native test builds the Mac app and renders three pairs and one single view through Blender.

The color check reads the calibration photo locally from the earlier study. Its JSON results measure agreement with the full Cycles stills. Use swatches for physical yarn color. The original room photographs stay outside the distributed editions.

## Publishing

The private ChatGPT Site and the public Vercel project use identical static assets. The original owner-only site keeps its own access policy. The custom address at https://rug.jlast.io can be opened without signing in. The site's HTML and the Vercel response headers ask search engines to leave all assets out of their indexes.

Run `"$py" tools/public-release.py stage` after the manifest passes. It prepares the static-only Vercel upload in `cache/furniture/vercel/rug-studio`. The staging check deliberately fails if a previous output is present with different contents. Preserve it and use an empty folder for a new release. The Vercel project is `rug-studio` under `jlasters-projects`. Only `public` and the generated Vercel configuration belong in the upload. Keep all original room photos, local source, checks and credentials outside it. After publishing, `"$py" tools/public-release.py check` compares the anonymous HTTPS responses with the local manifest and verifies the indexing instructions.
