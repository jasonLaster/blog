"""Measure agreement between the full Cycles gallery and the moving camera."""
from pathlib import Path
import json,math,sys,os
import numpy as np
from PIL import Image,ImageCms
import io
base=Path(__file__).resolve().parents[1]; source=Path.home()/'dining-rug-studio-v4'
dest=base/'checks'
rugs=list(json.loads((base/'engine/rugs.json').read_text()))
weather=['overcast','sunny','evening']
# Same area on the plane in the original entry camera. Avoid all legs, seat
# edges and highlights. The extra outer areas only belong to the larger rugs.
rugcoords={'main':(300,1250,420,1310),'left edge':(210,1270,390,1365),'right edge':(790,1270,990,1365)}
# Reuse the original user's photo and the original geometry calibration boxes.
reference={'floor':(600,1800,900,1950),'rug':(330,1560,520,1620),'wall':(1090,650,1200,850),'table':(560,1090,760,1140),
           'navy':(690,880,760,940),'ceiling':(600,350,900,420),'seat':(560,1330,680,1380)}
rendered={'floor':(450,1440,750,1580),'rug':rugcoords['main'],'wall':(920,560,990,780),'table':(470,830,640,880),
          'navy':(470,700,600,760),'ceiling':(450,130,750,250),'seat':(530,1050,640,1100)}
held={'floor_side':((250,1800,500,1950),(120,1440,360,1560)),'sideboard':((1345,1210,1405,1325),(1110,965,1152,1045)),'seat_side':((455,1220,535,1275),(350,985,415,1015))}
def lab(rgb):
    c=rgb/255
    c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    xyz=(np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]])@c)/np.array([.9505,1,1.089])
    x,y,z=np.where(xyz>.008856,np.cbrt(xyz),7.787*xyz+16/116)
    return np.array([116*y-16,500*(x-y),200*(y-z)])
def region(im,box,photo=False):
    if not photo:
        factor=im.width/1200
        box=tuple(round(factor*t) for t in box)
    return np.asarray(im.crop(box),dtype=np.float64).mean((0,1))
def difference(a,b):return round(float(np.linalg.norm(lab(a)-lab(b))),3)
def single(web,cycles,small):
    out={}
    for name,box in rugcoords.items():
        if small and name!='main':continue
        a,b=[region(im,box) for im in [web,cycles]]
        out[name]={'preview':a.round(2).tolist(),'cycles':b.round(2).tolist(),'deltaE76':difference(a,b)}
    return out
def real_photo(web,cycles):
    p=Image.open(source/'ref/room/photo_7.jpg')
    if p.info.get('icc_profile'):
        p=ImageCms.profileToProfile(p.convert('RGB'),ImageCms.ImageCmsProfile(io.BytesIO(p.info['icc_profile'])),ImageCms.createProfile('sRGB'),outputMode='RGB')
    p=p.convert('RGB')
    result={}
    for key,(rp,rr) in {**{k:(reference[k],rendered[k]) for k in reference},**held}.items():
        rc=region(cycles,rr);wc=region(web,rr);pc=region(p,rp,True)
        result[key]={'stage':'holdout' if key in held else 'fit','preview_photo':difference(wc,pc),'cycles_photo':difference(rc,pc),'preview_cycles':difference(wc,rc)}
    return result
if __name__=='__main__':
    prefix=sys.argv[1] if len(sys.argv)>1 else 'quality'
    results={};start=None
    for light in weather:
        for rug in rugs:
            path=dest/f'{prefix}-{rug}-{light}.png'
            if not path.exists():continue
            web=Image.open(path).convert('RGB')
            assert abs(web.width/web.height-.75)<.001
            orig=Image.open(base/f'rug-studio/dist/images/{rug}__toward_kitchen__{light}.jpg').convert('RGB')
            results[f'{rug}-{light}']=single(web,orig,rug=='current')
            if rug=='current' and light=='overcast':
                start=real_photo(web,orig)
    for name in ['main','left edge','right edge']:
        values=[(data[name]['deltaE76'],k) for k,data in results.items() if name in data]
        if values:print(name,len(values),'mean',round(sum(v for v,k in values)/len(values),2),'max',max(values))
    for key in ('fit','holdout'):
        if start:
            for metric in ('preview_photo','cycles_photo','preview_cycles'):
                print(key,metric,round(np.mean([r[metric] for r in start.values() if r['stage']==key]),2))
    if not os.environ.get('PARTIAL'):
        assert len(rugs)==11 and len(results)==33
        assert max(row['main']['deltaE76'] for row in results.values())<5
    (dest/f'{prefix}-color.json').write_text(json.dumps(dict(web_to_cycles=results,overcast_reference=start),indent=2)+'\n')
