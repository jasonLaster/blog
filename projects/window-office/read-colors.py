import numpy as np, OpenImageIO as oiio, bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
def read(name):
 return oiio.ImageBuf(name).get_pixels(oiio.FLOAT)[:,:,:3]*255
def rgb(data):
 return ''.join('%02x'%x for x in np.rint(np.median(data.reshape(-1,3),axis=0)).astype(int))
def pix(a,x,y,r): return rgb(a[y-r:y+r,x-r:x+r])
for f,x,y in [('desk-autumn',768,170),('desk-autumn',246,690),('desk-blues',246,170),('desk-blues',768,170)]:
 a=read(f+'.png')
 print(f,pix(a,x,y,80))
a=read('refs/garden.jpg')
for x,y in [(1550,500),(1730,650),(1590,185),(1309,313),(946,195),(1600,1230),(1820,1210),(1090,1340)]:print(x,y,pix(a,x,y,23))
s=bpy.context.scene
for i in [0,1]:
 s.frame_set(i+1)
 def project(x,y,z=.785):
  u,v,d=world_to_camera_view(s,s.camera,Vector((x,y,z)))
  return round(u*1760),round((1-v)*1320)
 pts=[project(x,y) for x,y in [(.77,-1.91),(1.0,-1.88),(1.29,-1.88),(1.46,-1.83),(1.55,-1.55)]]+[project(1.64,-.002,2.04),project(2.49,-.002,1.31),project(2.32,-1.3,.001)]
 print(pts)
 for name in ['','olive-','midnight-','marine-']:
  a=read('renders/'+name+str(i)+'-overcast.jpg')
  print(name,[pix(a,x,y,10) for x,y in pts])
print([(i.name,i.colorspace_settings.name) for i in bpy.data.images])
print([k for k in bpy.types.ColorManagedInputColorspaceSettings.bl_rna.properties['name'].enum_items.keys() if 'P3' in k])
