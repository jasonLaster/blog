# Side-project 3D & rendering source code

This directory holds the sanitized source code for three home-design and 3D rendering studios referenced in [Rendering rooms with Blender, Sculta, and agents](/posts/2027-01-01-rendering-rooms-with-blender-sculta-and-agents):

- [`rug-studio/`](./rug-studio) — **Dining Room Rug Studio** ([rug.jlast.io](https://rug.jlast.io)): programmatic Blender Cycles room/furniture modules, packed binary geometry & UV lightmap baking, shared GPU render queue, multi-model grading scripts, cross-browser Playwright checks, and the local Mac Cycles server/launcher.
- [`window-office/`](./window-office) — **Window Office** ([office.jlast.io](https://office.jlast.io)): swatch-anchored Blender Cycles studio scripts, 16-bit hue-preserving tone grading, CIE Lab (ΔE76) color checks, 360° panorama + non-WebGL depth-buffered 3D cutaway viewer template, and Playwright verification.
- [`olive/`](./olive) — **Oak & Olive** (`olive.jlast.io`): Sculta 61-solid cabinet wall + Mitsuba 3 linear-light multi-pass rendering pipeline, interactive Three.js GLB viewer with live doors/measurements, strict specification & image-audit ledger, IKEA purchase plan, and offcut cutting diagrams.

## Privacy & omitted binaries

Original private home/room photographs, `.blend` files with packed photos, raw render caches, `.ply`/`.exr`/`.npy` intermediates, and `node_modules` are intentionally excluded from this public repository.
