# Convert the Blender 16-bit output using a shared, hue-preserving shoulder and shadow curve.
import sys,os,glob,numpy as np, OpenImageIO as oiio
from pathlib import Path
raw,out=sys.argv[sys.argv.index('--')+1:][:2]
Path(out).mkdir(exist_ok=True)
icc=Path('/System/Library/ColorSync/Profiles/sRGB Profile.icc').read_bytes()
for file in sorted(Path(raw).glob("*.png")):
 v=oiio.ImageBuf(str(file)).get_pixels(oiio.FLOAT)[...,:3]
 l=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)*8
 m = l.max(-1, keepdims=True); start=.61
 l*=np.where(m>start,(start+(1-start)*(1-np.exp(-(m-start)/(1-start))))/np.maximum(m,1e-9),1)
 v=np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,1e-9)**(1/2.4)-.055)
 v=np.where(v<.5,v+.38*v*(1-v)*(2*v-1),v)
 p=(v.clip(0,1)*255+.5).astype(np.uint8); h,w=p.shape[:2]
 spec=oiio.ImageSpec(w,h,3,oiio.UINT8);spec['Compression']='jpeg:95';spec['jpeg:subsampling']='4:4:4'
 spec.attribute('ICCProfile',oiio.TypeDesc(f'uint8[{len(icc)}]'),tuple(icc))
 o=oiio.ImageOutput.create('x.jpg');o.open(str(Path(out)/(file.stem+'.jpg')),spec);o.write_image(p);o.close()
