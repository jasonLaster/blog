"""
Dining room model, built from the family's photos.

Coordinates (meters):  X across the room   (0 = window wall, + toward sideboard wall)
                       Y along the room    (0 = entry wall,  + toward kitchen)
                       Z up                (0 = finished floor)

Key measurements are estimated from the photos using the existing 5' x 8' rug as the
scale reference (table, chairs, piano and sideboard are sized against it).
"""
import bpy, math
from mathutils import Vector

FT = 0.3048
IN = 0.0254

# ---------------------------------------------------------------- room dimensions
ROOM_W = 3.66        # window wall -> right wall (12 ft)
ALCOVE_X = 3.98      # wallpaper alcove for the sideboard is recessed ~1 ft
ALCOVE_Y = (0.25, 3.42)
DINING_L = 4.57      # entry wall -> floor border / kitchen beam (15 ft)
KITCHEN_END = 7.55   # back wall with the picket tile backsplash
CEIL = 2.80          # raised tray ceiling in the dining room
SOFFIT = 2.60        # perimeter step + kitchen ceiling

TABLE_C = Vector((1.98, 2.30))   # table / rug center
TABLE_L, TABLE_W, TABLE_H = 1.83, 0.97, 0.76


# ---------------------------------------------------------------- helpers
def _link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def box(name, mn, mx, mat, bevel=0.0, coll=None):
    (x0, y0, z0), (x1, y1, z1) = mn, mx
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    ob = _link(bpy.data.objects.new(name, me), coll)
    if bevel:
        m = ob.modifiers.new('bev', 'BEVEL')
        m.width, m.segments, m.limit_method = bevel, 2, 'ANGLE'
    return ob


def cbox(name, c, size, mat, bevel=0.0, coll=None):
    c, s = Vector(c), Vector(size) / 2
    return box(name, c - s, c + s, mat, bevel, coll)


def cyl(name, c, r, h, mat, verts=32, coll=None, axis='Z'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=c)
    ob = bpy.context.active_object
    ob.name = name
    if axis == 'X':
        ob.rotation_euler = (0, math.pi / 2, 0)
    elif axis == 'Y':
        ob.rotation_euler = (math.pi / 2, 0, 0)
    ob.data.materials.append(mat)
    if coll:
        for c0 in ob.users_collection:
            c0.objects.unlink(ob)
        coll.objects.link(ob)
    return ob


def sphere(name, c, r, mat, coll=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=c)
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return ob


def rotated_box(name, center, size, rot, mat, bevel=0.0):
    ob = cbox(name, (0, 0, 0), size, mat, bevel)
    ob.location = center
    ob.rotation_euler = rot
    return ob


def frame_rect(name, x_or_y, axis, u0, u1, z0, z1, depth, w, mat):
    """Picture-frame molding on a wall. axis='X' → wall plane is x=const, rect spans y in [u0,u1]."""
    parts = []
    if axis == 'X':
        x = x_or_y
        parts += [box(name + 'b', (x - depth, u0, z0), (x + depth, u1, z0 + w), mat),
                  box(name + 't', (x - depth, u0, z1 - w), (x + depth, u1, z1), mat),
                  box(name + 'l', (x - depth, u0, z0), (x + depth, u0 + w, z1), mat),
                  box(name + 'r', (x - depth, u1 - w, z0), (x + depth, u1, z1), mat)]
    else:
        y = x_or_y
        parts += [box(name + 'b', (u0, y - depth, z0), (u1, y + depth, z0 + w), mat),
                  box(name + 't', (u0, y - depth, z1 - w), (u1, y + depth, z1), mat),
                  box(name + 'l', (u0, y - depth, z0), (u0 + w, y + depth, z1), mat),
                  box(name + 'r', (u1 - w, y - depth, z0), (u1, y + depth, z1), mat)]
    return parts


# ---------------------------------------------------------------- materials
class M:
    """Material library (filled by build_materials)."""


def _nodes(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return nt, out


def principled(name, color, rough=0.5, metal=0.0, coat=0.0, sheen=0.0, spec=0.5, alpha=1.0):
    mat = bpy.data.materials.new(name)
    nt, out = _nodes(mat)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Specular IOR Level'].default_value = spec
    nt.links.new(b.outputs[0], out.inputs[0])
    mat.diffuse_color = (*color, 1)
    return mat


def wood(name, c_light, c_dark, axis='X', rough=0.45, coat=0.15, ring_scale=6.0, grain_stretch=40.0):
    """Procedural flat-sawn oak. axis = direction the grain runs."""
    mat = bpy.data.materials.new(name)
    nt, out = _nodes(mat)
    N, L = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping')
    sx = {'X': (1 / grain_stretch, 1, 1), 'Y': (1, 1 / grain_stretch, 1), 'Z': (1, 1, 1 / grain_stretch)}[axis]
    mp.inputs['Scale'].default_value = [s * 8 for s in sx]
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    warp = N.new('ShaderNodeTexNoise'); warp.inputs['Scale'].default_value = 1.5; warp.inputs['Detail'].default_value = 3
    L.new(mp.outputs[0], warp.inputs['Vector'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'VECTOR'; mix.inputs['Factor'].default_value = 0.35
    L.new(mp.outputs[0], mix.inputs[4]); L.new(warp.outputs['Color'], mix.inputs[5])
    wave = N.new('ShaderNodeTexWave'); wave.wave_type = 'RINGS'
    wave.inputs['Scale'].default_value = ring_scale; wave.inputs['Distortion'].default_value = 4
    wave.inputs['Detail'].default_value = 3
    L.new(mix.outputs[1], wave.inputs['Vector'])
    fine = N.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 60; fine.inputs['Detail'].default_value = 8
    L.new(mp.outputs[0], fine.inputs['Vector'])
    m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY_ADD'
    m2.inputs[1].default_value = 0.6
    L.new(wave.outputs['Fac'], m2.inputs[0]); L.new(fine.outputs['Fac'], m2.inputs[2])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (*c_light, 1)
    ramp.color_ramp.elements[1].position = 1.05; ramp.color_ramp.elements[1].color = (*c_dark, 1)
    L.new(m2.outputs[0], ramp.inputs[0])
    b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.2
    L.new(ramp.outputs[0], b.inputs['Base Color'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.08
    L.new(m2.outputs[0], bump.inputs['Height']); L.new(bump.outputs[0], b.inputs['Normal'])
    L.new(b.outputs[0], out.inputs[0])
    mat.diffuse_color = (*c_light, 1)
    return mat


def floor_boards(name, axis='Y', board_w=2.25 * IN, board_len=1.4, c_a=(0.060, 0.025, 0.0065), c_b=(0.124, 0.052, 0.013)):
    """Dark-stained red/white oak strip flooring with per-board color variation and gaps."""
    mat = bpy.data.materials.new(name)
    nt, out = _nodes(mat)
    N, L = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    across, along = (sep.outputs['X'], sep.outputs['Y']) if axis == 'Y' else (sep.outputs['Y'], sep.outputs['X'])

    def math(op, a, b=None, val=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        if isinstance(a, float): n.inputs[0].default_value = a
        else: L.new(a, n.inputs[0])
        if b is not None:
            if isinstance(b, float): n.inputs[1].default_value = b
            else: L.new(b, n.inputs[1])
        return n.outputs[0]

    bi = math('FLOOR', math('DIVIDE', across, board_w))
    # random stagger per board
    comb1 = N.new('ShaderNodeCombineXYZ'); L.new(bi, comb1.inputs[0])
    wn1 = N.new('ShaderNodeTexWhiteNoise'); wn1.noise_dimensions = '3D'; L.new(comb1.outputs[0], wn1.inputs['Vector'])
    shifted = math('ADD', along, math('MULTIPLY', wn1.outputs['Value'], board_len))
    si = math('FLOOR', math('DIVIDE', shifted, board_len))
    comb = N.new('ShaderNodeCombineXYZ'); L.new(bi, comb.inputs[0]); L.new(si, comb.inputs[1])
    wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; L.new(comb.outputs[0], wn.inputs['Vector'])
    # grain: noise stretched along board, offset per board
    gv = N.new('ShaderNodeCombineXYZ')
    L.new(math('MULTIPLY', across, 77.0), gv.inputs[0])
    L.new(math('MULTIPLY', along, 3.2), gv.inputs[1])
    L.new(math('MULTIPLY', wn.outputs['Value'], 50.0), gv.inputs[2])
    gn = N.new('ShaderNodeTexWave'); gn.wave_type = 'BANDS'; gn.bands_direction = 'X'
    gn.inputs['Scale'].default_value = .825; gn.inputs['Distortion'].default_value = 15; gn.inputs['Detail'].default_value = 5
    gn.inputs['Detail Scale'].default_value = .41
    L.new(gv.outputs[0], gn.inputs['Vector'])
    fleck = N.new('ShaderNodeTexNoise'); fleck.inputs['Scale'].default_value = 3; fleck.inputs['Detail'].default_value = 10
    L.new(gv.outputs[0], fleck.inputs['Vector'])
    # board tone
    tone = N.new('ShaderNodeValToRGB')
    tone.color_ramp.elements[0].color = (*c_a, 1); tone.color_ramp.elements[1].color = (*c_b, 1)
    L.new(wn.outputs['Value'], tone.inputs[0])
    darker = N.new('ShaderNodeMix'); darker.data_type = 'RGBA'; darker.blend_type = 'MULTIPLY'
    # A mix of flat-sawn cathedral figures and rift-sawn boards. The
    # fibre field widens around a different centreline for each strip.
    transverse=math('FRACT',math('DIVIDE',across,board_w))
    center=math('ADD',math('MULTIPLY',wn1.outputs['Value'],.74),.13)
    offset=math('SUBTRACT',transverse,center)
    pith=math('MULTIPLY',math('MULTIPLY',offset,offset),5.1)
    location=math('MULTIPLY',math('FRACT',math('DIVIDE',shifted,board_len)),7.2)
    angle=math('MULTIPLY',math('ADD',location,pith),6.2831853)
    rings=math('SINE',math('ADD',angle,math('MULTIPLY',fleck.outputs['Fac'],4.1)))
    band=math('ADD',math('MULTIPLY',rings,.5),.5)
    wing=math('POWER',band,3.5)
    active=math('GREATER_THAN',wn1.outputs['Value'],.43)
    fig=math('MULTIPLY',math('MULTIPLY',wing,active),.30)
    darker.inputs[0].default_value = 1.0
    L.new(tone.outputs[0], darker.inputs[6])
    gcol = N.new('ShaderNodeValToRGB')
    gcol.color_ramp.elements[0].color = (0.38, 0.36, 0.32, 1); gcol.color_ramp.elements[1].color = (1.59, 1.49, 1.36, 1)
    body=math('ADD',math('MULTIPLY',gn.outputs['Fac'],.47),math('MULTIPLY',fleck.outputs['Fac'],.86))
    L.new(math('SUBTRACT',body,fig),gcol.inputs[0])
    L.new(gcol.outputs[0], darker.inputs[7])
    # gaps between boards
    fa = math('FRACT', math('DIVIDE', across, board_w))
    fb = math('FRACT', math('DIVIDE', shifted, board_len))
    gap = math('MAXIMUM', math('LESS_THAN', fa, 0.025), math('LESS_THAN', fb, 0.0015))
    gapmix = N.new('ShaderNodeMix'); gapmix.data_type = 'RGBA'
    L.new(gap, gapmix.inputs[0]); L.new(darker.outputs[2], gapmix.inputs[6])
    gapmix.inputs[7].default_value = (0.02, 0.01, 0.005, 1)
    b = N.new('ShaderNodeBsdfPrincipled')
    L.new(gapmix.outputs[2], b.inputs['Base Color'])
    rrn = N.new('ShaderNodeMath'); rrn.operation = 'MULTIPLY_ADD'
    L.new(fleck.outputs['Fac'], rrn.inputs[0]); rrn.inputs[1].default_value = 0.23; rrn.inputs[2].default_value = 0.164
    L.new(rrn.outputs[0], b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = 0.35
    b.inputs['Coat Roughness'].default_value = 0.12
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; bump.inputs['Distance'].default_value = 0.002
    L.new(math('ADD',math('SUBTRACT',1.0,gap),math('MULTIPLY',body,.204)),bump.inputs['Height'])
    L.new(bump.outputs[0], b.inputs['Normal'])
    L.new(b.outputs[0], out.inputs[0])
    mat.diffuse_color = (*c_a, 1)
    return mat


def tile_backsplash(name):
    from finishes import picket_tile
    return picket_tile(name)


def wallpaper(name):
    from mural import wash
    return wash(name)


def emissive(name, color, strength, translucent=False):
    mat = bpy.data.materials.new(name)
    nt, out = _nodes(mat)
    N, L = nt.nodes, nt.links
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = strength
    if translucent:
        tr = N.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (*color, 1)
        ad = N.new('ShaderNodeAddShader')
        L.new(em.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1])
        L.new(ad.outputs[0], out.inputs[0])
    else:
        L.new(em.outputs[0], out.inputs[0])
    return mat


def garden(name):
    """Bright foliage/sky backdrop seen through the windows."""
    mat = bpy.data.materials.new(name)
    nt, out = _nodes(mat)
    N, L = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord')
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 6; n.inputs['Detail'].default_value = 8
    L.new(tc.outputs['Object'], n.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.083, 0.158, 0.126, 1)
    ramp.color_ramp.elements[1].color = (0.468, 0.675, 0.591, 1)
    L.new(n.outputs['Fac'], ramp.inputs[0])
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    sky = N.new('ShaderNodeMix'); sky.data_type = 'RGBA'
    # Let the canopy dissolve into sky at uneven heights. Use the same
    # emission input and light multipliers as the window and foyer presets.
    n2 = N.new('ShaderNodeTexNoise')
    n2.inputs['Scale'].default_value=.80
    n2.inputs['Detail'].default_value=4.6
    L.new(tc.outputs['Object'], n2.inputs['Vector'])
    canopy = N.new('ShaderNodeMath'); canopy.operation='MULTIPLY_ADD'
    canopy.inputs[1].default_value=3.6
    L.new(n2.outputs[0],canopy.inputs[0])
    L.new(sep.outputs['Z'],canopy.inputs[2])
    gt=N.new('ShaderNodeMapRange')
    gt.interpolation_type='SMOOTHERSTEP'
    gt.inputs[1].default_value=3.07; gt.inputs[2].default_value=5.71
    L.new(canopy.outputs[0],gt.inputs[0])
    L.new(gt.outputs[0], sky.inputs[0]); L.new(ramp.outputs[0], sky.inputs[6])
    sky.inputs[7].default_value = (0.799, 0.902, 1.0, 1)
    em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = 2.5; em.name = 'EMIT'
    L.new(sky.outputs[2], em.inputs[0]); L.new(em.outputs[0], out.inputs[0])
    return mat


def rug_material(key, tex_dir, tile_m=0.55, size_ft=None):
    mat = bpy.data.materials.new('rug_' + key)
    nt, out = _nodes(mat)
    N, L = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tile_m, 1 / tile_m, 1)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    col = N.new('ShaderNodeTexImage')
    col.image = bpy.data.images.load(f'{tex_dir}/{key}_color.png', check_existing=True)
    hgt = N.new('ShaderNodeTexImage')
    hgt.image = bpy.data.images.load(f'{tex_dir}/{key}_height.png', check_existing=True)
    hgt.image.colorspace_settings.name = 'Non-Color'
    L.new(mp.outputs[0], hgt.inputs['Vector'])
    full = f'{tex_dir}/{key}_full.png'
    import os
    if size_ft and os.path.exists(full):      # whole-rug photo mapped once across the rug
        col.image = bpy.data.images.load(full, check_existing=True)
        fm = N.new('ShaderNodeMapping'); w, l = size_ft[0] * FT, size_ft[1] * FT
        fm.inputs['Location'].default_value = (.5 - TABLE_C.x / w, .5 - TABLE_C.y / l, 0); fm.inputs['Scale'].default_value = (1 / w, 1 / l, 1)
        L.new(tc.outputs['Object'], fm.inputs['Vector']); L.new(fm.outputs[0], col.inputs['Vector'])
    else:
        L.new(mp.outputs[0], col.inputs['Vector'])
    b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.92
    b.inputs['Sheen Weight'].default_value = 0.12
    b.inputs['Sheen Roughness'].default_value = 0.5
    b.inputs['Specular IOR Level'].default_value = 0.15
    L.new(col.outputs['Color'], b.inputs['Base Color'])
    L.new(col.outputs['Color'], b.inputs['Sheen Tint'])   # fibre sheen keeps the yarn colour instead of greying it
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.4; bump.inputs['Distance'].default_value = 0.003
    L.new(hgt.outputs['Color'], bump.inputs['Height']); L.new(bump.outputs[0], b.inputs['Normal'])
    L.new(b.outputs[0], out.inputs[0])
    return mat


def build_materials():
    M.wall = principled('wall_paint', (0.86, 0.85, 0.82), rough=0.7)
    M.trim = principled('trim_paint', (0.83, 0.82, 0.79), rough=0.35, coat=0.1)
    M.ceiling = principled('ceiling', (0.82, 0.82, 0.80), rough=0.85)
    M.floor = floor_boards('floor_main', 'Y')
    M.floor_x = floor_boards('floor_border', 'X', c_a=(0.046, 0.021, 0.006), c_b=(0.098, 0.044, 0.012))
    M.inlay = principled('floor_inlay', (0.06, 0.03, 0.015), rough=0.25, coat=0.3)
    M.oak_x = wood('oak_x', (0.60, 0.47, 0.33), (0.47, 0.35, 0.23), 'X')
    M.oak_y = wood('oak_y', (0.60, 0.47, 0.33), (0.47, 0.35, 0.23), 'Y')
    M.oak_z = wood('oak_z', (0.60, 0.47, 0.33), (0.47, 0.35, 0.23), 'Z')
    M.navy = principled('navy_cabinet', (0.085, 0.105, 0.155), rough=0.35, coat=0.2)

    M.brass = principled('brass', (0.80, 0.60, 0.30), rough=0.25, metal=1.0)
    M.black = principled('black_metal', (0.02, 0.02, 0.02), rough=0.4, metal=0.6)
    M.steel = principled('stainless', (0.62, 0.62, 0.62), rough=0.2, metal=1.0)
    M.quartz = principled('quartz', (0.86, 0.86, 0.85), rough=0.12, coat=0.3)
    M.tile = tile_backsplash('picket_tile')
    M.wallpaper = wallpaper('wallpaper_mural')
    M.mirror = principled('mirror', (0.92, 0.92, 0.92), rough=0.02, metal=1.0)
    M.glass = bpy.data.materials.new('glass')
    nt, out = _nodes(M.glass)
    g = nt.nodes.new('ShaderNodeBsdfPrincipled')
    g.inputs['Transmission Weight'].default_value = 1.0
    g.inputs['Roughness'].default_value = 0.0
    g.inputs['IOR'].default_value = 1.05      # thin pane: avoid refraction offset
    nt.links.new(g.outputs[0], out.inputs[0])
    M.frosted = bpy.data.materials.new('leaded_glass')
    nt, out = _nodes(M.frosted)
    g = nt.nodes.new('ShaderNodeBsdfPrincipled')
    g.inputs['Transmission Weight'].default_value = 1.0
    g.inputs['Roughness'].default_value = 0.25
    g.inputs['IOR'].default_value = 1.05
    nt.links.new(g.outputs[0], out.inputs[0])
    M.paper = bpy.data.materials.new('lantern_paper')
    nt, out = _nodes(M.paper)
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (0.85, 0.83, 0.78, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (0.9, 0.75, 0.55, 1)
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.35
    nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1.0, 0.72, 0.40, 1); em.inputs[1].default_value = 0.0
    ad = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(mx.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs[0])
    M.globe = emissive('globe_opal', (1.0, 0.92, 0.80), 18.0, translucent=True)   # stays white when switched off
    M.can = emissive('recessed_can', (1.0, 0.95, 0.88), 40.0)
    M.garden = garden('garden_backdrop')
    M.white_plastic = principled('white_plastic', (0.85, 0.85, 0.83), rough=0.4)
    M.keys_white = principled('keys_white', (0.88, 0.88, 0.86), rough=0.3)
    M.door_white = principled('door_white', (0.86, 0.85, 0.82), rough=0.35)
    M.photo = principled('photo_print', (0.55, 0.50, 0.45), rough=0.3)
    M.plant = principled('plant_leaf', (0.05, 0.18, 0.05), rough=0.5, sheen=0.2)
    import finishes
    finishes.make()
    M.pot = principled('pot_white', (0.85, 0.84, 0.80), rough=0.5)


# ---------------------------------------------------------------- architecture
def build_floor():
    # main dining field, kitchen, foyer
    box('floor_dining', (-0.2, -0.1, -0.02), (ALCOVE_X + 0.1, DINING_L - 0.18, 0.0), M.floor)
    box('floor_kitchen', (-0.2, DINING_L + 0.18, -0.02), (ROOM_W + 0.1, KITCHEN_END + 0.1, 0.0), M.floor)
    box('floor_border_band', (-0.2, DINING_L - 0.18, -0.02), (ROOM_W + 0.1, DINING_L + 0.18, 0.0), M.floor_x)
    box('floor_inlay_a', (-0.2, DINING_L - 0.20, -0.02), (ROOM_W + 0.1, DINING_L - 0.16, 0.0003), M.inlay)
    box('floor_inlay_b', (-0.2, DINING_L + 0.16, -0.02), (ROOM_W + 0.1, DINING_L + 0.20, 0.0003), M.inlay)
    # perimeter inlay strips around dining field
    for i,(a,b) in enumerate([(.183,.215),(ALCOVE_X-.215,ALCOVE_X-.183)]):
        box(f'floor_inlay_{i}',(a,.146,-.02),(b,DINING_L-.20,.0003),M.inlay)
    box('floor_inlay_foyer',(0.183,.146,-.02),(ALCOVE_X-.183,.178,.0003),M.inlay)
    box('floor_foyer', (0.6, -3.5, -0.02), (3.4, -0.1, 0.0), M.floor_x)


def wall_with_holes_x(name, x, y0, y1, holes, thick=0.12, side=-1):
    """Wall in the plane x=const spanning y0..y1, height CEIL. holes: list of (ya, yb, za, zb)."""
    xa, xb = (x - thick, x) if side < 0 else (x, x + thick)
    ys = sorted({y0, y1, *[h[0] for h in holes], *[h[1] for h in holes]})
    for i in range(len(ys) - 1):
        a, b = ys[i], ys[i + 1]
        zs = [(0, CEIL)]
        for h in holes:
            if h[0] <= a and b <= h[1]:
                zs = [(0, h[2]), (h[3], CEIL)]
        for za, zb in zs:
            if zb - za > 1e-4:
                box(f'{name}_{i}_{za:.2f}', (xa, a, za), (xb, b, zb), M.wall)


def wall_with_holes_y(name, y, x0, x1, holes, thick=0.12, side=-1):
    ya, yb = (y - thick, y) if side < 0 else (y, y + thick)
    xs = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        zs = [(0, CEIL)]
        for h in holes:
            if h[0] <= a and b <= h[1]:
                zs = [(0, h[2]), (h[3], CEIL)]
        for za, zb in zs:
            if zb - za > 1e-4:
                box(f'{name}_{i}_{za:.2f}', (a, ya, za), (b, yb, zb), M.wall)


def window_x(name, y0, y1, z0, z1, kind='double', x=0.0):
    """Window in the x=0 wall: trim, sash, glass."""
    t = 0.09
    # casing
    box(name + '_head', (x, y0 - t, z1), (x + 0.025, y1 + t, z1 + 0.13), M.trim)
    box(name + '_jambL', (x, y0 - t, z0), (x + 0.025, y0, z1), M.trim)
    box(name + '_jambR', (x, y1, z0), (x + 0.025, y1 + t, z1), M.trim)
    box(name + '_sill', (x, y0 - t - 0.02, z0 - 0.03), (x + 0.05, y1 + t + 0.02, z0), M.trim)
    box(name + '_apron', (x, y0 - t, z0 - 0.12), (x + 0.02, y1 + t, z0 - 0.03), M.trim)
    # sash frame inside the opening
    s = 0.05
    box(name + '_sashT', (-0.06, y0, z1 - s), (-0.02, y1, z1), M.trim)
    box(name + '_sashB', (-0.06, y0, z0), (-0.02, y1, z0 + s), M.trim)
    box(name + '_sashL', (-0.06, y0, z0), (-0.02, y0 + s, z1), M.trim)
    box(name + '_sashR', (-0.06, y1 - s, z0), (-0.02, y1, z1), M.trim)
    if kind == 'double':
        zm = (z0 + z1) / 2
        box(name + '_meet', (-0.07, y0, zm - 0.03), (-0.02, y1, zm + 0.03), M.trim)
    g = box(name + '_glass', (-0.045, y0, z0), (-0.04, y1, z1), M.frosted if kind == 'leaded' else M.glass)
    g.visible_shadow = False   # let direct sun through (Cycles treats glass as a caustic blocker)
    if kind == 'leaded':
        from millwork import leadlight
        leadlight(y0,y1,z0,z1)
    return g


def build_walls():
    # --- window wall (x = 0), from entry to kitchen back wall
    win = [(1.05, 1.85, 0.80, 2.22, 'double'),     # near the armchair
           (2.10, 3.10, 1.55, 2.15, 'leaded'),     # leaded glass above the piano
           (3.30, 4.10, 0.80, 2.22, 'double'),     # near the kitchen
           (5.30, 5.75, 1.05, 2.05, 'double'),     # kitchen sink windows
           (5.85, 6.30, 1.05, 2.05, 'double')]
    wall_with_holes_x('wall_window', 0.0, -0.12, KITCHEN_END, [(a, b, c, d) for a, b, c, d, _ in win], side=-1)
    for i, (a, b, c, d, k) in enumerate(win):
        window_x(f'win{i}', a, b, c, d, k)
    # plate rail / head molding along the window wall
    box('rail_window', (0, 0, 2.28), (0.03, DINING_L, 2.33), M.trim)
    box('chair_rail_window', (0, 1.957, 1.425), (0.019, 3.195, 1.446), M.trim)
    # backdrop outside
    bd = box('garden', (-3.0, -4, -1), (-2.95, 12, 6), M.garden)
    bd.visible_shadow = False   # backdrop must not block the sun

    # --- entry wall (y = 0) with wide cased opening to the foyer
    op = (1.15, 2.80, 0.0, 2.18)
    wall_with_holes_y('wall_entry', 0.0, -0.12, ALCOVE_X + 0.12, [op], side=-1)
    c = 0.10
    box('entry_case_head', (op[0] - c, 0.0, op[3]), (op[1] + c, 0.025, op[3] + 0.15), M.trim)
    box('entry_case_l', (op[0] - c, 0.0, 0), (op[0], 0.025, op[3]), M.trim)
    box('entry_case_r', (op[1], 0.0, 0), (op[1] + c, 0.025, op[3]), M.trim)
    # same casing seen from the foyer side
    box('entry_case_head_f', (op[0] - c, -0.145, op[3]), (op[1] + c, -0.12, op[3] + 0.15), M.trim)
    box('entry_case_l_f', (op[0] - c, -0.145, 0), (op[0], -0.12, op[3]), M.trim)
    box('entry_case_r_f', (op[1], -0.145, 0), (op[1] + c, -0.12, op[3]), M.trim)
    box('entry_reveal_l', (op[0] - 0.005, -0.12, 0), (op[0], 0.0, op[3]), M.trim)
    box('entry_reveal_r', (op[1], -0.12, 0), (op[1] + 0.005, 0.0, op[3]), M.trim)
    box('entry_reveal_t', (op[0], -0.12, op[3]), (op[1], 0.0, op[3] + 0.005), M.trim)
    import millwork
    millwork.inset_panels()
    # foyer
    wall_with_holes_y('foyer_wall_back', -2.48, .3, 3.6, [(1.55,2.50,0.,2.05)], side=-1)
    box('foyer_wall_l', (0.3, -2.6, 0), (0.42, -0.12, CEIL), M.wall)
    box('foyer_wall_r', (3.5, -2.6, 0), (3.62, -0.12, CEIL), M.wall)
    box('foyer_ceiling', (0.3, -2.6, CEIL - 0.25), (3.6, -0.12, CEIL - 0.2), M.ceiling)
    millwork.front_leaf()
    cyl('foyer_light', (2.0, -1.3, CEIL - 0.26), 0.15, 0.02, M.can).visible_glossy = False
    from buffet import console
    console()

    # --- right wall: wallpaper alcove for sideboard, then paneled wall, then fridge wall
    box('wall_right_a', (ALCOVE_X - 0.035, -0.12, 0), (ROOM_W + 0.4, ALCOVE_Y[0], CEIL), M.wall)
    box('wall_alcove', (ALCOVE_X, ALCOVE_Y[0], 0), (ALCOVE_X + 0.12, ALCOVE_Y[1], CEIL), M.wall)
    box('wallpaper', (ALCOVE_X - 0.002, ALCOVE_Y[0], 0.12), (ALCOVE_X, ALCOVE_Y[1], 2.42), M.wallpaper)
    import mural, side_hall
    mural.outline()
    side_hall.add()
    box('alcove_head', (ROOM_W, ALCOVE_Y[0], 2.42), (ALCOVE_X, ALCOVE_Y[1], CEIL), M.wall)
    box('alcove_head_trim', (ROOM_W - 0.02, ALCOVE_Y[0], 2.40), (ROOM_W + 0.02, ALCOVE_Y[1], 2.46), M.trim)
    # --- baseboards
    box('base_window', (0, 0, 0), (0.018, KITCHEN_END, 0.16), M.trim)
    box('base_entry_l', (0, 0, 0), (op[0] - c, 0.018, 0.16), M.trim)
    box('base_entry_r', (op[1] + c, 0, 0), (ALCOVE_X, 0.018, 0.16), M.trim)
    box('base_alcove', (ALCOVE_X - 0.018, ALCOVE_Y[0], 0), (ALCOVE_X, ALCOVE_Y[1], 0.12), M.trim)


    # --- kitchen back wall with hall doorway
    hall = (2.10, 2.85, 0.0, 2.10)
    wall_with_holes_y('wall_kitchen_back', KITCHEN_END, -0.12, ROOM_W + 0.12, [hall], side=1)
    box('hall_case_l', (hall[0] - 0.08, KITCHEN_END - 0.02, 0), (hall[0], KITCHEN_END, hall[3]), M.trim)
    box('hall_case_r', (hall[1], KITCHEN_END - 0.02, 0), (hall[1] + 0.08, KITCHEN_END, hall[3]), M.trim)
    box('hall_case_t', (hall[0] - 0.08, KITCHEN_END - 0.02, hall[3]), (hall[1] + 0.08, KITCHEN_END, hall[3] + 0.12), M.trim)
    box('hall_back', (1.8, KITCHEN_END + 1.2, 0), (3.2, KITCHEN_END + 1.3, CEIL), M.wall)
    box('hall_side', (2.9, KITCHEN_END, 0), (3.0, KITCHEN_END + 1.3, CEIL), M.wall)
    box('hall_side_l', (1.7, KITCHEN_END, 0), (1.8, KITCHEN_END + 1.3, CEIL), M.wall)
    box('hall_floor', (1.8, KITCHEN_END, -0.02), (3.2, KITCHEN_END + 1.3, 0.0), M.floor)
    side_hall.background_gate()
    cyl('hall_mirror', (2.45, KITCHEN_END + 1.19, 1.45), 0.17, 0.02, M.brass, axis='Y')
    cyl('hall_mirror_glass', (2.45, KITCHEN_END + 1.18, 1.45), 0.155, 0.02, M.mirror, axis='Y')
    box('hall_ceiling', (1.8, KITCHEN_END, SOFFIT), (3.2, KITCHEN_END + 1.3, SOFFIT + 0.05), M.ceiling)
    l = bpy.data.lights.new('hall_light', 'POINT'); l.energy = 40; l.color = (1, 0.9, 0.8)
    _link(bpy.data.objects.new('hall_light', l)).location = (2.45, KITCHEN_END + 0.6, 2.3)


def build_ceiling():
    # dining tray ceiling
    box('ceiling_dining', (-0.12, -0.12, CEIL), (ALCOVE_X + 0.12, DINING_L, CEIL + 0.05), M.ceiling)
    # perimeter step (tray) — inner opening ~0.32 m from walls
    w = 0.32
    box('tray_left', (0, 0, SOFFIT + 0.06), (w, DINING_L, CEIL), M.ceiling)
    box('tray_right', (ROOM_W - w, 0, SOFFIT + 0.06), (ALCOVE_X, DINING_L, CEIL), M.ceiling)
    box('tray_entry', (0, 0, SOFFIT + 0.06), (ALCOVE_X, w, CEIL), M.ceiling)
    # beams: center longitudinal + kitchen header
    box('beam_kitchen', (-0.12, DINING_L - 0.15, SOFFIT - 0.05), (ROOM_W + 0.12, DINING_L + 0.15, CEIL), M.ceiling)
    # crown trims (thin lines that read as the stepped molding)
    for nm, a, b in [('crown_l', (w - 0.02, w, SOFFIT + 0.04), (w + 0.01, DINING_L, SOFFIT + 0.08)),
                     ('crown_r', (ROOM_W - w - 0.01, w, SOFFIT + 0.04), (ROOM_W - w + 0.02, DINING_L, SOFFIT + 0.08)),
                     ('crown_e', (w, w - 0.02, SOFFIT + 0.04), (ROOM_W - w, w + 0.01, SOFFIT + 0.08))]:
        box(nm, a, b, M.trim)
    # kitchen ceiling (lower) + recessed cans
    box('ceiling_kitchen', (-0.12, DINING_L, SOFFIT), (ROOM_W + 0.12, KITCHEN_END + 0.12, SOFFIT + 0.05), M.ceiling)
    for p in [(1.0, 5.6), (2.4, 5.6), (1.0, 6.9), (2.4, 6.9)]:
        cyl(f'can_{p}', (*p, SOFFIT - 0.002), 0.06, 0.004, M.can)


# ---------------------------------------------------------------- furniture
def build_table():
    from dining import table
    return table()


def build_chairs():
    from dining import chairs
    return chairs()


def build_piano():
    from piano import build
    return build()


def build_sideboard():
    import buffet
    buffet.build()
    buffet.mirror()
    buffet.plant()


def build_armchair():
    from lounge import build
    return build()


def build_kitchen():
    ky0 = DINING_L + 0.35          # start of the sink run along the window wall
    D = 0.62
    # run along window wall (sink run)
    box('k_run1', (0, ky0, 0.10), (D, KITCHEN_END, 0.90), M.navy, bevel=0.003)
    box('k_kick1', (0.05, ky0, 0), (D - 0.05, KITCHEN_END, 0.10), M.black)
    box('k_ctr1', (0, ky0 - 0.02, 0.90), (D + 0.03, KITCHEN_END, 0.93), M.quartz, bevel=0.003)
    # back run
    bx1 = 1.95
    box('k_run2', (D, KITCHEN_END - D, 0.10), (bx1, KITCHEN_END, 0.90), M.navy, bevel=0.003)
    box('k_kick2', (D, KITCHEN_END - D + 0.05, 0), (bx1, KITCHEN_END, 0.10), M.black)
    box('k_ctr2', (D, KITCHEN_END - D - 0.03, 0.90), (bx1 + 0.02, KITCHEN_END, 0.93), M.quartz, bevel=0.003)
    # door/drawer fronts
    for i, (ya, yb) in enumerate([(ky0 + 0.02, ky0 + 0.45), (ky0 + 0.47, ky0 + 1.05), (ky0 + 1.07, ky0 + 1.65)]):
        box(f'k_door1_{i}', (D, ya, 0.14), (D + 0.02, yb, 0.86), M.navy, bevel=0.006)
        box(f'k_pull1_{i}', (D + 0.02, (ya + yb) / 2 - 0.08, 0.76), (D + 0.035, (ya + yb) / 2 + 0.08, 0.775), M.brass)
    for i, (xa, xb) in enumerate([(D + 0.02, 1.10), (1.12, 1.52), (1.54, bx1 - 0.02)]):
        for j, (za, zb) in enumerate([(0.70, 0.86), (0.42, 0.68), (0.14, 0.40)]):
            box(f'k_drw{i}{j}', (xa, KITCHEN_END - D - 0.02, za), (xb, KITCHEN_END - D, zb), M.navy, bevel=0.006)
            box(f'k_dpull{i}{j}', ((xa + xb) / 2 - 0.06, KITCHEN_END - D - 0.035, zb - 0.06),
                ((xa + xb) / 2 + 0.06, KITCHEN_END - D - 0.02, zb - 0.045), M.brass)
    # dishwasher front (stainless) near the dining end
    box('k_dw', (D, ky0 + 0.02, 0.12), (D + 0.025, ky0 + 0.45, 0.88), M.steel, bevel=0.004)
    # sink + faucet
    box('k_sink', (0.12, 5.55, 0.85), (0.50, 6.10, 0.931), M.steel)
    from joinery import tube, disk, block, lathe
    lathe('k_faucet base',None,(.082,5.82,.93),
          [(0,.034),(.01,.034),(.015,.021),(.104,.021),(.109,.016)], M.brass)
    arc=[(.183-.101*math.cos(q*math.pi/24),5.82,1.218+.101*math.sin(q*math.pi/24))
         for q in range(25)]
    tube('k_faucet',None,[(.082,5.82,1.03)]+arc+[(.284,5.82,1.18)],.013,M.brass,20)
    disk('k_spout',None,(.284,5.82,1.17),.018,.065,M.brass)
    disk('k_tap',None,(.082,5.797,1.011),.018,.035,M.brass,(0,-1,0))
    tube('k_tap lever',None,[(.082,5.781,1.022),(.115,5.781,1.086)],.005,M.brass)
    # backsplash tile (full height on back wall over the counter, and behind sink run)
    box('k_tile_back', (0, KITCHEN_END - 0.01, 0.93), (bx1, KITCHEN_END, SOFFIT), M.tile)
    block('k_tile_side',None,(.006,(ky0+KITCHEN_END)/2,.99),
          (KITCHEN_END-ky0,.012,.12),M.tile,0,rot=(0,0,math.pi/2))
    # floating oak shelves
    box('k_shelf1', (0.85, KITCHEN_END - 0.26, 1.78), (1.65, KITCHEN_END - 0.01, 1.82), M.oak_x, bevel=0.003)
    box('k_shelf2', (1.05, KITCHEN_END - 0.26, 1.42), (1.85, KITCHEN_END - 0.01, 1.46), M.oak_x, bevel=0.003)
    for k in range(4):
        cyl(f'k_bowl{k}', (0.95 + k * 0.10, KITCHEN_END - 0.13, 1.85), 0.08 - k * 0.01, 0.05, M.pot)
        cyl(f'k_cup{k}', (1.20 + k * 0.12, KITCHEN_END - 0.13, 1.50), 0.035, 0.08, M.pot)
    cbox('k_art', (1.30, KITCHEN_END - 0.08, 2.00), (0.24, 0.02, 0.30), M.trim)
    # globe pendants over the corner
    for i, (px, py, h) in enumerate([(0.75, 6.55, 1.70), (0.95, 6.85, 1.55)]):
        cyl(f'globe_rod{i}', (px, py, (h + SOFFIT) / 2), 0.004, SOFFIT - h, M.brass)
        sphere(f'globe{i}', (px, py, h - 0.09), 0.10, M.globe)
    # fridge against the right wall facing the room
    fx1 = ROOM_W - 0.02
    box('fridge', (fx1 - 0.75, 5.35, 0), (fx1, 6.25, 1.78), M.steel, bevel=0.01)
    box('fridge_split', (fx1 - 0.76, 5.79, 0.55), (fx1 - 0.74, 5.81, 1.78), M.black)
    for yy in (5.74, 5.86):
        tube(f'fridge_handle{yy}',None,[(fx1-.75-.087*math.sin(math.pi*j/24)**.54,yy,.644+.967*j/24)
                                     for j in range(25)],.015,M.steel,16)
    block('fridge_lower door',None,(fx1-.749,5.80,.281),(.028,.888,.523),M.steel,.012)
    tube('fridge_freezer bar',None,
         [(fx1-.761-.054*math.sin(math.pi*j/20)**.34,5.428+.744*j/20,.476) for j in range(21)],.015,M.steel,16)
    box('fridge_cab', (fx1 - 0.65, 5.30, 1.95), (fx1, 6.30, SOFFIT), M.trim)
    block('k_trash',None,(.326,ky0-.155,.292),(.39,.26,.58),M.white_plastic,.024,segments=5)
    block('k_trash lid',None,(.326,ky0-.155,.595),(.395,.265,.035),M.white_plastic,.013,segments=4)


def build_pendant():
    """Faceted origami paper lantern (~21\" wide) over the table."""
    import finishes
    cx, cy = TABLE_C
    zc = 1.915
    R, H = 0.267, 0.328
    # Fine accordion folds with chevrons at the shoulders. Keep the original
    # angular parameterisation and single mesh for the plan and studio atlas.
    seg = 48
    finishes.paper_pleats(M.paper,cx,cy,zc,seg/2)
    rings = [(-.5,.12),(-.39,.552),(-.25,.823),(-.089,.99),
             (.089,.99),(.25,.823),(.39,.552),(.5,.12)]
    verts, faces = [], []
    for row,(hz,rr) in enumerate(rings):
        for i in range(seg):
            a=(i+.5)*math.tau/seg
            fold=1 if i%2==0 else -1
            dr=[0,.046,.076,.027,.027,.076,.046,0][row]
            dz=[0,-.024,-.064,-.031,.031,.064,.024,0][row]
            r=R*rr*(1+dr*fold)
            verts.append((cx+r*math.cos(a),cy+r*math.sin(a),zc+(hz+dz*fold)*H))
    for ri in range(len(rings)-1):
        for j in range(seg):
            a,b=ri*seg+j,ri*seg+(j+1)%seg
            c,d=b+seg,a+seg
            if (ri<3)==bool(j%2):
                faces.extend([(a,b,c),(a,c,d)])
            else:
                faces.extend([(a,b,d),(d,b,c)])
    me = bpy.data.meshes.new('lantern'); me.from_pydata(verts, [], faces); me.materials.append(M.paper)
    ob = _link(bpy.data.objects.new('lantern', me))
    ob.visible_shadow = False
    cyl('lantern_rod', (cx, cy, (zc + H / 2 + CEIL) / 2), 0.006, CEIL - zc - H / 2, M.brass)
    cyl('lantern_canopy', (cx, cy, CEIL - 0.008), 0.06, 0.012, M.brass)
    # paper lanterns are open at the bottom: most light goes down, a little glows sideways/up through the paper
    l = bpy.data.lights.new('lantern_bulb', 'SPOT')
    l.energy = 110; l.color = (1.0, 0.80, 0.56); l.shadow_soft_size = 0.15
    l.spot_size = math.radians(150); l.spot_blend = 0.6
    o = _link(bpy.data.objects.new('lantern_bulb', l)); o.location = (cx, cy, zc - 0.05)   # spot points -Z (down)
    g = bpy.data.lights.new('lantern_glow', 'POINT')
    g.energy = 20; g.color = (1.0, 0.80, 0.56); g.shadow_soft_size = 0.18
    _link(bpy.data.objects.new('lantern_glow', g)).location = (cx, cy, zc)


def build_rug(key, size_ft, tex_dir, tile_m=0.55):
    w, l = size_ft[0] * FT, size_ft[1] * FT
    cx, cy = TABLE_C
    th = 0.010 if key != 'current' else 0.012
    mat = rug_material(key, tex_dir, tile_m, size_ft)
    ob = box('rug', (cx - w / 2, cy - l / 2, 0.0), (cx + w / 2, cy + l / 2, th), mat, bevel=0.004)
    ob.modifiers['bev'].segments = 3
    return ob


# ---------------------------------------------------------------- lights / world / cameras
def build_lights():
    # sun from the window side
    s = bpy.data.lights.new('sun', 'SUN')
    s.energy = 3.2; s.color = (1.0, 0.93, 0.83); s.angle = math.radians(1.5)
    so = _link(bpy.data.objects.new('sun', s))
    so.rotation_euler = (math.radians(58), 0, math.radians(-75))
    # window skylight fill (area lights just outside each window, pointing in)
    for i, (y0, y1, z0, z1) in enumerate([(1.05, 1.85, 0.8, 2.22), (2.10, 3.10, 1.55, 2.15), (3.30, 4.10, 0.8, 2.22),
                                          (5.30, 6.30, 1.05, 2.05)]):
        a = bpy.data.lights.new(f'winfill{i}', 'AREA')
        a.shape = 'RECTANGLE'; a.size = y1 - y0; a.size_y = z1 - z0
        a.energy = 260 * (y1 - y0) * (z1 - z0); a.color = (0.85, 0.92, 1.0)
        o = _link(bpy.data.objects.new(f'winfill{i}', a))
        o.location = (-0.15, (y0 + y1) / 2, (z0 + z1) / 2)
        # point INTO the room (+X), tilted down: skylight travels downward through a window
        o.rotation_euler = Vector((math.cos(math.radians(25)), 0, -math.sin(math.radians(25)))).to_track_quat('-Z', 'Y').to_euler()
    # foyer daylight through the front door transom + general bounce
    a = bpy.data.lights.new('foyer_fill', 'AREA'); a.size = 2.0; a.energy = 60; a.color = (1, 0.95, 0.88)
    o = _link(bpy.data.objects.new('foyer_fill', a)); o.location = (2.0, -1.3, CEIL - 0.3)
    o.visible_glossy = False   # stand-in light: no fake hotspot on the floor
    # soft room fill (ceiling bounce stand-in)
    a = bpy.data.lights.new('room_fill', 'AREA'); a.size = 2.5; a.size_y = 3.5; a.shape = 'RECTANGLE'; a.energy = 25
    a.color = (1, 0.95, 0.9)
    o = _link(bpy.data.objects.new('room_fill', a)); o.location = (TABLE_C.x, TABLE_C.y, CEIL - 0.12)
    o.visible_camera = False


def build_world():
    w = bpy.data.worlds.new('world'); bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.75, 0.82, 0.95, 1); bg.inputs[1].default_value = 0.6


def add_camera(name, loc, target, lens=24.0, ortho=None, clip_start=0.05):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens; cam.sensor_width = 36; cam.sensor_fit = 'AUTO'
    cam.clip_start = clip_start; cam.clip_end = 60
    if ortho:
        cam.type = 'ORTHO'; cam.ortho_scale = ortho
    ob = _link(bpy.data.objects.new(name, cam))
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


VIEWS = {
    # from the foyer through the cased opening, looking toward the kitchen (like IMG_4051/4052)
    'toward_kitchen': dict(loc=(2.05, -0.75, 1.55), target=(1.85, 4.2, 0.55), lens=22, res=(1200, 1600)),
    # from the kitchen looking back to the entry (like IMG_4049/4050)
    'toward_entry': dict(loc=(1.55, 6.9, 1.55), target=(2.0, 1.2, 0.45), lens=22, res=(1200, 1600)),
    # standing beside the piano, looking across at the sideboard (shows rug clearance)
    'across_room': dict(loc=(0.75, 4.40, 1.60), target=(2.6, 1.6, 0.35), lens=24, res=(1600, 1200)),
    # true plan view to judge footprint / chair clearance (lantern & ceiling hidden)
    'plan': dict(loc=(TABLE_C.x, TABLE_C.y, 2.45), target=(TABLE_C.x, TABLE_C.y, 0), ortho=5.6, res=(1200, 1400),
                 clip_start=0.01),
}


def build_room(tex_dir):
    build_materials()
    build_floor(); build_walls(); build_ceiling()
    build_table(); build_chairs(); build_piano(); build_sideboard(); build_armchair()
    build_kitchen(); build_pendant(); build_lights(); build_world()
    for k, v in VIEWS.items():
        add_camera(k, v['loc'], v['target'], v.get('lens', 24), v.get('ortho'), v.get('clip_start', 0.05))


# ---------------------------------------------------------------- lighting presets
LIGHTING = {
    # bright sunny morning: sun patches through the west windows, lamps off
    'sunny': dict(sun=4.0, win=14, garden=2.6, world=0.6, lantern=0, globes=0, cans=0, fill=25, foyer=60,
                  wb=5900, tint=4, exposure=0.2, label='Sunny morning'),
    # flat grey afternoon: no direct sun, dim window light, lantern on
    'overcast': dict(sun=0, win=10, garden=0.9, world=0.35, lantern=55, globes=1, cans=1, fill=12, foyer=30,
                     wb=5500, tint=4, exposure=-0.6, label='Overcast afternoon'),
    # after dark: everything from lamps (warm), white balance only partly corrected like a phone does
    'evening': dict(sun=0, win=0, garden=0.0, world=0.0, lantern=110, globes=1, cans=1, fill=0, foyer=15,
                    wb=5100, tint=0, exposure=-0.6, label='Evening, lamps on'),
}


def _emit(mat, strength):
    for n in mat.node_tree.nodes:
        if n.type == 'EMISSION':
            n.inputs[1].default_value = strength


def set_lighting(name):
    p = LIGHTING[name]
    ob = bpy.data.objects
    ob['sun'].data.energy = p['sun']
    for o in ob:
        if o.name.startswith('winfill'):
            o.data.energy = p['win'] * o.data.size * o.data.size_y
    ob['lantern_bulb'].data.energy = p['lantern']
    ob['lantern_glow'].data.energy = p['lantern'] * 0.08
    _emit(M.paper, 0.10 if p['lantern'] else 0.0)
    _emit(M.globe, 18.0 * p['globes'])
    _emit(M.can, 40.0 * p['cans'])
    _emit(M.garden, p['garden'])
    ob['room_fill'].data.energy = p['fill']
    ob['foyer_fill'].data.energy = p['foyer']
    ob['side_passage_fill'].data.energy = dict(sunny=10,overcast=24,evening=.6)[name]
    ob['hall_light'].data.energy = 40 if name == 'evening' else 15
    w = bpy.context.scene.world.node_tree.nodes['Background']
    w.inputs[1].default_value = p['world']
    vs = bpy.context.scene.view_settings
    vs.use_white_balance = True
    vs.white_balance_temperature = p['wb']
    vs.white_balance_tint = p.get('tint', 0)
    vs.exposure = p['exposure']
