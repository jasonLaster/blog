"""Build full-surface and weave maps for the new Blender materials.

The full photo determines color and the placement of the design. The detail
photo supplies the smaller structure. All averaging is in linear light.
"""
import sys,json,io,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageCms,ImageFilter,ImageOps
base=Path(__file__).resolve().parents[1]
tex=base/'engine/textures'
ref=base/'references/wayfair'
source=json.loads((ref/'sources.json').read_text())
rugs=json.loads((base/'engine/rugs.json').read_text())
dest=base/'rug-studio/dist'
def read(k,file):
    location=ref/file
    assert hashlib.sha256(location.read_bytes()).hexdigest()==source[k]['assets'][file]['sha256']
    raw=Image.open(location)
    icc=raw.info.get('icc_profile')
    if icc:
        raw=ImageCms.profileToProfile(raw,ImageCms.ImageCmsProfile(io.BytesIO(icc)),ImageCms.createProfile('sRGB'), outputMode='RGB')
    return ImageOps.exif_transpose(raw.convert('RGB'))
def lin(pix):
    a=np.asarray(pix,dtype=np.float32)/255
    return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def rgb(a):
    a=np.clip(a,0,1)
    return Image.fromarray(np.round(255*np.where(a<=.0031308,12.92*a,1.055*np.power(a,1/2.4)-.055)).astype(np.uint8))
def seamless(a):
    h,w=a.shape[:2]
    # Offset just the boundaries of each axis, preserving the center of the detail.
    for axis,n in [(0,h),(1,w)]:
        t=np.clip((1-np.abs(np.linspace(-1,1,n,dtype=np.float32)))*4,0,1)
        t=t*t*(3-2*t)
        t=t[:,None,None] if axis==0 else t[None,:,None]
        a=a*t+np.roll(a,n//2,axis)*(1-t)
    return a
def weave(k):
    rug=rugs[k];src=rug['source'];w,l=[x*.3048 for x in rug['size_ft']]
    l-=2*rug.get('fringe_m',0)
    full=read(k,src['full_rug_photo']).crop(src['full_crop'])
    patch=read(k,src['closeup']).crop(src['crop'])
    # Preserve the whole woven design on the Molly. For the plain weaves,
    # continue the original rows at their native relative spacing.
    a=lin(full)
    target=a.mean((0,1),dtype=np.float64)
    if k!='molly':
        h0,w0=a.shape[:2]
        h=int(round(h0*9.5/9)); desired=round(h*w/l)
        extra=desired-w0
        assert 0<extra<w0*.4
        a=np.pad(a,((max(0,(h-h0)//2),max(0,h-h0-(h-h0)//2)),(extra//2,extra-extra//2),(0,0)),mode='reflect')
        a*=target/a.mean((0,1),dtype=np.float64)
    # Use all of the representative close-up for the height map and swatch.
    # Remove broad studio lighting gradients from the relief and tint only.
    patch=patch.resize((768,768),Image.Resampling.LANCZOS)
    v=lin(patch)
    low=np.asarray(patch.filter(ImageFilter.GaussianBlur(74)),dtype=np.float32)
    p=lin(low);mean=p.mean((0,1),dtype=np.float64)
    v=v*(mean/np.maximum(p,mean*.40))
    detail=seamless(v)
    height=detail@np.array([.2126,.7152,.0722],np.float32)
    lo,hi=np.percentile(height,[1.5,98.5])
    hmap=np.clip((height-lo)/(hi-lo),0,1)
    Image.fromarray(np.rint(255*hmap).astype('uint8')).save(tex/f'{k}_height.png')
    detail=detail*(target/np.maximum(detail.mean((0,1),dtype=np.float64),1e-6))
    for step in range(4):
        detail*=target/np.maximum(detail.clip(0,1).mean((0,1),dtype=np.float64),1e-6)
    rgb(detail).save(tex/f'{k}_color.png')
    # Physically aligned object-space UVs, the same pixels per meter as
    # the 256 px/ft baked map used by the browser. Avoid introducing a tile
    # into the field color, especially on the distressed borders.
    h=round(l/.3048*256); width=round(w/.3048*256)
    surface=rgb(a).resize((width,h),Image.Resampling.BICUBIC)
    surface.save(tex/f'{k}_full.png')
    for idx,num in zip([0,1,5],src['gallery']):
        photo=read(k,f'{k}_{num}.jpg')
        photo.thumbnail((1180,1180),Image.Resampling.LANCZOS)
        photo.save(dest/f'products/{k}-{idx}.webp',quality=90,method=5)
    # Whole field color, close-up yarn contrast. The Molly swatch includes
    # part of the original motif so the pattern is visible at a glance.
    if k=='molly':
        face=full.crop((16,96,456,536))
    else:
        face=rgb(detail).crop((120,120,648,648))
    face.resize((384,384),Image.Resampling.LANCZOS).save(dest/f'swatches/{k}.jpg',quality=94,subsampling=0)
    got=lin(surface).mean((0,1),dtype=np.float64)
    print(k, 'field linear RGB',target.round(4),'UV',surface.size,'max channel error',round(float(abs(got-target).max()),5),flush=True)
    assert abs(got-target).max()<.009
if __name__=='__main__':
    for key in sys.argv[1:] or list(source):weave(key)
