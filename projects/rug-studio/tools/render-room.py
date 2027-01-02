"""Regenerate one complete room, using the studio GPU queue and pausable batches.

Example: python tools/render-room.py gallery current --lights overcast
         python tools/render-room.py all
Run tools/check-geometry.sh after changing room geometry and before baking.
"""
from pathlib import Path
import argparse, hashlib, json, os, subprocess, sys, time
from PIL import Image

root=Path(__file__).resolve().parents[1]
os.chdir(root)
cache=root/'cache'
build=cache/'furniture'
frames=build/'renders'
log=build/'logs'
for d in (frames,log,cache/'atlas',cache/'rugs',cache/'frames'):
    d.mkdir(parents=True,exist_ok=True)
blender='/Applications/Blender.app/Contents/MacOS/Blender'
queue=Path.home()/'dining-rug-studio-shared/gpu.sh'
products=json.loads((root/'engine/rugs.json').read_text())
lighting=['overcast','sunny','evening']
details=json.loads((root/'tools/details.json').read_text())
assert list(details)==['table','piano','credenza','lounge','sidehall']
views=['toward_kitchen','across_room','plan','windows','toward_entry']
parser=argparse.ArgumentParser()
parser.add_argument('stage',choices=['all','gallery','cover','room','dining','rugs','check'])
parser.add_argument('rugs',nargs='*',metavar='RUG')
parser.add_argument('--lights',nargs='+',default=lighting,choices=lighting)
args=parser.parse_args()
rugs=args.rugs or ['current','navy','lahjargold','molly','waville','aevry','lahjarred','lahjarnavy','gray','tan','charcoal']
assert all(k in products for k in rugs)
lights=args.lights

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def source():
    paths=[*Path('engine').glob('*.py'),Path('engine/rugs.json'),*Path('engine/textures').glob('*.png'),
           *[Path('tools')/(k+'.json') for k in ('windows','kitchen','cover','details')]]
    return {str(p):sha(p) for p in sorted(paths)}

def check(file):
    with Image.open(file) as im:
        im.load()
        assert min(im.size)>1000,file
        assert im.getextrema()[0][1]>22,file

def render(script,name,params,outputs):
    if all(f.is_file() for f in outputs):
        for path in outputs:check(path)
        print('Checked',name,flush=True)
        return
    print(time.ctime(),'Starting',name,flush=True)
    start=time.monotonic()
    cmd=[str(queue),blender,'-b','--factory-startup','--disable-autoexec','--python-exit-code','1',
         '-P',('tools/main-gallery.py' if script=='collection' else 'engine/'+script+'.py'),'--',*params]
    record=log/(name+'.log')
    with record.open('w') as out:
        result=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT,
            env=dict(os.environ,STUDIO_GALLERY=str(frames),PYTHONDONTWRITEBYTECODE='1'))
    if result.returncode:
        print(record.read_text(errors='replace')[-1900:],flush=True)
        result.check_returncode()
    for path in outputs:check(path)
    print(time.ctime(),name,'complete',round(time.monotonic()-start,1),'s',flush=True)

def frame(k,v,l):return frames/f'{k}__{v}__{l}.jpg'
def rug_map(k,l):return cache/'rugs'/f'{k}-{l}-graded.png'
def atlas(part,k,l):return cache/'atlas'/f'{part}-{k}-{l}-graded.png'
def validate(part):
    a=cache/'atlas'
    assert (a/(part+'.bin')).read_bytes()==(a/(part+'.original')).read_bytes(),part
    assert (a/(part+'-parts.json')).read_bytes()==(root/'checks'/(part+'-parts.json')).read_bytes(),part
    assert (a/(part+'-charts.json')).read_bytes()==(cache/'check-overcast'/(part+'-charts.json')).read_bytes(),part

def complete():
    manifest=source()
    previous=json.loads((cache/'previous/assets-sha256.json').read_text())
    for k in products:
        for l in lighting:
            for v in views:
                p=frame(k,v,l)
                check(p)
                assert sha(p)!=previous.get('images/'+p.name),p
            check(rug_map(k,l))
            check(atlas('dining',k,l))
    for l in lighting:check(atlas('room','current',l))
    for part in ['room','dining']:validate(part)
    check(cache/'frames/cover.png')
    assert sum(f.stem.split('__')[1] in views for f in frames.glob('*.jpg'))==165
    assert len(list((cache/'rugs').glob('*-graded.png')))==33
    assert len(list((cache/'atlas').glob('*-graded.png')))==36
    assert manifest==baseline,'The render inputs changed during the build'
    (root/'checks/room-inputs.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('All 165 full-room views, 69 light maps, two mesh buffers and the opening camera verified.',flush=True)

inputs=build/'inputs.json'
baseline=source()
if not inputs.exists():
    assert not list(frames.glob('*.jpg')) and not list((cache/'atlas').glob('*-graded.png')) and not list((cache/'rugs').glob('*-graded.png'))
    inputs.write_text(json.dumps(baseline,indent=2)+'\n')
else:
    saved=json.loads(inputs.read_text())
    if saved!=baseline:
        diff=sorted(p for p in saved.keys() | baseline.keys() if saved.get(p)!=baseline.get(p))
        sys.exit('Changed scene inputs. Start a fresh build or regenerate the affected sets. '+', '.join(diff))

if args.stage in ('cover','all'):
    render('cover','cover',[],[cache/'frames/cover.png'])
if args.stage in ('gallery','all'):
    for k in rugs:
        for l in lights:
            render('collection',f'gallery-{k}-{l}',[k,l],[frame(k,v,l) for v in views])
if args.stage in ('rugs','all'):
    for k in rugs:
        render('rug_maps','fabric-'+k,[k,'--lights',','.join(lights)],[rug_map(k,l) for l in lights])
for part,size in [('room',3584),('dining',2688)]:
    if args.stage not in (part,'all'):continue
    for k in (['current'] if part=='room' else rugs):
        for l in lights:
            render('atlas',f'{part}-{k}-{l}',['--part',part,'--size',str(size),'--light',l,
                   '--rug',k,'--samples','96'],[atlas(part,k,l)])
            validate(part)
if args.stage in ('all','check'):complete()
