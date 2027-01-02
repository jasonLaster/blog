"""Fixed camera renders. Keep the exact original framing and color response."""
from pathlib import Path
import json,sys,os,time
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from cycles_scene import *
from live_render import prepare,camera

args=sys.argv[sys.argv.index('--')+1:]
k=args[0]
assert k in RUGS
frames=Path(os.environ.get('STUDIO_GALLERY',HERE.parent/'rug-studio/dist/images'))
frames.mkdir(parents=True,exist_ok=True)
temp=HERE.parent/'cache/frames'
temp.mkdir(exist_ok=True,parents=True)
lights=args[1:] or ['overcast','sunny','evening']
others={'windows':'windows','toward_entry':'kitchen'}
detail=json.loads((HERE.parent/'tools/details.json').read_text())
def closeup(spec):
    eye=spec['eye']
    f=(Vector(spec['target'])-Vector(eye)).normalized()
    r=Vector((f[1],-f[0],0)).normalized()
    return dict(eye=eye,forward=list(f),right=list(r),up=list(r.cross(f)),
                t=spec['t'],aspect=1.125,u=0,v=0,plan=False)

for adapted,views in [(False,['toward_kitchen','across_room','plan']),(True,[*others,*detail])]:
    pending=[(v,l) for l in lights for v in views if not (frames/f'{k}__{v}__{l}.jpg').is_file()]
    if not pending:continue
    # Match the interactive camera. The lights still illuminate the room,
    # but the window fill panels must never appear as sky in the entry view.
    sc=prepare(96)
    sc.render.image_settings.color_mode='RGB'
    sc.render.use_persistent_data=True
    obj=rug(k)
    print('Model',k,obj.dimensions[:], 'bpy',bpy.app.version_string,flush=True)
    for v,l in pending:
        lighting(l)
        if v in detail:
            camera(sc,closeup(detail[v]),1440)
            assert sc.render.resolution_y==1280
        elif adapted:
            cam=json.loads((HERE.parent/'tools'/f'{others[v]}.json').read_text())
            camera(sc,cam,1600 if v=='windows' else 1200)
        else:
            sc.camera=bpy.data.objects[v]
            sc.render.resolution_x,sc.render.resolution_y=room.VIEWS[v]['res']
            for key in ('lantern','lantern_rod','lantern_canopy'):
                bpy.data.objects[key].hide_render=(v=='plan')
        stem=f'{k}__{v}__{l}'
        raw=temp/(stem+'.png')
        jpg=temp/(stem+'.jpg')
        render(sc,raw)
        grade(raw,jpg)
        jpg.replace(frames/jpg.name)
        raw.unlink()
        print('Done',stem,time.ctime(),flush=True)
