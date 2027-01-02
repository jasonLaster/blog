"""Scene checks before rendering: window lights face the rug, glass does not block sun, rug textures are sRGB, no missing images.
blender -b -P preflight.py   (written by the skill-trial thread, adapted to the full room)"""
import bpy, os, sys, json
sys.dont_write_bytecode=True
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import room, final_details
bpy.ops.wm.read_factory_settings(use_empty=True); room.build_room(H + '/textures')
final_details.apply(bpy.context.scene)
r = json.load(open(H + '/rugs.json'))['navy']; room.build_rug(r['texture'], r['size_ft'], H + '/textures', r['tile_m']); room.set_lighting('sunny'); bpy.context.view_layer.update()
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); bad = []
panes=[o for o in sc.objects if o.name.startswith('win') and o.name.endswith('_glass')]
assert len(panes)==5 and all(o.visible_camera and not o.visible_shadow for o in panes)
assert sum('leaded' in o.active_material.name for o in panes)==1
fills=[o for o in sc.objects if o.type=='LIGHT' and o.name.startswith('winfill')]
assert len(fills)==4
for light in fills:
    rot=light.rotation_euler.to_quaternion()
    extent=(abs((rot@Vector((1,0,0))).x)*light.data.size+abs((rot@Vector((0,1,0))).x)*light.data.size_y)/2
    assert light.location.x+extent<-.07499 and not light.visible_camera and not light.visible_transmission
sw = [o for o in sc.objects if o.name == 'rug']; tgt = sum((o.matrix_world @ Vector(o.bound_box[0]).lerp(Vector(o.bound_box[6]), .5) for o in sw), Vector()) / len(sw)
fwd = lambda o: (o.matrix_world.to_quaternion() @ Vector((0, 0, -1))).normalized()
trans = lambda o: any(n.type == 'BSDF_PRINCIPLED' and n.inputs['Transmission Weight'].default_value > .5 for s in o.material_slots if s.material for n in s.material.node_tree.nodes)
for o in sc.objects:
    if o.type == 'LIGHT' and o.data.type == 'AREA' and o.name.startswith('winfill') and fwd(o).dot((tgt - o.location).normalized()) <= 0: bad.append(f'{o.name} faces away from the rugs')
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        d = -fwd(o); clear = glass = 0
        for i in range(24):
            for j in range(40):
                p = Vector((.1 + i * .15, .2 + j * .15, .02)); g = False
                for _ in range(20):
                    hit, loc, n, idx, ob, m = sc.ray_cast(dg, p, d)
                    if not hit: clear += not g; glass += g; break
                    if ob.original.visible_shadow:
                        if not trans(ob.original): break
                        g = True
                    p = loc + d * 1e-3
        if glass: bad.append(f'glass casts shadow on {glass} of {glass + clear} floor points the sun should reach')
        elif not clear: bad.append('sun reaches no floor point')
for m in bpy.data.materials:
    for l in (m.node_tree.links if m.node_tree else ()):
        if l.from_node.type == 'TEX_IMAGE' and l.to_socket.name == 'Base Color' and l.from_node.image.colorspace_settings.name != 'sRGB': bad.append(f'{l.from_node.image.name} base color read as {l.from_node.image.colorspace_settings.name}')
bad += [f'missing image {i.name}' for i in bpy.data.images if i.source == 'FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
print('PREFLIGHT', 'FAIL' if bad else 'PASS', '; '.join(bad))
assert not bad,bad
