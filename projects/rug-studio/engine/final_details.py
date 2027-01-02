"""Final furniture joins, window lighting and glazing shared by all editions."""
import bpy

def refine_details(scene):
    """Clean up the close-up meshes during packing. Keep the studio exports stable."""
    import bmesh
    # The inner curved haunch needs several sections. On the two flat outer
    # faces, those same loops can cause a hairline in the weighted normals.
    for ob in scene.objects:
        if not ob.name.startswith('table_leg_'):continue
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        outer=set()
        for face in bm.faces:
            if any(all(abs(v.co[axis])<1e-6 for v in face.verts) for axis in (0,1)):
                outer.add(face)
                face.smooth=False
        edges=[e for e in bm.edges if len(e.link_faces)==2 and
               all(f in outer for f in e.link_faces) and e.calc_face_angle()<.0001]
        bmesh.ops.dissolve_edges(bm,edges=edges,use_verts=True,use_face_split=False)
        bm.normal_update()
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()
    # Smooth the turn at the top of the shared back posts. Keep each
    # counterbore rim and the corners of the stiles distinct.
    for tag in ('L','R'):
        ob=bpy.data.objects['chair0_back leg '+tag]
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        for face in bm.faces:face.smooth=True
        for edge in bm.edges:edge.smooth=edge.calc_face_angle(3.14)<.67
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()
    bpy.context.view_layer.update()

def clear_window_frames(scene):
    """Back each tilted softbox out along its own axis until it clears the sash."""
    from mathutils import Vector
    for obj in scene.objects:
        if obj.type!='LIGHT' or not obj.name.startswith('winfill'):continue
        rotation=obj.rotation_euler.to_quaternion()
        right=rotation@Vector((1,0,0))
        up=rotation@Vector((0,1,0))
        forward=rotation@Vector((0,0,-1))
        extent=.5*(abs(right.x)*obj.data.size+abs(up.x)*obj.data.size_y)
        # The deepest sash piece is at X = -0.070 m. Keep a 5 mm gap,
        # preserving the original aim, area, colour and power in all presets.
        shift=max(0.,obj.location.x+extent+.075)
        obj.location-=forward*(shift/forward.x)
        obj.visible_transmission=False
    bpy.context.view_layer.update()

def window_glazing(scene):
    """Use the existing 5 mm glazing and see the room reflected at night.
    Only the exterior dining and sink sashes change. The front door and
    the interior hall light retain their own glazing.
    """
    panes={}
    for ob in scene.objects:
        if not (ob.name.startswith('win') and ob.name.endswith('_glass')):continue
        ob.visible_camera=True
        ob.visible_shadow=False
        leaded='leaded' in ob.active_material.name
        if leaded not in panes:
            mat=ob.active_material.copy()
            mat.name='Glass · '+('leaded' if leaded else 'sash')
            bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Base Color'].default_value=(.994,.998,1.,1.)
            bs.inputs['IOR'].default_value=1.465
            bs.inputs['Roughness'].default_value=.088 if leaded else .022
            panes[leaded]=mat
        ob.active_material=panes[leaded]
    bpy.context.view_layer.update()


def apply(scene):
    refine_details(scene)
    clear_window_frames(scene)
    window_glazing(scene)
    for obj in scene.objects:
        if obj.type=='LIGHT' and obj.name.startswith('winfill'):
            obj.visible_camera=False
