"""Bake Cycles radiance to the original evaluated geometry for a movable web camera.

Run inside Blender. Box charts use local coordinates, with a separate chart for
each face direction. Both cube bevels and curved ornaments share edge gutters.
The pendant is unrolled along its faceted rings. UV coordinates are deterministic
across lighting presets. One vertex buffer per atlas, no browser scene rebuild.
"""
import os,sys,math,struct,argparse,json,time
from pathlib import Path
from collections import defaultdict
sys.path.insert(0,os.path.dirname(__file__))
from cycles_scene import *

p=argparse.ArgumentParser()
p.add_argument('--part',choices=['room','dining'],default='room')
p.add_argument('--size',type=int,default=4096)
p.add_argument('--samples',type=int,default=96)
p.add_argument('--light',default='overcast',choices=LIGHTS)
p.add_argument('--rug',default='gray',choices=RUGS)
p.add_argument('--dir',default='atlas')
p.add_argument('--cpu',action='store_true')
p.add_argument('--skip',action='store_true')
p.add_argument('--passes',default='all')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
sc=setup(args.samples)
if args.cpu:sc.cycles.device='CPU'
rug(args.rug)
lighting(args.light)
# Match the foyer extensions in the custom-camera render.
for start,end in [(.40,.60),(3.40,3.52)]:
    room.box('foyer_edge',(start,-2.6,-.02),(end,-.1,0.),room.M.floor_x)
sc.render.image_settings.color_mode='RGB'
out=HERE.parent/'cache'/args.dir
out.mkdir(exist_ok=True,parents=True)
sz=args.size
pad=max(4,round(sz/490))
target=Vector((1.98,2.3,1.2))
def group(name):
    if name in ('rug','rug_fringe'):return None
    if name.startswith(('floor_dining','table_', 'apron_', 'chair0','chair1','chair2','chair3','chair4','chair5')):return 'dining'
    if name.startswith('win') and name.endswith('_glass'):return None # allow garden parallax
    return 'room'

def batch(o):
    if not o.visible_shadow:return 'noshadow'
    if not o.visible_glossy:return 'nogloss'
    return 'default'
def layer(name):
    # The seventh draw range supplies the actual profile to the reflection
    # stencil, and contains a baked fallback on devices without stencil bits.
    if name=='mirror_glass':return 6
    if name in ('lantern','lantern_canopy','lantern_rod'):return 1
    if name.startswith(('ceiling_','tray_','beam_','crown_','can_','sidehall_ceiling','sidehall_next room ceiling')):return 2
    if name.startswith('floor_') or name in ('hall_floor','sidehall_floor','sidehall_edge floor','sidehall_edge sill','sidehall_next room floor'):return 3
    if name == 'garden':return 4
    if name in ('fridge','k_dw'):return 5
    return 0

def density(name, n, c):
    # Prioritize visible grain, wallpaper and eye-level furnishings over
    # exterior or permanently hidden sides. Space is in metres.
    x,y,z=n
    front=(target-c).dot(n)>-0.03
    if name=='garden':return 0.24 if x>0.9 else .01
    if name=='lantern':return 2.35
    if name.startswith(('wall_','base_','ceiling_','tray_','crown_','beam_', 'foyer_', 'hall_', 'alcove_','front_door')):
        if not front:return .04
        return .47 if name.startswith(('hall','foyer','ceiling')) else .8
    if name.startswith('floor_'):
        if z<.5:return .025
        if name=='floor_dining':return .78
        return .93
    if name=='wallpaper':return 2.8 if x<-.9 else .04
    if name.startswith('mural_fans'):return 1.6
    if name.startswith('lead_'):return .8
    if name.startswith('table_top'):return 1.5 if z>0 else 1
    if name.startswith(('fridge','k_','sb_body','sb_cane','sb_door')):return 1.2 if front or z>.8 else .31
    if name.startswith(('chair','table','apron')):return 1
    if name.startswith(('sb','ac_', 'piano', 'bench')):return 1.65
    if name.startswith('sidehall_'):
        if name.startswith(('sidehall_door','sidehall_knob','sidehall_switch','sidehall_rocker')):return 1.15
        return .68 if front else .24
    if name.startswith(('win','rail_')):return .93
    return 1.1

class Chart:
    def __init__(self,name,scale):
        self.name=name;self.scale=scale
        self.x0=self.y0=1e4;self.x1=self.y1=-1e4
        self.area=0
    def add(self,points):
        for x,y in points:
            self.x0=min(x,self.x0);self.x1=max(x,self.x1)
            self.y0=min(y,self.y0);self.y1=max(y,self.y1)
    def size(self,ppm):
        self.w=max(4,math.ceil((self.x1-self.x0)*self.scale*ppm))
        self.h=max(4,math.ceil((self.y1-self.y0)*self.scale*ppm))
        return self.w+2*pad,self.h+2*pad
    def uv(self,co):
        x=(co[0]-self.x0)/max(.000001,self.x1-self.x0)*self.w
        y=(co[1]-self.y0)/max(.000001,self.y1-self.y0)*self.h
        if self.rot:x,y=y,x
        return ((self.left+pad+x)/sz,(self.bottom+pad+y)/sz)

charts={}
class ObjectGroup:
    def __init__(self):
        self.pos=[];self.src=[];self.faces=[];self.mat=[];self.norm=[]
        self.layers=[];self.uv=[];self.names=[]
    def collect(self,o):
        me=o.data
        mx=o.matrix_world
        base=len(self.pos)
        self.src.extend([tuple(v.co) for v in me.vertices])
        self.pos.extend([tuple(mx@v.co) for v in me.vertices])
        norm=mx.to_3x3().inverted().transposed()
        cns=me.corner_normals
        # Blender creates UV-sphere rings in parallel. Canonical vertex and
        # polygon order keeps the same chart assignments across processes.
        # Paired loops preserve each corner normal and the original winding.
        polys=[]
        for poly in me.polygons:
            if poly.area<1e-12:continue
            corners=list(zip(poly.vertices,poly.loop_indices))
            start=min(range(len(corners)),key=lambda j:self.src[base+corners[j][0]])
            corners=corners[start:]+corners[:start]
            polys.append((tuple(self.src[base+vi] for vi,li in corners),corners,poly))
        for coords,corners,poly in sorted(polys,key=lambda p:p[0]):
            self.faces.append([base+vi for vi,li in corners])
            self.mat.append(me.materials[poly.material_index].original)
            self.layers.append(layer(o.name))
            self.names.append(o.name)
            self.norm.extend([tuple((norm@cns[li].vector).normalized()) for vi,li in corners])
            n=poly.normal
            ax=max(range(3),key=lambda i:abs(n[i]))
            key=(o.name, ax, n[ax]>0)
            tx=[(v[(ax+1)%3],v[(ax+2)%3]) for v in coords]
            if o.name=='lantern':
                key=(o.name,0,0)
                tx=[(math.atan2(v[1]-2.30,v[0]-1.98)*.33,v[2]*1.9) for v in coords]
                if max(a for a,b in tx)-min(a for a,b in tx)>1.1:
                    tx=[(a+2*.33*math.pi if a<0 else a,b) for a,b in tx]
            if key not in charts:charts[key]=Chart(o.name,density(o.name,(norm@n).normalized(),mx@poly.center))
            chart=charts[key]
            chart.add(tx)
            self.uv.extend([(chart,uv) for uv in tx])
    def build(self,k,img):
        me=bpy.data.meshes.new('atlas-'+k)
        me.from_pydata(self.pos,[],self.faces)
        matlist=list(dict.fromkeys(self.mat))
        for m in matlist:
            if m not in prepared:
                material=prepared[m]=m.copy()
                nt=material.node_tree
                # A moving camera needs the wood finish to reflect a different
                # part of the room at every angle. Keep grain and diffuse bounce
                # here and evaluate the glossy lobe only in the web floor pass.
                if m in (room.M.floor,room.M.floor_x,room.M.inlay):
                    for bsdf in nt.nodes:
                        if bsdf.type=='BSDF_PRINCIPLED':
                            bsdf.inputs['Specular IOR Level'].default_value=0
                            bsdf.inputs['Coat Weight'].default_value=0
                # Keep pre-join texture coordinates, including rotated chair legs.
                for nd in list(nt.nodes):
                    if nd.type!='TEX_COORD':continue
                    orig=nt.nodes.new('ShaderNodeAttribute')
                    orig.attribute_name='Original'
                    for link in list(nd.outputs['Object'].links):
                        nt.links.new(orig.outputs['Vector'],link.to_socket)
                tex=nt.nodes.new('ShaderNodeTexImage')
                tex.image=img;tex.select=True;nt.nodes.active=tex
            me.materials.append(prepared[m])
        for poly,mat in zip(me.polygons,self.mat):
            poly.material_index=matlist.index(mat)
            poly.use_smooth=True
        me.update()
        attr=me.attributes.new('Original','FLOAT_VECTOR','POINT')
        attr.data.foreach_set('vector',np.array(self.src,'f').ravel())
        me.normals_split_custom_set(self.norm)
        uv=me.uv_layers.new(name="Lightmap")
        assert len(uv.data)==len(self.uv)
        uv.data.foreach_set('uv',np.array([c.uv(t) for c,t in self.uv],'f').ravel())
        me.update()
        obj=bpy.data.objects.new('baked-'+k,me)
        sc.collection.objects.link(obj)
        if k=='noshadow':obj.visible_shadow=False
        elif k=='nogloss':obj.visible_glossy=False
        self.obj=obj
        me.calc_loop_triangles()
        for tri in me.loop_triangles:
            layerid=self.layers[tri.polygon_index]
            name=self.names[tri.polygon_index]
            key=(name,layerid)
            if key not in ranges:ranges[key]=[len(indices[layerid]),0]
            bounds=ranges[key]
            assert bounds[0]+bounds[1]==len(indices[layerid]),name
            bounds[1]+=3
            for vi,li in zip(tri.vertices,tri.loops):
                v=(*self.pos[vi],*uv.data[li].uv)
                if v not in verts:verts[v]=len(verts)
                indices[layerid].append(verts[v])

def pack(ppm):
    # Best short-side fit with physical padding for bilinear interpolation.
    rects=[(*c.size(ppm),i,c) for i,c in enumerate(charts.values())]
    if sum(w*h for w,h,i,c in rects)>sz*sz:return False
    rects.sort(key=lambda x:(-max(x[:2]),-min(x[:2]),x[2]))
    empty=[(0,0,sz,sz)]
    for w,h,idx,c in rects:
        best=None
        for i,(x,y,W,H) in enumerate(empty):
            if (w<=W and h<=H) or (h<=W and w<=H):
                rot=(w>W or h>H) or (h<=W and w<=H and (min(W-h,H-w),max(W-h,H-w))<(min(W-w,H-h),max(W-w,H-h)))
                a,b=(h,w) if rot else (w,h)
                score=(min(W-a,H-b),max(W-a,H-b),i,rot)
                if best is None or score<best:best=score
        if best is None:return False
        _,_,i,c.rot=best
        x,y,W,H=empty.pop(i)
        c.left=x;c.bottom=y
        if c.rot:w,h=h,w
        if W-w>H-h:
            nexts=[(x+w,y,W-w,H),(x,y+h,w,H-h)]
        else:
            nexts=[(x+w,y,W-w,h),(x,y+h,W,H-h)]
        empty.extend([r for r in nexts if min(r[2:])>=4+2*pad])
    return True

objs=defaultdict(ObjectGroup)
prepared={}
ranges={}
verts={}; indices=defaultdict(list)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
orig=[]
for obj in list(sc.objects):
    if obj.type=='MESH' and not obj.hide_render and group(obj.name)==args.part:
        orig.append(obj)
        objs[batch(obj)].collect(obj.evaluated_get(dg))
for ob in orig:bpy.data.objects.remove(ob,do_unlink=True)
lo,hi=1,2400
while hi>lo+1:
    mid=(lo+hi)//2
    if pack(mid):lo=mid
    else:hi=mid
assert pack(lo)
print('Atlas',args.part,'size',sz,'targets',len(orig),len(charts),'charts, ppm',lo,'fill',sum(c.w*c.h for c in charts.values())/sz**2,flush=True)
img=bpy.data.images.new('target',width=sz,height=sz,alpha=False,float_buffer=True)
img.generated_color=(0.,0.,0.,1.)
for k,b in objs.items():b.build(k,img)
bpy.context.view_layer.update()
print('Geometry',len(verts),'vertices,',sum(map(len,indices.values()))//3,'triangles',flush=True)
with (out/(args.part+'.bin')).open('wb') as f:
    f.write(struct.pack('<8I',len(verts),*[len(indices[k]) for k in range(7)]))
    f.write(np.asarray(list(verts),'<f4').tobytes())
    for k in range(7):f.write(np.asarray(indices[k],'<u4').tobytes())
# Keep the object-to-triangle table local. It verifies that the browser
# gets the same seats, joinery, casing and openings as the Cycles scene.
parts={name:dict(layer=layer_id,start=start,count=count)
       for (name,layer_id),(start,count) in ranges.items()}
assert len(parts)==len(orig) and set(parts)=={key[0] for key in ranges}
(out/(args.part+'-parts.json')).write_text(json.dumps(parts,indent=1,sort_keys=True)+'\n')
(out/(args.part+'-charts.json')).write_text(json.dumps({str(key):[c.left+pad,c.bottom+pad,c.h if c.rot else c.w,c.w if c.rot else c.h] for key,c in charts.items()}))
if not args.skip:
    sc.render.bake.use_clear=False
    sc.render.bake.margin_type='EXTEND'
    sc.render.bake.margin=pad
    sc.render.bake.target='IMAGE_TEXTURES'
    sc.cycles.bake_type="COMBINED"
    if args.passes=='diffuse':
        sc.render.bake.use_pass_glossy=False
    # Preserve the special visibility flags on the pendant and emissive fixtures.
    for k,b in objs.items():
        bpy.ops.object.select_all(action='DESELECT')
        b.obj.select_set(True)
        bpy.context.view_layer.objects.active=b.obj
        print('Bake',k,'at',time.ctime(),flush=True)
        result=bpy.ops.object.bake(type='COMBINED',margin=pad,margin_type='EXTEND',use_clear=False)
        assert result=={'FINISHED'}
    path=out/(args.part+'-'+args.rug+'-'+args.light+'.png')
    img.save_render(filepath=str(path),scene=sc)
    print('Saved',path,flush=True)
    grade(path,path.with_name(path.stem+'-graded.png'))
    print('Finished',time.ctime(),flush=True)
