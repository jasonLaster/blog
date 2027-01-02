"""Encode only the render products needed by the client. No reference room photos."""
import gzip, os, json, shutil, sys, subprocess
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]
site=Path(os.environ.get('STUDIO_PACK_DIR',root/'rug-studio'/'dist'))
catalog=json.loads((root/'engine/rugs.json').read_text())
def pack(src,dest,q=91,method=5,resize=None):
    if dest.exists() and dest.stat().st_mtime>src.stat().st_mtime:return
    dest.parent.mkdir(parents=True,exist_ok=True)
    scale=['-resize','0',str(resize)] if resize else []
    tmp=dest.with_suffix('.writing')
    subprocess.run(['cwebp','-quiet','-sharp_yuv','-m',str(method),'-q',str(q),*scale,str(src),'-o',str(tmp)],check=True)
    tmp.replace(dest)
    print(dest.name,round(dest.stat().st_size/1024),'KB')
def swatches():
    for key,record in catalog.items():
        if 'pile_in' in record: # Materials builds the newer pattern-aware swatches.
            assert (site/'swatches'/f'{key}.jpg').is_file()
            continue
        path=root/'engine/textures'/(key+'_color.png')
        im=Image.open(path)
        # Sample a rectangle of weave. These swatches use the corrected
        # color profiles and the close-up textures from the v5 engine.
        s=480
        x=(im.width-s)//2
        cut=im.crop((x,x,x+s,x+s))
        cut.resize((384,384),Image.Resampling.LANCZOS).save(site/'swatches'/f'{key}.jpg',quality=95,subsampling=0)
    fields=('name','color','size_ft','brand','url','price','pile_in','fringe_m')
    (site/'catalog.json').write_text(json.dumps({key:{k:v for k,v in r.items() if k in fields} for key,r in catalog.items()},indent=2)+'\n')
def rugs():
    for path in sorted((root/'cache/rugs').glob('*-graded.png')):
        dest=path.stem.replace('-graded','')+'.webp'
        pack(path,site/'model'/dest,92)
        pack(path,site/'model'/'compact'/dest,92,resize=1632 if dest.startswith('current') else 1710)
def maps(sub):
    src=root/'cache'/sub
    (site/'model').mkdir(parents=True,exist_ok=True)
    for path in sorted(src.glob('*.bin')):
        if sub=='atlas':
            assert path.read_bytes()==path.with_suffix('.original').read_bytes(), 'Geometry drift'
        shutil.copyfile(path,site/'model'/path.name)
        compressed=site/'model/compressed'/path.name
        compressed.parent.mkdir(exist_ok=True)
        compressed.write_bytes(gzip.compress(path.read_bytes(),compresslevel=7,mtime=0))
    for path in sorted(src.glob('*-graded.png')):
        k,r,l,_=path.stem.split('-')
        dest=f'{k}-{r}-{l}.webp' if k=='dining' else f'{k}-{l}.webp'
        pack(path,site/'model'/dest,93)
        pack(path,site/'model'/'compact'/dest,93,resize=2048 if k=='room' else 1792)
def cover():
    path=root/'cache/frames/cover.png'
    with Image.open(path) as im:
        assert im.size==(2320,1600)
    pack(path,site/'cover.webp',91)
def cameras():
    # Source of truth for both Cycles and the interactive camera equations.
    rig=(root/'tools/details.json').read_text().strip()
    (site/'details.js').write_text('// Generated from the Blender camera settings in tools/details.json.\nexport const details = '+rig+';\n')
def strips():
    subprocess.run(['node',str(root/'tools/menu-strips.cjs')],check=True,
                   env=dict(os.environ,STUDIO_TEST_DIST=str(site)))
def release():
    status={'live':[],'stills':[]}
    for light in ('overcast','sunny','evening'):
        for rug in catalog:
            key=rug+'-'+light
            for folder in ('model','model/compact'):
                for name in ('room-'+light,'dining-'+key,key):
                    assert (site/folder/(name+'.webp')).is_file()
            status['live'].append(key)
            for view in ('toward_kitchen','windows','across_room','toward_entry','plan'):
                frame='__'.join([rug,view,light])
                raw=root/'cache/furniture/renders'/(frame+'.jpg')
                assert raw.is_file()
                shutil.copy2(raw,site/'images'/raw.name)
                status['stills'].append(frame)
    assert len(status['live'])==33 and len(status['stills'])==165
    (site/'status.json').write_text(json.dumps(status,separators=(',',':')))
if __name__=='__main__':
    for item in sys.argv[1:]:
        if item=='swatches':swatches()
        elif item=='rugs':rugs()
        elif item=='cover':cover()
        elif item=='cameras':cameras()
        elif item=='strips':strips()
        elif item=='release':release()
        else:maps(item)
