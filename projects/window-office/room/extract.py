"""Compact the Blender geometry for an orthographic, software-rendered cutaway."""
from pathlib import Path
import bpy as b, numpy as np, math, gzip, json,struct,random
from mathutils import Vector as V
D=Path(__file__).resolve().parent
s=b.context.scene
chunks=[];cache={};sizes={};random.seed(11)
def material(m):
 if m.name in cache:return cache[m.name]
 c=np.array(m.diffuse_color[:3])
 ramp=next((n for n in m.node_tree.nodes if n.type=='VALTORGB'),None)
 if ramp:c=np.mean([e.color[:3] for e in ramp.color_ramp.elements],axis=0)
 c=np.maximum(c,0)**(1/2.2)
 if m.name.startswith(('Garden view','Sash trees')):c=np.array([.57,.72,.75])
 cache[m.name]=c;return c
def push(v,f,c,side):
 v=np.array(v);f=np.array(f)
 if not len(f):return
 a=v[f];n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);n/=np.maximum(1e-10,np.linalg.norm(n,axis=1))[:,None]
 brightness=np.clip(.85+n@np.array([-.126,-.049,.157]),.63,1.07)
 center=a.mean(axis=1)
 brightness*=np.clip(.94+.054*center[:,2].mean(),.86,1.05)
 if side==0:brightness*=np.where((center[:,2]<.7)&(center[:,0]<1.77)&(center[:,1]>-2.08)&(center[:,1]<-1.23),.77,1)
 rgb=np.clip(255*np.array(c)*brightness[:,None],0,255).astype('u1')
 # 0.2 mm positions plus display RGB and geometry class
 out=np.empty((len(f),22),dtype='uint8')
 out[:,:18]=np.rint(a.reshape(-1,9)*5000).astype('<i2').view(np.uint8)
 out[:,18:21]=rgb;out[:,21]=side;chunks.append(out)
def quad(n,verts,col,side):push(verts,[(0,1,2),(0,2,3)],col,side)
images={}
for o in s.objects:
 if o.type not in ('MESH','CURVE'):continue
 name=o.name.split('.')[0];group=o.users_collection[0].name[:2]
 if name in ['Ceiling','Flush mount','Opal diffuser','Weft','Midrib','Tuning machine','Spine detail','Top edge','Fret','Petal','Centre','Rosette.001']:continue
 if name=='Vertical weave' and int(o.name.split('.')[-1] if '.' in o.name else '0')%4:continue
 if name=='Vertical fluting' and int(o.name.split('.')[-1] if '.' in o.name else '0')%3:continue
 if name=='Floorboard':
  # Use the actual clipped top face so the cutaway follows the return.
  pts=[o.matrix_world@v.co for v in o.data.vertices if (o.matrix_world@v.co).z>-.001]
  if len(pts)>=3:
   center=sum(pts,V())/len(pts)
   pts.sort(key=lambda v:math.atan2(v.y-center.y,v.x-center.x))
   push([tuple(v) for v in pts],[(0,i,i+1) for i in range(1,len(pts)-1)],material(o.active_material)*random.uniform(.85,1.03),0)
  continue
 side=0
 if group=='01':
  if name=='Back wall' or name=='Picture rail / skirting' and o.location.x>1:side=1
  elif not name.startswith(('Outlet','Receptacle','Return vent','Vent slots')):side=2
 if group in ('09','12'):side=3
 if group=='10':side=4
 if group=='14':side=7
 if group=='05':side=1
 if group=='04':side=6
 if name=='Subfloor':continue
 if name.startswith('Desktop •'):side=5
 if name=='Closed door':sizes.setdefault('doors',[]).append([*o.location,*o.dimensions])
 if name=='Corner stile':sizes.setdefault('stiles',[]).append([*o.location,*o.dimensions])
 if name=='Shelf':sizes['shelf']=[*o.location,*o.dimensions]
 if name.startswith('Whiteboard •'):sizes['board']=[*o.location,*o.dimensions]
 if o.type=='CURVE':
  if name in ['Stem','String','Vertical weave','Back perimeter','Binding','Arm support','Y support','Saucer band','Rim','Saucer','Stem']:
   sp=o.data.splines[0];pts=[o.matrix_world@V(p.co[:3]) for p in sp.points]
   st=4 if name in ['Vertical weave','Stem','Binding'] else 1
   pts=pts[::st]
   r=o.data.bevel_depth
   vv=[];ff=[]
   for j,p in enumerate(pts):
    t=(pts[min(len(pts)-1,j+1)]-pts[max(0,j-1)]).normalized()
    q=t.orthogonal().normalized();u=q.cross(t)
    for k in range(4):
     vv.append(p+r*(q*math.cos(k*math.pi/2)+u*math.sin(k*math.pi/2)))
     if j:
      l=j*4+k;h=j*4+(k+1)%4
      ff.extend([(l-4,l,h),(l-4,h,h-4)])
   push(vv,ff,material(o.active_material),side)
  continue
 if not o.active_material:continue
 m=o.active_material;data=o.data
 v=[tuple(o.matrix_world@vert.co) for vert in data.vertices]
 f=[tuple(tri.vertices) for tri in data.loop_triangles]
 if data.uv_layers.active and len(v)==4 and not m.name.startswith(('Garden view','Sash trees')):
  # Sample only the four-corner UV footprint of each print from the packed texture.
  tex=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE').image
  if tex.name not in images:
   pixels=np.empty(tex.size[1]*tex.size[0]*4,dtype=np.float32)
   tex.pixels.foreach_get(pixels)
   images[tex.name]=pixels.reshape(tex.size[1],tex.size[0],4)
  im=images[tex.name];uv=np.array([x.uv[:] for x in data.uv_layers.active.data])
  w,h=(75,45) if side==1 else (7,9)
  def interp(a,u,t):return (1-t)*((1-u)*a[0]+u*a[1])+t*((1-u)*a[3]+u*a[2])
  vv=[interp(np.array(v),i/w,j/h) for j in range(h+1) for i in range(w+1)]
  ff=[];cc=[]
  for j in range(h):
   for i in range(w):
    k=j*(w+1)+i;ff.extend([(k,k+1,k+w+2),(k,k+w+2,k+w+1)])
    a,c=interp(uv,(i+.5)/w,(j+.5)/h)
    rgb=im[int(c*im.shape[0]),int(a*im.shape[1]),:3];cc.extend([rgb,rgb])
  push(vv,ff,cc,side)
 else:push(v,f,material(m),side)
cut=s['Corner setback (m)']
push([(0,-4,-.002),(3.4,-4,-.002),(3.4,-cut,-.002),(3.4-cut,0,-.002),(0,0,-.002)],[(0,1,2),(0,2,3),(0,3,4)],[.26,.17,.135],0)
doors=sorted([o for o in s.objects if o.name.startswith('Closed door')],key=lambda o:o.location.y)
assert len(doors)==2
assert abs(doors[0].rotation_euler.z)<.001 and abs(doors[1].rotation_euler.z-math.pi/4)<.001
assert abs(sum(doors[1].location.xy)-(3.4-cut+.022*math.sqrt(2)))<.001
assert all(o.location.x+o.location.y<3.4-cut and o.location.x<3.4 and o.location.y>-4 for o in s.objects if o.type=='CAMERA')
print('Verified sash door at 0° and corner door at 45°, with cameras inside room.')
raw=np.concatenate(chunks)
(D/'geometry.gz').write_bytes(gzip.compress(raw.tobytes(),compresslevel=6))
print(len(raw),'triangles',sizes)
assert len(sizes['doors'])==2 and len(sizes['stiles'])==2
assert abs(sizes['shelf'][3]-.0254*55)<.001
assert not any(o.name.startswith(('Guitar','Kepler','Ceres','Library','Wall hanger','String','Spine detail')) for o in s.objects)
assert not b.data.images.get('office.jpg')
assert b.data.images['359417.jpg'].packed_file
print('Verified room, art, two doors and low cabinet.')
