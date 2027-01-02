"""Render the exact opening camera before the browser loads its WebGL meshes."""
import json, sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from live_render import HERE,prepare,camera,surround,rug,lighting,render,grade

root=HERE.parent
view=json.loads((root/'tools/cover.json').read_text())
frames=root/'cache/frames'
frames.mkdir(exist_ok=True,parents=True)
scene=prepare(96)
surround('overcast')
rug('navy')
lighting('overcast')
camera(scene,view,2320)
assert scene.render.resolution_y==1600
render(scene,frames/'cover-raw.png')
grade(frames/'cover-raw.png',frames/'cover.png')
