"""Capture each rug with all lights, shadow casters, bounce and original color treatment."""
import sys, os, argparse
from pathlib import Path
sys.path.insert(0,os.path.dirname(__file__))
from cycles_scene import *

parser = argparse.ArgumentParser()
parser.add_argument('rug',choices=RUGS)
parser.add_argument('--samples',type=int,default=96)
parser.add_argument('--scale',type=float,default=1)
parser.add_argument('--lights',default=','.join(LIGHTS))
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
out=HERE.parent/'cache/rugs'
k=args.rug
w,h=RUGS[k]['size_ft']
sc=setup(args.samples)
carpet=rug(k)
fringed=bool(RUGS[k].get('fringe_m'))
for obj in sc.objects:
    if obj.type=='MESH' and obj!=carpet and obj.name!='rug_fringe':
        # Still visible to shadows and reflections, like a Cycles bake.
        obj.visible_camera=False
cam=sc.camera=bpy.data.objects['plan']
cam.data.ortho_scale=h*room.FT
cam.location=(room.TABLE_C.x, room.TABLE_C.y, 2.45)
cam.rotation_euler=(0,0,0)
sc.render.resolution_x=round(w*256*args.scale)
sc.render.resolution_y=round(h*256*args.scale)
sc.render.film_transparent=fringed
sc.render.image_settings.color_mode='RGBA' if fringed else 'RGB'
for light in args.lights.split(','):
    lighting(light)
    path=out/f'{k}-{light}.png'
    final=path.with_name(path.stem+'-graded.png')
    if final.exists():continue
    render(sc,path)
    grade(path,final,with_alpha=fringed)
    print("Graded",final,flush=True)
