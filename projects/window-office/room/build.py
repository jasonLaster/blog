import bpy as b, sys,math,random,json
from pathlib import Path
from mathutils import Vector as V, Matrix
import bmesh
from math import pi,cos,sin
D=Path(__file__).resolve().parent
s=b.context.scene
src=(D.parent/'maple.py').read_text()
exec(src[src.index('def group('):src.index('def photo(')])
exec(src[src.index('def aim('):src.index('def light(')])
random.seed(112)
R=random.uniform;pick=random.choice
I=.0254
M=b.data.materials
white=M['Ivory lacquer']; paint=M['Warm plaster'];trim=M['Satin trim'];black=M['Graphite coating'];rubber=M['Black elastomer'];silver=M['Aluminium'];walnut=M['Walnut'];paper=M['Book leaves']
oak=grain('Pale oak', 'bb8857','eac692',(55,3,80))
brass=mat('Aged brass','bd975b',.31,.6)
chalk=mat('Ceramic dry erase','f9fafb',.23)
shadow=mat('Shadow gap','736b61')
ceramic=mat('Thrown stoneware','cec6af')
ink=mat('Ink blue glaze','274456',.24)
sage=mat('Celadon','879784',.25)
terracotta=mat('Clay','af5738',.65)
b.context.preferences.filepaths.save_version=0
s.unit_settings.system='IMPERIAL';s.unit_settings.length_unit='INCHES'
s.frame_set(1)
W=3.4;L=4;H=2.7
def remove(name):b.data.objects.remove(b.data.objects[name],do_unlink=True)
remove('Wall behind camera');remove('Side wall')
# Keep the low fluted-glass case, remove the personal gallery wall and guitar.
guitar=next(c for c in b.data.collections if c.name.startswith('05 '))
for o in list(guitar.objects):remove(o.name)
b.data.collections.remove(guitar)
gallery=next(c for c in b.data.collections if c.name.startswith('04 '))
for o in list(gallery.objects):
 if o.name.startswith(('Kepler','Ceres','Photograph','Frame')):remove(o.name)
if b.data.images.get('office.jpg'):b.data.images.remove(b.data.images['office.jpg'],do_unlink=True)
# Center the landscape and the existing cabinet on the rear wall.
for o in gallery.objects:
 o.location.x=1.7+(o.location.x-1.66)*55*I/1.49
 o.scale.x*=55*I/1.49
group('05 • The Long Road / Arthur Wesley Dow')
def printwork(name,x,y,z,w,h,path,uv):
 m=mat(name+' • paper','ffffff',.94)
 tr=m.node_tree;im=tr.nodes.new('ShaderNodeTexImage')
 im.image=b.data.images.load(str(D/'art'/path),check_existing=True)
 im.image.pack()
 bs=tr.nodes.get('Principled BSDF');bs.inputs['Specular IOR Level'].default_value=.09
 tr.links.new(im.outputs['Color'],bs.inputs['Base Color'])
 o=mesh(name,[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],[(0,1,2,3)],m)
 u,v,r,t=uv
 for point,p in zip(o.data.uv_layers.new().data,[(u,v),(r,v),(r,t),(u,t)]):point.uv=p
 return o
fw=42*I;fh=27*I;fz=1.667;fx=1.7
matte=mat('Warm cotton mat','f8f4eb',.84)
box('Landscape • mat',(fx,-.019,fz),(fw-.016,.028,fh-.016),matte,.001)
for sign in [-1,1]:
 box('Landscape • oak stile',(fx+sign*(fw/2-.009),-.024,fz),(.018,.044,fh),oak,.001)
 box('Landscape • oak rail',(fx,-.024,fz+sign*(fh/2-.009)),(fw-.036,.044,.018),oak,.001)
printwork('The Long Road',fx,-.034,fz,35*I,21*I,'359417.jpg',(.136,.209,.863,.821))
group('04b • Shelf ceramics')
for x,h,material in [(1.29,.195,ceramic),(2.22,.157,sage)]:
 z=.152+.315*2+.021/2
 rod('Ceramic form',(x,-.23,z),(x,-.23,z+h*.56),.049,material,.065,36)
 rod('Ceramic shoulder',(x,-.23,z+h*.56),(x,-.23,z+h*.88),.065,material,.026,36)
 rod('Rim',(x,-.23,z+h*.88),(x,-.23,z+h),.026,material,k=36)
box('Subfloor',(W/2,-L/2,-.038),(W,L,.028),walnut)
group('09 • Single sash window')
left=.65;right=1.85;lo=.693;hi=2.16
def front(n,x,z,w,h,d,m,y=0,r=.001):return box(n,(x,-L+y,z),(w,d,h),m,r)
for x1,x2,z1,z2 in [(0,W,0,lo),(0,W,hi,H),(0,left,lo,hi),(right,W,lo,hi)]:
 front('Sash wall',(x1+x2)/2,(z1+z2)/2,x2-x1,z2-z1,.13,paint,-.065)
for x in [left-.044,right+.044]:
 front('Sash window casing',x,(lo+hi)/2,.094,hi-lo+.1,.032,trim,.016)
for z,w,h,d in [(hi+.052,1.38,.106,.04),(lo-.018,1.433,.044,.153),(lo-.092,1.36,.105,.044)]:
 front('Sash window surround',1.25,z,w,h,d,trim,d/2-.02)
for z0,z1,y in [(lo,1.444,.002),(1.432,hi,-.043)]:
 for x in [left+.027,right-.027]:
  front('Sash upright',x,(z0+z1)/2,.057,z1-z0,.041,trim,y)
 for z in [z0+.023,z1-.023]:
  front('Meeting rail',1.25,z,1.1,.047,.04,trim,y)
front('Sash lock',1.25,1.455,.079,.02,.062,silver,.02)
# Exterior uses only the upper half of the tree through the window in IMG_4320
m=M['Garden view 0'].copy();m.name='Sash trees'
meshwin=mesh('Sash outlook',[(right,-4.09,lo),(left,-4.09,lo),(left,-4.09,hi),(right,-4.09,hi)],[(0,1,2,3)],m)
layer=meshwin.data.uv_layers.new()
for pt,(x,y) in zip(layer.data,[(36,527),(396,527),(396,232),(35,193)]):pt.uv=(x/1500,1-y/2000)
meshwin.visible_shadow=False;meshwin.visible_diffuse=False
for z,h,d in [(.09,.18,.024),(.182,.013,.028),(2.32,.12,.018),(2.38,.024,.032),(2.395,.012,.04),(2.68,.037,.04)]:
 front('Skirting and picture rail',W/2,z,W,h,d,trim,d/2,.002)
# A single narrow full-height bookcase between the windows.
cw=.515;cx=.291
levels=[.103,.423,.743,1.063,1.383,1.703,2.023,2.343,2.685]
front('Corner back',cx,H/2,cw,H,.012,trim,.049)
front('Corner plinth',cx,.042,cw-.022,.084,.18,white,.145)
for x in [cx-cw/2+.01,cx+cw/2-.01]:
 front('Corner stile',x,H/2,.02,H,.227,white,.158)
for z in levels:
 front('Corner shelf',cx,z-.01,cw-.04,.02,.219,white,.162)
front('Top trim',cx,H-.013,cw,.026,.23,white,.16)
# The photographed right jamb sits close to the sash corner. At the other end,
# use a provisional diagonal return. Miter all profiles at the inside wall faces.
cut=.80
run=math.sqrt(2)*cut
miter=math.tan(pi/8)
s['Corner setback (m)']=cut
s['Downstairs']='Confirmed at the low bookcase end of the whiteboard. The 45 degree angle is estimated. IMG_4321/22 show the other door by the sash.'
b.context.view_layer.update()
for o in list(s.objects):
 name=o.name.split('.')[0]
 if name in ('Back wall','Picture rail / skirting') and o.location.x>1:
  for v in o.data.vertices:
   if v.co.x>0:v.co.x=W-cut+miter*(o.location.y+v.co.y)-o.location.x
 if name in ('Floorboard','Subfloor','Ceiling'):
  # Trim each board to the envelope with a small bearing under the plaster.
  bm=bmesh.new();bm.from_mesh(o.data)
  for pt,n in [((W+.04,.04,0),(1,0,0)),((W+.04,.04,0),(0,1,0)),((0,-L-.04,0),(0,-1,0)),((W-cut+.057,0,0),(1,1,0))]:
   if not bm.verts:break
   pt=V(pt)-o.location
   if all((v.co-pt).dot(V(n))<0 for v in bm.verts):continue
   bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=pt,plane_no=V(n).normalized(),clear_outer=True,dist=.000001)
   holes=[e for e in bm.edges if e.is_boundary]
   if holes:bmesh.ops.holes_fill(bm,edges=holes)
  if not bm.faces:remove(o.name)
  else:
   bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
   bm.to_mesh(o.data)
  bm.free()
def side(n,u,z,w,h,d,m,p=.0,r=.001):return box(n,(W-p,-u,z),(d,w,h),m,r)
def doorway(start,end,d1,d2,diagonal):
 dh=2.18
 def piece(name,a,c,z,h,d,m,p):
  ob=side(name,(a+c)/2,z,c-a,h,d,m,p)
  for v in ob.data.vertices:
   # u increases along local -Y, outward depth is local +X
   if a==start and v.co.y>0:v.co.y+=miter*(v.co.x-p)
   if diagonal and c==end and v.co.y<0:v.co.y-=miter*(v.co.x-p)
 for a,c in [(start,d1),(d2,end)]:piece('Door wall',a,c,H/2,H,.10,paint,-.05)
 for z,h,d in [(.09,.18,.024),(.182,.013,.028),(2.32,.12,.018),(2.38,.024,.032),(2.395,.012,.04),(2.68,.037,.04)]:
  for a,c in ([(start,d1-.068),(d2+.068,end)] if z<.2 else [(start,end)]):
   piece('Skirting and picture rail',a,c,z,h,d,trim,d/2)
 dc=(d1+d2)/2
 side('Door wall',dc,(dh+H)/2,d2-d1,H-dh,.10,paint,-.05)
 for u in (d1-.034,d2+.034):
  side('Door casing',u,dh/2,.069,dh,.036,trim,.018)
 side('Door header',dc,dh+.037,d2-d1+.136,.075,.036,trim,.018)
 side('Closed door',dc,1.094,d2-d1-.006,2.158,.026,trim,-.022)
 for u in (d1+.057,d2-.057):side('Door stile',u,1.094,.108,2.158,.024,white,.003)
 for i in range(6):
  z=.095+i*.404
  side('Door rail',dc,z,.595,.095 if i else .157,.024,white,.003)
 for i in range(5):
  z=.297+i*.404
  for sign in [-1,1]:
   side('Panel bead',dc,z+sign*.148,.596,.012,.016,trim,-.001)
   side('Panel bead',dc+sign*.292,z,.013,.294,.016,trim,-.001)
 hinge,knob=(d1,d2-.075) if diagonal else (d2,d1+.075)
 for z in [.24,1.09,1.94]:rod('Door hinge',(W-.016,-hinge,z-.051),(W-.016,-hinge,z+.051),.009,silver)
 for r,start,end in [(.04,.015,.023),(.016,.023,.056)]:rod('Door hardware',(W-start,-knob,1),(W-end,-knob,1),r,black)
 ball('Doorknob',(W-.07,-knob,1),(.034,.036,.036),rubber)
group('14 • Downstairs door / provisional 45° return')
doorway(0,run,(run-.812)/2,(run+.812)/2,True)
b.context.view_layer.update()
frame=Matrix.Translation((W-cut,0,0)) @ Matrix.Rotation(pi/4,4,'Z') @ Matrix.Translation((-W,0,0))
for ob in g.objects:ob.matrix_world=frame @ ob.matrix_world
group('10 • Sash-side door and whiteboard')
doorway(cut,L,3.098,3.91,False)
span=65*I
bw=48*I;bh=36*I;bc=span+bw/2;bz=1.391
side('Whiteboard • 48 × 36 in',bc,bz,bw,bh,.023,chalk,.026)
for sign in (-1,1):
 side('Whiteboard frame',bc+sign*(bw/2-.007),bz,.014,bh,.03,silver,.032)
 side('Whiteboard frame',bc,bz+sign*(bh/2-.007),bw,.014,.03,silver,.032)
side('Marker ledge',bc,bz-bh/2,.52,.009,.069,silver,.064)
for i,m in enumerate([ink,black,terracotta]):
 y=-bc+.21-i*.144
 rod('Whiteboard marker',(W-.071,y,.952),(W-.071,y-.116,.952),.0085,white)
 rod('Marker cap',(W-.071,y,.952),(W-.071,y-.028,.952),.009,m)
side('Felt eraser',bc+.18,.958,.095,.025,.045,rubber,.066)
side('Outlet',2.78,.272,.074,.116,.008,trim,.005)
for h in [.25,.292]:
 for u in (2.773,2.787):side('Receptacle',u,h,.003,.01,.004,black,.01)
group('12 • Corner books and ceiling')
bookm=[m for m in M if m.name.startswith('Bookcloth')]+[ink,walnut,sage,terracotta,paper]
for row,count in enumerate([11,8,0,10,6,0,9,5]):
 z=levels[row]
 for j in range(count):
  h=R(.174,.262);w=.027
  x=.084+j*.03+(.44-count*.03 if row%2 else 0)
  front('Corner books',x,z+h/2,w,h,.149,pick(bookm),.169)
  for stripe in [.14,.78,.82]:front('Book band',x,z+h*stripe,.018,.002,.001,paper,.244)
for row in (2,5,7):
 z=levels[row];x=.208 if row!=7 else .16
 for i in range(3):front('Art books',x,z+.014+i*.028,.211,.027,.147,pick(bookm),.161)
for row,x,material in [(1,.152,ink),(2,.421,sage),(4,.375,ceramic),(5,.409,terracotta),(6,.436,ceramic)]:
 z=levels[row]
 ball('Ceramic vessel',(x,-3.827,z+.077),(.064,.06,.078),material)
 rod('Ceramic rim',(x,-3.827,z+.13),(x,-3.827,z+.186),.025,material,k=32)
rod('Flush mount',(1.7,-2,2.666),(1.7,-2,2.698),.195,brass,k=64)
ball('Opal diffuser',(1.7,-2,2.66),(.185,.185,.068),white)
# Track light sources with their window apertures
b.data.objects['Adjacent window'].location=(1.26,-4.27,1.54)
b.data.lights['Adjacent window'].size=1.18
b.data.lights['Adjacent window'].shape='RECTANGLE';b.data.lights['Adjacent window'].size_y=1.47
s['Scope']='Photo-based room study. Two doors with the whiteboard between them, one low cabinet and a full-height case between the windows.'
s['Dimensions']='Estimated interior 3.4 × 4 × 2.7 m. Low cabinet about 55 inches. Corner case about 20 inches wide. Whiteboard and door sizes are estimates.'
s['Source']='IMG_4320 to IMG_4323, cabinet based on P03. Art is The Long Road by Arthur Wesley Dow, The Met, public domain.'
s['Art']='https://www.metmuseum.org/art/collection/search/359417'
s['Lighting']='1–2 overcast, 3–4 sun, 5–6 evening. 7–14 full-room overcast views.'
group('13 • Room cameras')
views=[('Doors and board',(.31,-2.19,1.39),(3.39,-1.97,1.33),22.8),('Desk and gallery',(2.95,-3.69,1.56),(1.42,-1.34,1.01),23),('From desk',(1.06,-.99,1.26),(1.58,-3.94,1.12),19),('Corner windows',(2.91,-.51,1.57),(.65,-2.5,1.14),21),('Gallery and door',(.48,-3.53,1.57),(2.06,-.46,1.15),21),('Entry',(.36,-.53,1.56),(2.67,-3.24,1.21),20)]
views.extend([('Downstairs • angled return',(.44,-2.52,1.51),(2.95,-.59,1.26),24),('Sash door • IMG_4322',(.80,-1.11,1.53),(3.40,-3.548,.966),19.3)])
s.frame_end=14
for i,(name,pos,tgt,lens) in enumerate(views,7):
 cam=camera(name,pos,tgt,lens)
 s.timeline_markers.new(name,frame=i).camera=cam
for data,prop in [(s.view_settings,'exposure')]+[(lamp,'energy') for lamp in b.data.lights]+[(s.world.node_tree.nodes['Background'].inputs['Strength'],'default_value')]+[(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value') for m in M if m.name.startswith(('Garden view','Sash trees'))]:
 val=getattr(data,prop)
 setattr(data,prop,val)
 data.keyframe_insert(prop,frame=7)
s.frame_set(13)
s.render.filepath='//office-views/'
s.render.resolution_x=1760;s.render.resolution_y=1320
s.render.image_settings.color_depth='8'
s.render.engine='CYCLES'
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.clip_start=.006;v.region_3d.view_perspective='CAMERA';v.region_3d.view_distance=5;v.region_3d.view_location=(1.7,-2,1.3)
s.render.use_persistent_data=True
b.data.orphans_purge(do_recursive=True)
b.ops.wm.save_as_mainfile(filepath=str(D.parent/'Window-Office.blend'))
print('room saved',len(s.objects))
