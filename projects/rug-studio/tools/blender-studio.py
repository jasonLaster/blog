"""Portable Blender 5.3 scene set. Build with blender -b -P tools/blender-studio.py."""
from pathlib import Path
import sys, json
base=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(base/'engine'))
import bpy, numpy as np, OpenImageIO as oiio
from mathutils import Matrix,Vector
from cycles_scene import RUGS, TEX, room, rug, lighting
from live_render import prepare
sys.path.insert(0,str(base/'tools'))
import edition

def balance_matrix(scene,light):
    """Sample Blender's scene-linear transform before the display curve."""
    lighting(light)
    # Offset the RGB basis to keep the calibration pixels in gamut. Fit in
    # linear light, with a separate deterministic grid to verify the result.
    rng=np.random.default_rng(132)
    basis=rng.uniform(.4,1.9,(120,3))
    pixels=np.vstack([basis,rng.uniform(.15,1.35,(60,3))])
    test=bpy.data.images.new('Balance probe',width=len(pixels),height=1,alpha=True,float_buffer=True)
    test.pixels[:]=np.column_stack([pixels,np.ones(len(pixels))]).ravel()
    path=base/'cache'/('balance-'+light+'.png')
    test.save_render(str(path),scene=scene)
    bpy.data.images.remove(test)
    rgb=oiio.ImageBuf(str(path)).get_pixels(oiio.FLOAT)[0,:,:3].astype('float64')
    raw=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)*8
    assert raw.min()>0 and raw.max()<8
    mat=np.linalg.lstsq(basis,raw[:len(basis)],rcond=None)[0]
    err=np.max(np.abs(pixels[len(basis):]@mat-raw[len(basis):]))
    assert err<.0003,(light,err)
    return mat.T

def set_input(group,socket,value):
    if isinstance(value,bpy.types.NodeSocket):
        group.links.new(value,socket)
    else:socket.default_value=value

def finish(light,matrix):
    """Native compositor equivalent of cycles_scene.grade. No scripts in the file."""
    g=bpy.data.node_groups.new(light.title()+' · Camera and print curve','CompositorNodeTree')
    g.interface.new_socket(name='Image',in_out='INPUT',socket_type='NodeSocketColor')
    g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    def create(kind,col,row,op='',ins=(),label=''):
        node=g.nodes.new(kind)
        node.location=(col*225,row*260)
        if op:node.operation=op
        if label:node.label=label
        for i,value in enumerate(ins):
            if value is not None:set_input(g,node.inputs[i],value)
        return node
    def vec(c,r,op,ins,label=''):
        n=create('ShaderNodeVectorMath',c,r,op,ins,label)
        return n.outputs[1 if op=='DOT_PRODUCT' else 0]
    def math(c,r,op,ins,label=''):
        return create('ShaderNodeMath',c,r,op,ins,label).outputs[0]
    def convert(c,source,from_space,to_space):
        n=create('CompositorNodeConvertColorSpace',c,0,ins=[source])
        n.from_color_space=from_space;n.to_color_space=to_space
        return n.outputs[0]
    source=create('NodeGroupInput',0,0).outputs[0]
    channels=[vec(1,1-i,'DOT_PRODUCT',[source,tuple(row)],'Balance · '+'RGB'[i]) for i,row in enumerate(matrix)]
    tone=create('ShaderNodeCombineXYZ',2,0,ins=channels).outputs[0]
    tone=vec(3,0,'MAXIMUM',[tone,(0,)*3])
    tone=vec(4,0,'MINIMUM',[tone,(8,)*3],'16-bit negative')
    rgb=create('ShaderNodeSeparateXYZ',5,1,ins=[tone]).outputs
    m=math(6,1,'MAXIMUM',[rgb[0],rgb[1]])
    m=math(7,1,'MAXIMUM',[m,rgb[2]])
    m=math(8,1,'MAXIMUM',[m,.6],'Shoulder threshold')
    power=math(9,2,'MULTIPLY_ADD',[m,-2.5,1.5])
    falloff=math(10,2,'EXPONENT',[power])
    shoulder=math(11,2,'MULTIPLY_ADD',[falloff,-.4,1])
    scale=math(12,1,'DIVIDE',[shoulder,m])
    compressed=vec(13,0,'SCALE',[tone,None,None,scale],'Protect highlights')
    rgb=convert(14,compressed,'scene_linear','sRGB')
    u=vec(15,1,'MULTIPLY_ADD',[rgb,(2,)*3,(-1,)*3])
    u=vec(16,1,'MINIMUM',[u,(0,)*3])
    v=vec(15,-1,'SUBTRACT',[(1,)*3,rgb])
    v=vec(16,-1,'MULTIPLY',[v,rgb])
    toe=vec(17,0,'MULTIPLY',[v,u])
    adjusted=vec(18,0,'MULTIPLY_ADD',[toe,(.4,)*3,rgb],'Dark tones')
    output=convert(19,adjusted,'sRGB','scene_linear')
    create('NodeGroupOutput',20,0,ins=[output])
    return g

def compositor(scene,grade):
    group=bpy.data.node_groups.new(scene.name,'CompositorNodeTree')
    group.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    rl=group.nodes.new('CompositorNodeRLayers');rl.scene=scene;rl.location=(-330,0)
    process=group.nodes.new('CompositorNodeGroup');process.node_tree=grade
    process.location=(0,0);process.width=240
    final=group.nodes.new('NodeGroupOutput');final.location=(340,0)
    group.links.new(rl.outputs[0],process.inputs[0]);group.links.new(process.outputs[0],final.inputs[0])
    effect=scene.compositor_effects.new('Rug Studio · Lighting and color')
    effect.node_group=group
    effect.enable_for_render=True
    scene.render.use_compositing=True

def add_camera(scene,name):
    cfg=json.loads((base/'tools'/(name+'.json')).read_text())
    obj=scene.camera.copy()
    obj.name=name.title();obj.data=scene.camera.data.copy()
    scene.collection.objects.link(obj)
    obj.location=cfg['eye']
    obj.rotation_mode='QUATERNION'
    obj.rotation_quaternion=Matrix([Vector(cfg['right']),Vector(cfg['up']),-Vector(cfg['forward'])]).transposed().to_quaternion()
    obj.data.sensor_fit='VERTICAL';obj.data.sensor_height=36;obj.data.lens=18/cfg['t']
    return obj

def make_lights(scene):
    emissive={room.M.paper,room.M.globe,room.M.can,room.M.garden}
    moving=[o for o in scene.objects if o.type=='LIGHT' or any(s.material in emissive for s in o.material_slots)]
    sets={}
    for light in ['overcast','sunny','evening']:
        matrix=balance_matrix(scene,light)
        materials={m:m.copy() for m in emissive}
        for source,m in materials.items():m.name=source.name+' · '+light.title()
        lamps=bpy.data.collections.new('Lighting · '+light.title())
        for obj in moving:
            new=obj.copy()
            # set_lighting revisits every object whose name begins with
            # winfill. Freeze each copy before preparing the next scene.
            new.name=obj.name.replace('winfill','Window fill ')+' · '+light.title()
            new.data=obj.data.copy()
            for slot in new.material_slots:
                if slot.material in materials:slot.material=materials[slot.material]
            lamps.objects.link(new)
        world=scene.world.copy()
        world.name='Sky · '+light.title()
        sets[light]=(lamps,world,finish(light,matrix))
    for obj in moving:bpy.data.objects.remove(obj,do_unlink=True)
    scene.view_settings.use_white_balance=False
    scene.view_settings.exposure=0
    return sets

def add_uv(obj):
    # Solid texture view needs UVs. The Cycles material still uses its
    # original object-coordinate mapping at the actual scale of the weave.
    mesh=obj.data
    uv=mesh.uv_layers.new(name='Display')
    mat=mesh.materials[0]
    nt=mat.node_tree
    nt.nodes.active=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image.name.endswith(('_full.png','_color.png')))
    w,h,_=obj.dimensions
    for i,loop in enumerate(mesh.loops):
        x,y,_=mesh.vertices[loop.vertex_index].co
        uv.data[i].uv=(.5+(x-room.TABLE_C.x)/w,.5+(y-room.TABLE_C.y)/h)

def main():
    (base/'cache').mkdir(exist_ok=True)
    source=prepare(96)
    edition.more_cameras(source)
    source.name='Construction'
    source.render.resolution_x=1600;source.render.resolution_y=1200
    source.render.resolution_percentage=100
    source.render.image_settings.file_format='PNG';source.render.image_settings.color_depth='16'
    camera=add_camera(source,'windows')
    add_camera(source,'kitchen')
    source.camera=camera
    # The live renderer calls surround() for wide angles. The packed scene
    # needs the same camera coverage, replicated with each light collection.
    beyond=room.box('garden_extension',(-3.014,-25,-19),(-3.007,32,21),room.M.garden)
    beyond.visible_diffuse=beyond.visible_glossy=beyond.visible_shadow=False
    beyond.visible_transmission=beyond.visible_volume_scatter=False
    lights=make_lights(source)
    common=bpy.data.collections.new('Dining room')
    source.collection.children.link(common)
    edition.arrange(source,common)
    labels={'lahjargold':'Lahjar Gold','lahjarnavy':'Lahjar Navy','lahjarred':'Lahjar Red','molly':'Molly Brick-Bark',
            'waville':'Waville Terra','aevry':'Aevry Tan','current':'Current rug','navy':'Elfriede Navy',
            'charcoal':'Elfriede Charcoal','gray':'Handwoven Gray','tan':'Helton Tan'}
    choices={}
    for key,name in labels.items():
        obj=rug(key)
        add_uv(obj)
        group=bpy.data.collections.new('Rug · '+name)
        fringe=bpy.data.objects.get('rug_fringe')
        for part in [obj,fringe] if fringe else [obj]:
            part.name=name+(' · fringe' if part==fringe else ' · body')
            group.objects.link(part);source.collection.objects.unlink(part)
        choices[key]=group
    scenes={}
    for k,group in choices.items():
        for light,(lamps,world,grade) in lights.items():
            sc=source.copy();sc.name=labels[k]+' · '+light.title()
            sc.world=world
            sc.collection.children.link(lamps)
            sc.collection.children.link(group)
            sc.render.filepath='//renders/'+k+'-'+light+'.png'
            sc['rug_key']=k;sc['lighting']=light
            sc['size_inches']=[round(x*12) for x in RUGS[k]['size_ft']]
            if RUGS[k]['url']:sc['wayfair']=RUGS[k]['url']
            compositor(sc,grade)
            edition.bookmarks(sc)
            scenes[(k,light)]=sc
    bpy.context.window.scene=scenes[('lahjargold','overcast')]
    bpy.data.scenes.remove(source)
    bpy.context.view_layer.update()
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.shading.type='SOLID';space.shading.color_type='TEXTURE'
            space.shading.light='STUDIO';space.shading.show_shadows=True
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=2
    readme=bpy.data.texts.new('Rug Studio instructions.txt')
    readme.write(edition.HELP)
    for img in list(bpy.data.images):
        if img.source!='FILE':continue
        if not img.users:bpy.data.images.remove(img);continue
        path=Path(img.filepath)
        assert path.parent==Path(TEX) and path.suffix=='.png',path
        img.pack()
        img.filepath_raw='//textures/'+path.name
        for pf in img.packed_files:pf.filepath=img.filepath_raw
    assert len(bpy.data.scenes)==33
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(base/'cache/Dining-Room.blend'),compress=True,relative_remap=False)
    print('Saved 33 linked scenes',flush=True)
if __name__=='__main__':main()
