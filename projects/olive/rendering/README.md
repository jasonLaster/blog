# Oak & Olive room and furniture views

From the site root on a Metal Mac with Python 3.12 and Node, run

    npm ci --prefix rendering --ignore-scripts
    python3.12 -m venv rendering/env
    rendering/env/bin/pip install -r rendering/requirements.txt
    npm run render

Use `npm run render -- desk bench` for a subset. Available names are studio, desk, bench, counter, base, slab, corner and edge. Inspect the changed WebPs in rendering/ before running the site's image review and strict build. Commit the WebP with the scene and ledger. Normal site builds copy the reviewed WebP without launching the renderer. The measured room and plan remain authoritative for dimensions. The case interiors, oak edge and bench are simplified for this camera.

Room context is cached from ikea_room/office.glb (SHA-256 122f667554df7454913ad286638e7d373d85b88fd96b4c8aa29c988bf77f18da). Refresh the meshes if that model changes.

The cabinet render uses the same 23 mm view, room geometry and cabinet design. The chair uses the original GLB vertex normals cached in lighting/mat20.ply, mat21.ply and mat9.ply. Only the shading changes. The upholstery uses a cloth sheen and the arm pads use rough plastic. The studio rig is a photographic interpretation of this view. The fill cards and spotlights are composited in three linear-light passes to avoid card shadows between groups. They do not describe fixtures to install.

The calibrated light intensities are in lighting/studio.json. The upper-left daylight, floor spill and chair fill were tuned separately. The forest is a separate primary visibility pass. The existing room export provides the chair, art, floor, track lights, windows and room shell. The new wall is built from the 61 Sculta solids. The reference render was used to tune the light powers and compare the output. No reference pixels are composited into the new render.

## Desk and detail views

The desk and bench share the Sculta built-ins and use dedicated Mitsuba camera and light settings in lighting/views.py. The isolated desktop and counter views use measured meshes so the slab profile, fixing blocks and perimeter strips survive the close-ups. The dimensioned section and floor plan stay separate.

The additional meshes and textures in context/ are cached. To refresh them, run `env/bin/python extract.py` from rendering/ against the pinned room export. Check node and material assignments before accepting a different export. The cabinet scene also uses the original room cache in rendering/ and lighting/.
