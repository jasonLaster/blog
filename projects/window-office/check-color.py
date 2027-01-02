"""Compare the same five object-space locations across two camera views in overcast daylight."""
import numpy as np, OpenImageIO as oiio, json,sys
from pathlib import Path
swatches=json.loads(Path("swatches.json").read_text())
def lab(rgb):
 v=rgb/255
 lin=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
 xyz=lin @ np.array([[.4124564,.3575761,.1804375],[.2126729,.7151522,.072175],[.0193339,.119192,.9503041]]).T
 xyz/=np.array([.95047,1,1.08883])
 f=np.where(xyz>(6/29)**3,np.cbrt(xyz),xyz*841/108+4/29)
 return np.asarray([116*f[1]-16,500*(f[0]-f[1]),200*(f[1]-f[2])])
def hx(v):return '#%02x%02x%02x'%tuple(np.rint(v).astype(int))
for folder in sys.argv[sys.argv.index('--')+1:]:
 print(folder)
 for name,h in swatches.items():
  ref=np.array(list(bytes.fromhex(h)));values=[]
  for i,loc in enumerate([[(546,755),(627,772),(726,802),(811,815),(944,788),(1337,194),(1682,492),(1360,1252)],[(489,878),(635,881),(816,893),(931,889),(1008,836),(1111,191),(1436,479),(1422,1218)]]):
   f=Path(folder)/(('' if name=='Maple' else name.lower()+'-')+str(i)+'-overcast.jpg')
   if not f.exists():continue
   arr=oiio.ImageBuf(str(f)).get_pixels(oiio.FLOAT)[:,:,:3]*255
   scale=arr.shape[1]/1760
   spots=np.array([np.median(arr[int((y-10)*scale):int((y+10)*scale),int((x-10)*scale):int((x+10)*scale)],axis=(0,1)) for x,y in loc])
   values.extend(spots[:5])
   print(i,name,' '.join(map(hx,spots[:5])),'wall,wall,floor',' '.join(map(hx,spots[5:])))
  if len(values):
   print(name,h,'median',hx(np.median(values,axis=0)),'median dE76',round(float(np.median([np.linalg.norm(lab(v)-lab(ref)) for v in values])),1))
