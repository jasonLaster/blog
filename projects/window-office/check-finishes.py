import OpenImageIO as oiio, numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
def pixels(file):
 v=oiio.ImageBuf(str(file)).get_pixels(oiio.FLOAT)[...,:3]
 assert v.shape==(1320,1760,3),file
 return v
for src in sorted((root/'raw').glob('*.png')):
 ref=pixels(src)
 print(src.stem,end=' ')
 for name in ('olive','midnight','marine'):
  f=root/'finish-raw'/(name+'-'+src.name)
  if not f.exists(): continue
  p=pixels(f)
  q=np.abs(p-ref).mean(axis=2)
  print(name, 'ambient %.3f'%float(p[:440].mean()/ref[:440].mean()),'delta %.3f'%np.quantile(q,.98),end='  ')
  assert .94<p[:440].mean()/ref[:440].mean()<1.06,f
  assert np.quantile(q,.98)>.015,f
 print()
