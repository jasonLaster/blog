"""Build the newer Wayfair alternatives in the existing room coordinate system."""
import bpy
import room

def clear():
    for key in ('rug','rug_fringe'):
        obj=bpy.data.objects.get(key)
        if obj:bpy.data.objects.remove(obj,do_unlink=True)

def build(k,r,tex):
    clear()
    if 'pile_in' not in r:
        return room.build_rug(r['texture'],r['size_ft'],tex,r['tile_m'])
    width,length=[x*room.FT for x in r['size_ft']]
    fringe=r.get('fringe_m',0)
    body=length-2*fringe
    thick=r['pile_in']*room.IN
    cx,cy=room.TABLE_C
    mat=room.rug_material(k,tex,r['tile_m'],(width/room.FT,body/room.FT))
    nodes=mat.node_tree.nodes
    fabric=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bump=next(n for n in nodes if n.type=='BUMP')
    if k.startswith('lahjar'):
        # Wool with a little viscose, low relief with a soft, tinted sheen.
        rough,sheen,height,strength=.855,.19,.00135,.31
    elif k=='molly':
        rough,sheen,height,strength=.90,.15,.0011,.28
    else:
        rough,sheen,height,strength=.95,.105,.0032,.42
    fabric.inputs['Roughness'].default_value=rough
    fabric.inputs['Sheen Weight'].default_value=sheen
    bump.inputs['Distance'].default_value=height
    bump.inputs['Strength'].default_value=strength
    # Use the two short edges for fringe without changing the overall size.
    rug=room.box('rug',(cx-width/2,cy-body/2,0.),(cx+width/2,cy+body/2,thick),mat,bevel=min(.0038,.43*thick))
    rug.modifiers['bev'].segments=3
    if fringe:
        import fringe as edging
        edging.add(k,width,body,thick,fringe)
    return rug
