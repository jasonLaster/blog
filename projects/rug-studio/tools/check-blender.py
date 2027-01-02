"""Open the portable file without auto-execution, validate and make spot renders."""
from pathlib import Path
import bpy,sys,json
from mathutils import Vector
base=Path(__file__).resolve().parents[1]
rugs=json.loads((base/'engine/rugs.json').read_text())
scenes={(sc['rug_key'],sc['lighting']):sc for sc in bpy.data.scenes}
assert set(scenes)=={(r,l) for r in rugs for l in ['overcast','sunny','evening']}
assert bpy.context.scene==scenes[('lahjargold','overcast')]
files=[i for i in bpy.data.images if i.source=='FILE']
assert len(files)==22 and all(i.packed_file and i.packed_file.size>1000 for i in files),[(i.name,bool(i.packed_file)) for i in files]
assert not bpy.data.libraries and all(not t.use_module for t in bpy.data.texts)
base_scene=bpy.context.scene
assert len([o for o in base_scene.objects if o.name.startswith('piano_natural ')])==52
assert len([o for o in base_scene.objects if o.name.startswith('piano_sharp ')])==36
grilles=[o for o in base_scene.objects if o.name.startswith('sb_cane')]
assert len(grilles)==4 and sum(o['holes'] for o in grilles)==4160
for j in range(6):
    parts=[o for o in base_scene.objects if o.type=='MESH' and o.name.startswith('chair'+str(j)+'_')]
    assert len(parts)==31
    for part in parts:assert base_scene.objects['chair0'+part.name[6:]].data==part.data
shared=['table_top','sidehall_knob','sidehall_door upper light','ac_back','ac_seat',
        'bench_welt','mirror_glass','sb_top','door_arch transom','pic_shelf_board 1','lead_axis']
print('Packed',len(files),'images for',len(scenes),'scenes',flush=True)
for (key,light),scene in scenes.items():
    assert scene.camera.name=='Windows'
    assert len(scene.timeline_markers)==10 and {m.frame for m in scene.timeline_markers}==set(range(1,11))
    assert all(m.camera in list(scene.objects) for m in scene.timeline_markers)
    assert all(scene.objects[name]==base_scene.objects[name] for name in shared)
    fill=next(o for o in scene.objects if o.name.startswith('side_passage_fill · '))
    assert abs(fill.data.energy-{'sunny':10,'overcast':24,'evening':.6}[light])<.0001
    assert scene.render.engine=='CYCLES'
    assert scene.cycles.samples==96
    assert scene.render.use_compositing and len(scene.compositor_effects)==1
    effect=scene.compositor_effects[0]
    assert effect.enable_for_render and effect.node_group
    assert list(scene['size_inches'])==[round(12*f) for f in rugs[key]['size_ft']]
    assert scene.get('wayfair')==rugs[key]['url']
    groups=[coll for coll in scene.collection.children if coll.name.startswith('Rug · ')]
    assert len(groups)==1 and len(groups[0].objects)==(2 if rugs[key].get('fringe_m') else 1)
    assert len([o for o in scene.objects if o.name.startswith('sun · ')])==1
    assert len([o for o in scene.objects if o.name=='table_top'])==1
    assert next(o for o in scene.objects if o.name.startswith('sun · ')).data.energy=={'sunny':4,'overcast':0,'evening':0}[light]
    assert next(o for o in scene.objects if o.name.startswith('lantern_bulb · ')).data.energy=={'sunny':0,'overcast':55,'evening':110}[light]
    windows=[o for o in scene.objects if o.name.startswith('Window fill ')]
    assert len(windows)==4
    panes=[o for o in scene.objects if o.name.startswith('win') and o.name.endswith('_glass')]
    assert len(panes)==5 and all(o.visible_camera and not o.visible_shadow for o in panes)
    assert sum('leaded' in o.active_material.name for o in panes)==1
    for win in windows:
        rot=win.rotation_euler.to_quaternion()
        extent=.5*(abs((rot@Vector((1,0,0))).x)*win.data.size+abs((rot@Vector((0,1,0))).x)*win.data.size_y)
        assert win.location.x+extent<-.07499 and not win.visible_transmission and not win.visible_camera
        watts={'sunny':14,'overcast':10,'evening':0}[light]*win.data.size*win.data.size_y
        assert abs(win.data.energy-watts)<.0001
    assert next(n for n in effect.node_group.nodes if n.type=='R_LAYERS').scene==scene
modes=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if modes==['all']:modes=[f'{k}-{l}' for k,l in sorted(scenes)]
for case in modes:
    key,light=case.split('-')
    scene=scenes[(key,light)]
    bpy.context.window.scene=scene
    scene.render.resolution_percentage=30
    scene.render.threads_mode='FIXED';scene.render.threads=5
    scene.cycles.device='CPU';scene.cycles.samples=8
    scene.render.filepath=str(base/'checks'/f'packed-{case}.png')
    bpy.ops.render.render(scene=scene.name,write_still=True)
    print('Rendered',case,flush=True)
