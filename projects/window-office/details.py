import bpy as b
from pathlib import Path
s=b.context.scene
s.frame_set(1)
s['Lighting']='Frames 1–2 overcast, 3–4 sunny, 5–6 evening. Odd frames window, even frames gallery.'
s['Top']='Maple refers to the red laminate finish only. Birch edge and black electric frame retained.'
s['Scope']='Camera-facing room study. Approximate dimensions; the reverse side is a fill-light enclosure. Exterior uses photo textures.'
s['Photos']='Three private reference photos are packed. Share the rendered views instead of this source file if needed.'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'Maple.blend'))
