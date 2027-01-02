"""Inspect the actual Blender extents, including fringe and the plan camera."""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'engine'))
import bpy,room,woven
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def bounds(objs):
    coords=[obj.matrix_world @ Vector(v) for obj in objs for v in obj.bound_box]
    return [(min(axis),max(axis)) for axis in zip(*coords)]

def rounded(xs):return [round(x,4) for x in xs]

tex=str(base/'engine/textures')
specs=json.loads((base/'engine/rugs.json').read_text())
catalog=json.loads((base/'rug-studio/dist/catalog.json').read_text())
sources=json.loads((base/'references/wayfair/sources.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
room.build_room(tex)
import final_details
final_details.apply(bpy.context.scene)
sc=bpy.context.scene
bpy.context.view_layer.update()
sc.camera=cam=bpy.data.objects['plan']
sc.render.resolution_x,sc.render.resolution_y=room.VIEWS['plan']['res']
sc.render.resolution_percentage=100
assert (sc.render.resolution_x,sc.render.resolution_y)==(1200,1400)
cx,cy=room.TABLE_C
table=bpy.data.objects['table_top']
assert rounded(table.dimensions)==[.97,1.83,.04]
for x,y in [(0,0),(1,0),(0,1),(-.7,-1.35)]:
    p=world_to_camera_view(sc,cam,Vector((cx+x,cy+y,.01)))
    assert abs(p.x*1200-(600+250*x))<.001 and abs(p.y*1400-(700+250*y))<.001
results={}
for key,spec in specs.items():
    rug=woven.build(key,spec,tex)
    bpy.context.view_layer.update()
    fringe=bpy.data.objects.get('rug_fringe')
    assert bool(fringe)==bool(catalog[key].get('fringe_m'))
    assert set(obj.name for obj in sc.objects if obj.name.startswith('rug'))==({'rug','rug_fringe'} if fringe else {'rug'})
    dims=sources[key]['size_in'] if key in sources else ([60,96] if key=='current' else [90,114])
    (x0,x1),(y0,y1),(z0,z1)=bounds([rug,fringe] if fringe else [rug])
    # The yarn ends vary in length. Bound them to the footprint while
    # requiring the outer strands to reach within 3 mm of each end.
    assert abs((x0+x1)/2-cx)<1e-6 and abs((x1-x0)-dims[0]*room.IN)<1e-6
    for d in (cy-y0,y1-cy):
        assert -1e-6<=dims[1]*room.IN/2-d<(.003 if fringe else 1e-6)
    assert abs(z0)<1e-6 and 0<z1<.016
    assert abs(rug.dimensions.y+2*spec.get('fringe_m',0)-dims[1]*room.IN)<1e-6
    if key in sources:
        assert abs(rug.dimensions.z-catalog[key]['pile_in']*room.IN)<1e-6
        images={Path(n.image.filepath).name for n in rug.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'}
        assert images=={key+'_full.png',key+'_height.png'}
    result=dict(size_in=dims,envelope_m=rounded([x1-x0,y1-y0,z1-z0]),
                pile_m=round(rug.dimensions.z,6),fringe_per_end_m=spec.get('fringe_m',0),
                beyond_table_in=rounded([(inches-d/room.IN)/2 for inches,d in zip(dims,table.dimensions)]))
    results[key]=result
    print(key,dims,result['envelope_m'],flush=True)
assert len(results)==11
(base/'checks/footprints.json').write_text(json.dumps(results,indent=2)+'\n')
print('All 11 footprints, table, plan and texture maps verified')
