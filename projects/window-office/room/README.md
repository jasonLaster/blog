# Window office

Open Office-360.html locally. Use this file to share the room. The editable Window-Office.blend includes packed original photographs of the room, including areas beyond the visible texture crops.

## Looking around

- In the 360° tour, choose Stairs, Entry, Desk or Corner. Stairs shows the angled corner from the window. Desk looks back toward the whiteboard and window-side door from approximately the IMG_4322 viewpoint. Drag or use the arrow keys to look in any direction, including straight up and down. Pinch, scroll or use the zoom buttons to inspect details. Each station is a Blender Cycles panorama with a Maple desktop in overcast light.
- In the 3D model, drag to orbit or drag vertically to see the plan from above. Near walls and ceiling drop away. Pinch to zoom and use two fingers or Shift-drag to pan. Select any of the four desk finishes. Lighting and materials are simplified in this view.
- Walls shows the cabinet and art, both doors with the whiteboard between them, and the narrow floor-to-ceiling case between the windows. Choose Plan to see the stair door highlighted in rust in the overhead layout. The dimension labels describe the visualization.
- In Blender, frames 7–12 show the door wall, desk, chair viewpoint, windows, gallery and entrance. Frame 13 opens on the angled downstairs entrance and frame 14 faces the other door using the angle of IMG_4322. Frames 1–6 retain the window and gallery cameras with overcast, sun and evening light. Use the desktop material selector to change finishes.
- Maple-Studio.html is the offline color comparison with all 24 combinations of two cameras, three lighting conditions and four finishes.

## Door geometry

IMG_4321 and IMG_4322 show a paneled door beside the sash window. Its panel edges appear to converge with the whiteboard and picture rail. The model keeps those on the same wall. Jason confirmed the downstairs entrance is at the other end of the whiteboard, beside the low bookcase. The supplied photos do not clearly show that end of the whiteboard wall. The 45° return is a design assumption. It takes 0.80 m (about 31½ in) from each wall, measured from their theoretical intersection. The door opening is 0.812 m (about 32 in) wide. The whiteboard starts 65 in from the theoretical intersection. The doors are closed. No stairs are modeled beyond them.

## Layout and art

The low, white fluted-glass cabinet is based on the old office photo P03. I used the approximate 55-inch width for this piece. The floor-to-ceiling case takes the place of the narrow shelves between the windows. Its 20-inch width and 9-inch depth, the ceiling height (2.7 m), room footprint (3.4 × 4 m), door sizes and locations, whiteboard (48 × 36 in), and desktop (60 × 30 in) are estimates. Check actual dimensions before fabrication. The case does not include clearance for installation.

The framed landscape is [The Long Road – Argilla Road, Ipswich](https://www.metmuseum.org/art/collection/search/359417), a public-domain color woodcut by Arthur Wesley Dow from The Metropolitan Museum of Art, accession 42.54.4. The visualization uses a reproduction with a 35 × 21 inch mat opening in a 42 × 27 inch oak frame. The original museum JPEG is in art/359417.jpg. The model places the mat over the print margins. The downloaded file is unchanged.

## Rebuild locally

Run from the parent directory with Blender 5.3 and Node.js. The build starts from the earlier Color-Studio.blend and reuses construction helpers from maple.py. Move cached tour-final and finishes-raw folders aside before rebuilding a changed scene.

```sh
blender -b Color-Studio.blend --python-exit-code 1 -P room/build.py
blender -b Window-Office.blend --python-exit-code 1 -P room/extract.py
bash room/final.command
blender -b Window-Office.blend --python-exit-code 1 -P room/door-views.py
blender -b --python-exit-code 1 -P color-grade.py -- room/door-raw room/doors
node room/build.cjs
blender -b Window-Office.blend --python-exit-code 1 -P room/finishes.py
blender -b --python-exit-code 1 -P color-grade.py -- room/finishes-raw room/finishes
node studio.cjs
node overcast.cjs
```

The cutaway omits small details, including fine chair mesh, edge bevels and some book decorations. It uses a depth buffer without requiring WebGL.
