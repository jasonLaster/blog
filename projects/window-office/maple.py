# Run with Blender 5.3: blender -b -t 12 -P maple.py -- final
# Photo-estimated, metre units. The left glazing is x=0, gallery wall at y=0.
import bpy as b, math, os, sys, random
from math import sin,cos,pi,radians
from pathlib import Path
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon
D=Path(__file__).resolve().parent
random.seed(26); R=random.uniform; pick=random.choice
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_depth='8'
s.cycles.max_bounces=9;s.cycles.diffuse_bounces=5;s.cycles.glossy_bounces=4
s.cycles.use_denoising=True;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
s.cycles.sample_clamp_indirect=5;s.cycles.use_adaptive_sampling=True
s.view_settings.view_transform='Standard';s.view_settings.look='None'
try:
 prefs=b.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='METAL';prefs.get_devices()
 for dev in prefs.devices:dev.use=dev.type=='METAL'
 if any(dev.use for dev in prefs.devices):s.cycles.device='GPU'
except Exception as e:print(e)
s.world=b.data.worlds.new('Outdoor ambient');s.world.use_nodes=True
sky=s.world.node_tree.nodes.get('Background');sky.inputs[0].default_value=(.79,.88,1,1)
def group(n):
 global g
 g=b.data.collections.new(n);s.collection.children.link(g)
def obj(n,data):
 o=b.data.objects.new(n,data);g.objects.link(o);return o
def color(h):return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def mat(n,h,rough=.5,metal=0):
 m=b.data.materials.new(n);m.diffuse_color=color(h);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 for k,x in [('Base Color',color(h)),('Roughness',rough),('Metallic',metal)]:p.inputs[k].default_value=x
 return m
def grain(n,h,k,scale=(3,60,70),rough=.46):
 m=mat(n,h,rough);t=m.node_tree;N=t.nodes.new;L=t.links.new
 tex=N('ShaderNodeTexCoord');mul=N('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=scale;L(tex.outputs['Object'],mul.inputs[0])
 noise=N('ShaderNodeTexNoise');L(mul.outputs[0],noise.inputs[0]);noise.inputs['Scale'].default_value=2;noise.inputs['Detail'].default_value=4
 ramp=N('ShaderNodeValToRGB');L(noise.outputs[0],ramp.inputs[0])
 for e,v,p in zip(ramp.color_ramp.elements,[h,k],[.22,.78]):e.color=color(v);e.position=p
 bs=t.nodes.get('Principled BSDF');L(ramp.outputs[0],bs.inputs[0])
 bump=N('ShaderNodeBump');bump.inputs['Strength'].default_value=.17;bump.inputs['Distance'].default_value=.0004
 L(noise.outputs[0],bump.inputs['Height']);L(bump.outputs[0],bs.inputs['Normal']);return m
def mesh(n,v,f,m=None,bev=0,smooth=False):
 d=b.data.meshes.new(n);d.from_pydata(v,[],f);d.update()
 o=obj(n,d)
 if m:d.materials.append(m)
 if smooth:
  for p in d.polygons:p.use_smooth=True
 if bev:
  a=o.modifiers.new('Soft arris','BEVEL');a.width=bev;a.segments=3;a.harden_normals=True
  o.modifiers.new('Smooth faces','WEIGHTED_NORMAL')
 return o
def box(n,l,size,m,bev=.001,rot=0):
 x,y,z=[i/2 for i in size]
 v=[(a*x,c*y,d*z) for d in (-1,1) for c in (-1,1) for a in (-1,1)]
 o=mesh(n,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m,bev)
 o.location=l;o.rotation_euler.z=rot;return o
def rod(n,a,c,r,m,r2=None,k=24):
 vec=V(c)-V(a);v=[(rad*cos(i*2*pi/k),rad*sin(i*2*pi/k),z) for z,rad in [(0,r),(vec.length,r if r2 is None else r2)] for i in range(k)]
 faces=[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]+[tuple(reversed(range(k))),tuple(range(k,2*k))]
 o=mesh(n,v,faces,m)
 for p in o.data.polygons[:-2]:p.use_smooth=True
 o.location=a;o.rotation_euler=vec.to_track_quat('Z','Y').to_euler();return o
def line(n,vs,r,m,closed=False):
 cu=b.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;cu.use_fill_caps=True
 sp=cu.splines.new('POLY');sp.points.add(len(vs)-1)
 for p,v in zip(sp.points,vs):p.co=(*v,1)
 sp.use_cyclic_u=closed;cu.materials.append(m);return obj(n,cu)
def ball(n,l,sc,m):
 b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=l)
 o=b.context.object;o.scale=sc;o.name=n;o.data.materials.append(m)
 for c in list(o.users_collection):c.objects.unlink(o)
 g.objects.link(o)
 for f in o.data.polygons:f.use_smooth=True
 return o
def photo(n,verts,src,uv,sky=False):
 m=mat(n,'ffffff',.8);t=m.node_tree;p=t.nodes.get('Principled BSDF')
 im=t.nodes.new('ShaderNodeTexImage');im.image=b.data.images.load(str(D/'refs'/src),check_existing=True)
 if sky:
  t.links.new(im.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=1;p.inputs[0].default_value=(0,0,0,1);exteriors.append(p)
 else:t.links.new(im.outputs[0],p.inputs[0])
 o=mesh(n,verts,[(0,1,2,3)],m);layer=o.data.uv_layers.new();w,h=im.image.size
 for a,(u,v) in zip(layer.data,uv):a.uv=(u/w,1-v/h)
 if sky:o.visible_shadow=False;o.visible_diffuse=False
 return o
def rect(u,v,x,y):return [(u,y),(x,y),(x,v),(u,v)]
def pic(n,x,y,z,w,h,uv):return photo(n,[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],'office.jpg',uv)
paint=mat('Warm plaster','edeae2',.86);trim=mat('Satin trim','faf9f3',.41)
black=mat('Graphite coating','222326',.47,.24);rubber=mat('Black elastomer','18191b',.6)
steel=mat('Metal','9b9b99',.24,.74);white=mat('Ivory lacquer','f7f6f0',.37)
ply=grain('Birch face','d7a169','ffdfa5');core=grain('Birch crossband','895633','c58e61')
maple=grain('MAPLE • autumn laminate','953c2b','a54330',(440,440,220),.51)
maple.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.16
walnut=grain('Walnut','412820','81452a');honey=grain('Beech','ac6f3d','d4a162',(55,50,4))
group('01 • Room / dark plank flooring')
floors=[grain('Fir plank',h,k,(65,1.8,14),.38) for h,k in [('472c22','94654c'),('42271f','80533f'),('55342a','9c664c'),('493028','754b3f')]]
for j in range(32):
 y=-4.5-R(0,1.85)
 while y<0:
  length=R(1.2,2.5)
  box('Floorboard',(.055+j*.11,y+length/2,-.011),(.10965,length-.0005,.022),pick(floors),.0006);y+=length
box('Back wall',(1.7,.05,1.35),(3.5,.1,2.7),paint)
box('Side wall',(3.45,-2,1.35),(.1,4.1,2.7),paint)
box('Ceiling',(1.7,-2,2.74),(3.6,4.2,.08),paint)
box('Wall behind camera',(1.7,-4.06,1.35),(3.6,.12,2.7),paint)
for y1,y2,z1,z2 in [(-4,0,0,.58),(-4,0,2.21,2.7),(-.32,0,.58,2.21),(-4,-3.23,.58,2.21)]:
 box('Window surround',(-.065,(y1+y2)/2,(z1+z2)/2),(.13,y2-y1,z2-z1),paint)
for z,h,d in [(.09,.18,.024),(.182,.013,.028),(2.32,.12,.018),(2.38,.024,.032),(2.395,.012,.04),(2.68,.037,.04)]:
 box('Picture rail / skirting',(1.70,-d/2,z),(3.4,d,h),trim,.003);box('Picture rail / skirting',(d/2,-2,z),(d,4,h),trim,.003)
box('Window apron',(.018,-1.775,.545),(.036,3.08,.105),trim)
box('Sill',(.005,-1.775,.60),(.20,3.13,.043),trim,.004)
box('Lintel',(.006,-1.775,2.23),(.05,3.06,.076),trim)
exteriors=[]
for i in range(5):
 y=-.32-i*.7275
 box('Window stile',(-.017,y,1.41),(.104,.060 if i in [1,2,3] else .104,1.611),trim,.003)
 box('Glazing bead',(-.013,y,1.41),(.055,.079,1.6),trim,.004)
 if i<4:
  for z in [.639,2.18]:box('Sash rail',(-.025,y-.364,z),(.085,.73,.055),trim)
  box('Latch',(.026,y-.34,.666),(.022,.07,.016),trim,.005)
  src,uv=[('tree.jpg',[(1235,742),(1480,670),(1483,124),(1220,202)]),('garden.jpg',[(324,488),(573,381),(576,15),(235,15)]),('tree.jpg',[(87,507),(414,526),(412,224),(24,185)]),('tree.jpg',[(1202,615),(1490,580),(1490,100),(1215,160)])][i]
  photo('Garden view '+str(i),[(-.072,y-.76,.58),(-.072,y+.03,.58),(-.072,y+.03,2.23),(-.072,y-.76,2.23)],src,uv,True)
box('Return vent',(2.15,-.51,.003),(.35,.128,.007),mat('Brass grille','94775d',.37,.48))
for i in range(27):box('Vent slots',(1.994+i*.012,-.51,.007),(.007,.092,.003),rubber)
box('Outlet',(2.54,-.028,.108),(.07,.016,.113),white)
for z in [.085,.131]:
 for x in [2.534,2.546]:box('Receptacle',(x,-.037,z),(.002,.003,.008),black)
group('02 • Standing desk / 152 × 76 cm')
X=.994;Y=-1.68;Z=.784
for i in range(15):
 box('Birch veneer %02d'%i,(X,Y,Z-.034+.0022*(i+.5)),(1.524,.762,.0022),ply if i%2==0 else core,.00018)
box('Maple • top surface only',(X,Y,Z-.0005),(1.524,.762,.001),maple,.00042)
for x in [X-.625,X+.625]:
 box('T foot',(x,Y,.033),(.085,.695,.041),black,.012)
 for y in [Y-.29,Y+.29]:rod('Foot pad',(x,y,.001),(x,y,.013),.034,rubber)
 for z,r,h in [(.24,.082,.4),(.541,.074,.21),(.699,.066,.114)]:
  box('Lift column',(x,Y,z),(r,r,h),black,.004)
 box('Cantilever',(x,Y,Z-.05),(.094,.56,.032),black,.006)
box('Cable tray',(X,Y,.712),(1.24,.135,.073),black,.008)
box('Height control',(X+.48,Y+.364,.738),(.145,.043,.025),black,.005)
silver=mat('Aluminium','c3c1c3',.31,.56)
for z,h,m in [(.008,.014,silver),(.0157,.0016,rubber),(.019,.005,silver)]:
 box('Closed laptop',(X+.19,Y+.133,Z+z),(.326,.222,h),m,.004,.013)
group('03 • Radiator')
for i in range(10):
 y=-2.03+i*.049
 box('Radiator fin',(.119,y,.343),(.146,.026,.55),black,.012)
box('Heater end',(.119,-2.09,.333),(.153,.089,.565),black,.028)
for z in [.129,.566]:rod('Pipe',(.12,-2.065,z),(.12,-1.58,z),.031,black)
for y in [-2.033,-1.603]:
 box('Stand',(.12,y,.054),(.202,.041,.025),black)
 for x in [.05,.188]:rod('Wheel',(x,y-.01,.026),(x,y+.01,.026),.026,rubber)
group('04 • Gallery and old office bookcase')
SX=1.66;W=1.49;L=SX-W/2;H=.152;DH=.315;T=.021
for x in [L+.085,L+W-.085]:
 for y in [-.097,-.344]:
  rod('Splayed oak foot',(x+(.03 if x>SX else -.03),y,.001),(x,y,H),.016,honey,.026)
for i in range(4):box('Shelf',(SX,-.213,H+DH*i),(W,.35,T),white,.002)
for x in [L+.01,L+W-.01]:box('Gable',(x,-.213,H+DH*1.5),(T,.35,DH*3-T),white)
box('Cabinet back',(SX,-.045,H+DH*1.5),(W-T,.012,DH*3),white)
for i in range(3):
 for j in [[1.38,2],[1.52],[1,2]][i]:box('Partition',(L+j*W/3,-.19,H+DH*(i+.5)),(T,.27,DH-T),white)
reed=mat('Fluted glass','989d96',.27);reed2=mat('Reed','7d827b',.26)
for row,offset in enumerate([.33,.86,.52]):
 z=H+DH*(row+.5)
 for i in range(1):
  x=L+offset+.125
  box('Ribbed sliding panel',(x,-.35,z),(.455,.01,.23),reed)
  for j in range(70):rod('Vertical fluting',(x-.22+j*.0064,-.355,z-.115),(x-.22+j*.0064,-.355,z+.115),.0027,reed2,k=8)
  for side in [-1,1]:
   box('Sash stile',(x+side*.227,-.357,z),(.036,.025,.294),white,.0015)
   box('Sash rail',(x,-.357,z+side*.13),(.436,.025,.034),white,.0015)
bookm=[mat('Bookcloth',h) for h in 'b45138 263042 313d42 2e5853 e0b656 7b3432 eee6d2 eee6d2 eee6d2 8f9484 7898a9 3c352e'.split()]
paper=mat('Book leaves','eee3c8')
for row,off,num in [(0,.727,8),(0,1.17,8),(1,.032,26),(2,.027,5),(2,.968,5)]:
 x=L+off
 for i in range(num):
  m=pick(bookm);h=R(.166,.255);w=R(.016,.032);depth=h*.72;y=R(-.33,-.294);z=H+DH*row+T/2
  box('Book',(x+w/2,y+depth/2,z+h/2),(w,depth,h),m,.0018)
  box('Top edge',(x+w/2,y+depth/2,z+h),(w-.004,depth-.008,.001),paper)
  for a in [.16,.72,.76,.8][:pick([1,2,4])]:box('Spine',(x+w/2,y-.0002,z+h*a),(.68*w,.0007,R(.001,.004)),pick([paper,black]),0)
  x+=w+.0015
for i,(x,uv,n) in enumerate([(SX-.427,[(63,420),(179,416),(167,250),(49,248)],'Ceres'),(SX,[(230,417),(322,415),(312,264),(219,261)],'Kepler-186f'),(SX+.427,[(367,410),(437,407),(436,274),(358,270)],'Kepler-16b')]):
 box(n+' black frame',(x,-.021,1.553),(.353,.036,.514),black,.003)
 pic(n,x,-.0395,1.553,.333,.494,uv)
for x,z,uv in [(L+.32,H+2*DH+.107,[(59,652),(111,637),(91,583),(38,597)]),(L+1.308,H+2*DH+.107,[(354,503),(396,503),(386,427),(342,430)])]:
 box('Frame',(x,-.265,z),(.142,.03,.19),walnut)
 pic('Photograph',x,-.281,z,.129,.177,uv)
group('05 • Six-string on wall hanger')
gx=.59;gz=1.133
spruce=grain('Spruce','c18545','f1c88e',(82,58,2))
def guitarshape():
 # Rounded double bout, narrow waist and neck heel
 from mathutils.geometry import interpolate_bezier
 seg=[(0,0),(.081,-.002),(.154,.035),(.154,.113),(.154,.176),(.102,.195),(.102,.245),(.102,.283),(.125,.298),(.125,.341),(.125,.399),(.063,.431),(0,.431)]
 path=[]
 for i in range(0,len(seg)-1,3):path+=list(interpolate_bezier(*[V((x,z,0)) for x,z in seg[i:i+4]],12))[:-1]
 path+=[V((0,.431,0))]+[V((-p.x,p.y,0)) for p in path[1:][::-1]]
 k=len(path)
 for y,dep,m in [(-.052,.09,walnut),(-.142,.006,spruce)]:
  pts=[(gx+p.x,t,gz+p.y) for t in [y,y-dep] for p in path]
  mesh('Guitar body',pts,[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,.001)
 line('Binding',[(gx+p.x,-.148,gz+p.y) for p in path],.0025,walnut,True)
guitarshape()
for i,(r,m) in enumerate([(.059,walnut),(.056,ply),(.053,walnut),(.049,spruce),(.044,rubber)]):
 rod('Rosette',(gx,-.148,gz+.24),(gx,-.1484-i*.00023,gz+.24),r,m,k=64)
box('Neck',(gx,-.12,gz+.555),(.054,.043,.335),walnut,.009)
box('Fingerboard',(gx,-.145,gz+.515),(.052,.018,.423),walnut,.0025)
box('Headstock',(gx,-.117,gz+.784),(.075,.029,.132),walnut,.009)
box('Bridge',(gx,-.15,gz+.107),(.146,.015,.029),walnut,.004)
box('Saddle',(gx,-.159,gz+.111),(.068,.005,.005),ply)
for i in range(19):
 z=gz+.72-.61*(1-2**(-i/12))
 box('Fret',(gx,-.155,z),(.051,.0017,.0019),steel)
for i in range(6):
 x=gx+(i-2.5)*.008
 line('String',[(gx+(i-2.5)*.011,-.162,gz+.108),(x,-.157,gz+.72),(gx+(.026 if i>=3 else -.026),-.137,gz+.747+.034*min(i,5-i))],.00047,steel)
for a in [-1,1]:
 for i in range(3):
  z=gz+.747+i*.034
  rod('Tuning machine',(gx,-.119,z),(gx+a*.05,-.119,z),.004,steel)
  ball('Tuner',(gx+.05*a,-.119,z),(.009,.007,.012),rubber)
 rod('Hook',(gx+a*.033,-.02,gz+.714),(gx+a*.033,-.165,gz+.714),.009,black)
box('Wall hanger',(gx,-.027,gz+.715),(.113,.046,.119),walnut,.014)
group('06 • Graphite task chair')
cx=1.06;cy=-.992
for i in range(5):
 a=i*2*pi/5+.3;x=cx+.293*cos(a);y=cy+.293*sin(a)
 rod('Arm of base',(cx,cy,.121),(x,y,.078),.025,black,.016)
 rod('Fork',(x,y,.08),(x,y,.034),.012,steel)
 for off in [-.012,.012]:rod('Caster',(x+off-.009,y,.032),(x+off+.009,y,.032),.032,rubber)
rod('Lift',(cx,cy,.085),(cx,cy,.437),.043,black,.029)
box('Tilt mechanism',(cx,cy,.397),(.25,.25,.089),black,.036)
seat=mat('Graphite mesh','393b3f',.75)
box('Seat shell',(cx,cy,.458),(.497,.447,.055),rubber,.026)
box('Seat cushion',(cx,cy,.485),(.48,.44,.045),seat,.022)
for a in [-1,1]:
 line('Arm support',[(cx+a*.176,cy+.135,.438),(cx+a*.272,cy+.15,.494),(cx+a*.274,cy+.12,.651)],.022,black)
 box('Arm rest',(cx+a*.273,cy+.033,.658),(.084,.232,.045),rubber,.022)
def back(u,v):return (cx+u*(.22+.035*v),cy+.205+.105*v-.056*u*u-.044*sin(2*pi*v),.471+.56*v-.036*(u**6)*v+.029*(u**6)*(1-v))
for i in range(104):
 u=i/51.5-1;line('Vertical weave',[back(u,j/24) for j in range(25)],.00162,seat)
for i in range(64):line('Weft',[back(j/12-1,i/63) for j in range(25)],.00095,rubber)
line('Back perimeter',[back(-1+2*i/32,0) for i in range(32)]+[back(1,i/32) for i in range(32)]+[back(1-2*i/32,1) for i in range(32)]+[back(-1,1-i/32) for i in range(32)],.021,black,True)
for a in [-1,1]:line('Y support',[(cx,cy+.10,.414),(cx,cy+.31,.475),(cx,cy+.32,.703),(cx+a*.21,cy+.275,.818)],.022,rubber)
group('07 • Window pothos / hand painted ceramic')
px=.453;py=-1.822
cream=mat('Glazed cream','f6edcd',.23);yellow=mat('Ochre glaze','e4b027',.24);flower=mat('Blue cornflower','4061a2',.22)
def ring(n,h,r,th,m):
 line(n,[(px+r*cos(t*pi/36),py+r*sin(t*pi/36),Z+h) for t in range(72)],th,m,True)
rod('Saucer',(px,py,Z),(px,py,Z+.02),.084,cream,.096,64)
ring('Saucer band',.018,.095,.004,yellow)
rod('Planter',(px,py,Z+.019),(px,py,Z+.152),.068,cream,.099,64)
rod('Glazed rim',(px,py,Z+.146),(px,py,Z+.163),.105,yellow,.105,64)
ring('Rim',.144,.1,.0024,flower);ring('Rim',.164,.104,.003,cream)
rod('Soil',(px,py,Z+.162),(px,py,Z+.166),.092,walnut,k=64)
for angle in range(5):
 a=angle*2*pi/5;c=cos(a);d=sin(a)
 for j in range(5):
  t=2*pi*j/5;r=.084+.0025*sin(t)
  ball('Petal',(px+r*c-.01*cos(t)*d,py+r*d+.01*cos(t)*c,Z+.087+.01*sin(t)),(.006,.006,.007),flower)
 ball('Centre',(px+.084*c,py+.084*d,Z+.087),(.005,.005,.005),yellow)
greens=[grain('Leaf',a,c,(8,8,5),.36) for a,c in [('38551d','8aa72c'),('284815','5d812a'),('233d0d','729235'),('4b7417','b6c648')]]
for i in range(25):
 a=i*2.3999;dx=cos(a);dy=sin(a);rad=R(.054,.199);tip=R(.24,.337)+(.133-rad)*.81
 if i in [6,10,15]:rad=.232;tip=.14
 start=V((px,py,Z+.162));end=V((px+dx*rad,py+dy*rad,Z+tip))
 verts=[];faces=[];rib=[];length=R(.084,.143);width=R(.039,.058)
 matl=pick(greens);side=V((-dy,dx,R(-.38,.38)))
 line('Stem',[start+(end-start)*j/14+V((0,0,.038*sin(pi*j/14))) for j in range(15)],.0023,matl)
 for j in range(17):
  f=j/16;w=width*(sin(f*pi)**.64)*(1.27-.72*f)
  mid=end+V((dx*length*(.19*sin(pi*f)+.48*f),dy*length*(.19*sin(pi*f)+.48*f),-length*(f**1.38)+.008*sin(pi*f)))
  rib.append(mid)
  for k in range(7):
   u=k/3-1;verts.append(mid+u*w*side+V((dx,dy,.48))*(-abs(u)*w*.35+u*u*.015*sin(pi*f)))
   if k*j:
    p=j*7+k;faces.append((p-8,p-7,p,p-1))
 mesh('Heart leaf',verts,faces,matl,0,True);line('Midrib',rib,.00066,greens[0])
group('08 • Cameras / lighting')
def aim(o,pos,tgt):
 o.location=pos;o.rotation_euler=(V(tgt)-V(pos)).to_track_quat('-Z','Y').to_euler();return o
def camera(n,pos,tgt,lens):
 c=b.data.cameras.new(n);c.lens=lens;c.clip_start=.025
 return aim(obj(n,c),pos,tgt)
def light(n,pos,tgt,sz,col,kind='AREA'):
 d=b.data.lights.new(n,kind);d.color=col
 if kind=='AREA':d.shape='DISK';d.size=sz
 else:d.angle=.075
 return aim(obj(n,d),pos,tgt).data
cams=[camera('Window • perspective',(2.94,-3.39,1.524),(1.05,-1.15,.905),25.5),camera('Gallery • front',(1.77,-3.87,1.54),(1.156,-.66,.91),28.9)]
win=light('Window daylight',(-.19,-1.82,1.55),(1.6,-1.07,.83),2.35,(.9,.95,1))
win.shape='RECTANGLE';win.size_y=1.58
fill=light('Adjacent window',(1.28,-3.85,1.8),(.87,-.9,.88),1.87,(.95,.97,1))
bulb=light('Warm ceiling wash',(1.77,-1.82,2.58),(1.58,-1.35,0),1.2,(1,.754,.57))
sun=light('Autumn sun',(-2,-3.35,3.4),(.92,-1.7,.88),0,(1,.841,.65),'SUN')
def lighting(mode):
 a,v,w,f,h,d={'overcast':(.34,1.15,50,29,0,0),'sunny':(.32,1.85,34,19,0,3.37),'evening':(.025,.073,4,2.1,38,0)}[mode]
 sky.inputs['Strength'].default_value=a
 for p in exteriors:p.inputs['Emission Strength'].default_value=v
 win.energy=w;fill.energy=f;bulb.energy=h;sun.energy=d
 s.view_settings.exposure=-.35 if mode=='sunny' else 0
 s['Lighting']=mode
def render(cam,mode,scale,samples,name):
 lighting(mode);s.camera=cams[cam]
 s.cycles.samples=samples;s.cycles.adaptive_threshold=.018 if samples>32 else .08
 s.render.resolution_x=scale;s.render.resolution_y=int(scale*.75)
 if 'final' in sys.argv:
  s.frame_set(['overcast','sunny','evening'].index(mode)*2+1+cam)
  s.view_settings.exposure-=3
  s.render.image_settings.color_depth='16'
 s.render.filepath=str(D/('raw' if 'final' in sys.argv else 'renders')/(name+'.png'))
 b.ops.render.render(write_still=True)
if 'final' in sys.argv:
 lighting('overcast');s.camera=cams[0];s.cycles.samples=96
 s.render.resolution_x=1920;s.render.resolution_y=1440
 s.render.filepath='//renders/Maple.png'
 s['Source']='Visual study based on IMG_4323 and IMG_4320, gallery based on Oak and Olive P03. Dimensions approximate.'
 for ar in b.context.screen.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.region_3d.view_perspective='CAMERA'
 s.frame_start=1;s.frame_end=6
 for idx,mode in enumerate(['overcast','sunny','evening']):
  for j,cam in enumerate(cams):
   frame=2*idx+j+1
   s.timeline_markers.new(mode.title()+' / '+cam.name,frame=frame).camera=cam
   lighting(mode)
   for node in [sky.inputs['Strength']]+[p.inputs['Emission Strength'] for p in exteriors]:node.keyframe_insert('default_value',frame=frame)
   for lightdata in (win,fill,bulb,sun):lightdata.keyframe_insert('energy',frame=frame)
   s.view_settings.keyframe_insert('exposure',frame=frame)
 s.frame_set(1);s.camera=cams[0]
 b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(D/'Maple.blend'))
 for mood in ['overcast','sunny','evening']:
  for i in [0,1]:render(i,mood,1760,78,str(i)+'-'+mood)
else:
 for i,mode in enumerate(['overcast','overcast','sunny','evening']):render(i%2,mode,800,10,'test'+str(i))
