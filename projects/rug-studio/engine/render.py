"""
Render the dining room with each rug.

  blender -b -P render.py -- [--rugs gray,navy] [--views toward_kitchen,plan] [--samples 256] [--scale 1.0] [--save-blend]
"""
import bpy, sys, os, json, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import importlib, room
importlib.reload(room)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--rugs', default='all')
ap.add_argument('--views', default='all')
ap.add_argument('--samples', type=int, default=256)
ap.add_argument('--scale', type=float, default=1.0)
ap.add_argument('--out', default=os.path.join(HERE, 'renders'))
ap.add_argument('--save-blend', action='store_true')
ap.add_argument('--lights', default='all')
ap.add_argument('--vt', default='Standard', help='view transform')
ap.add_argument('--tag', default='')
ap.add_argument('--set', default='', help='override preset values, e.g. lantern=0,win=200')
a = ap.parse_args(argv)

rugs = json.load(open(os.path.join(HERE, 'rugs.json')))
rug_keys = list(rugs) if a.rugs == 'all' else a.rugs.split(',')
views = list(room.VIEWS) if a.views == 'all' else a.views.split(',')
lights = list(room.LIGHTING) if a.lights == 'all' else a.lights.split(',')
for kv in filter(None, a.set.split(',')):
    k, v = kv.split('=')
    for p in room.LIGHTING.values(): p[k] = float(v)
os.makedirs(a.out, exist_ok=True)

# fresh scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
room.build_room(os.path.join(HERE, 'textures'))

# render settings
sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices: d.use = True
    sc.cycles.device = 'GPU'
except Exception as e:
    print('GPU setup failed, using CPU', e)
sc.cycles.samples = a.samples
sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 10
sc.cycles.diffuse_bounces = 5
sc.cycles.glossy_bounces = 4
sc.cycles.transmission_bounces = 8
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.cycles.blur_glossy = 1.0
sc.view_settings.view_transform = a.vt   # plain sRGB: PBR Neutral subtracts up to 4% reflectance and crushed navy/charcoal; AgX desaturates
sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'PNG'     # 16-bit, 3 stops under, so grade.py can shape highlights without re-rendering
sc.render.image_settings.color_depth = '16'

PLAN_HIDE = ('lantern', 'lantern_rod', 'lantern_canopy')

import woven
for key in rug_keys:
    r = rugs[key]
    rug_obj = woven.build(key, r, os.path.join(HERE, 'textures'))
    for lt in lights:
      room.set_lighting(lt); sc.view_settings.exposure -= 3
      for v in views:
          cfg = room.VIEWS[v]
          sc.camera = bpy.data.objects[v]
          sc.render.resolution_x = int(cfg['res'][0] * a.scale)
          sc.render.resolution_y = int(cfg['res'][1] * a.scale)
          for n in PLAN_HIDE:
              bpy.data.objects[n].hide_render = (v == 'plan')
          sc.render.filepath = os.path.join(a.out, f'{key}__{v}__{lt}{a.tag}.png')
          print(f'>>> rendering {key} / {v} / {lt}', flush=True)
          bpy.ops.render.render(write_still=True)
if a.save_blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'dining_room.blend'))
