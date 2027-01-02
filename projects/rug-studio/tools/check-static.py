"""Integrity and privacy check of the static release. No personal reference photos."""
from pathlib import Path
import gzip, json, hashlib, re, struct
from PIL import Image
from itertools import product
root=Path(__file__).resolve().parents[1]
dist=root/'rug-studio'/'dist'
source=Path.home()/'dining-rug-studio-v4'
ref=json.loads((root/'engine/rugs.json').read_text())
catalog=json.loads((dist/'catalog.json').read_text())
assert set(ref)==set(catalog)
new={'aevry':1014603148,'molly':109413654,'waville':1426308798,
     'lahjarred':92279034,'lahjarnavy':98884907,'lahjargold':98884880}
rugs=['navy','charcoal','gray','tan',*new,'current']
refs=root/'references/wayfair'
listings=json.loads((refs/'sources.json').read_text())
assert set(listings)==set(new)
lights=['sunny','overcast','evening']
views={'across_room':(1600,1200),'toward_kitchen':(1200,1600),'plan':(1200,1400),'windows':(1600,1200),'toward_entry':(1200,1600)}
rig=json.loads((root/'tools/details.json').read_text())
assert list(rig)==['table','piano','credenza','lounge','sidehall']
assert json.loads((dist/'details.js').read_text().split('export const details = ')[1].strip().removesuffix(';'))==rig

assert set(rugs)==set(ref)
for key,item in catalog.items():
    assert all(ref[key][k]==v for k,v in item.items())
    if key!='current':
        assert item['url'].startswith('https://www.wayfair.com/rugs/pdp/') and '?piid=' in item['url']
        assert item['size_ft']==([79/12,110/12] if key=='molly' else [7.5,9.5])
        if key in new:
            s=listings[key]
            assert item['url']==s['listing'] and item['url'].endswith('?piid='+str(new[key]))
            assert item['color']==s['color'] and s['price_read']==item['price']
            assert [round(ft*12) for ft in item['size_ft']]==s['size_in']
            assert item['pile_in']==ref[key]['pile_in']
            assert item.get('fringe_m',0)==ref[key].get('fringe_m',0)
            for filename,raw in s['assets'].items():
                assert hashlib.sha256((refs/filename).read_bytes()).hexdigest()==raw['sha256']
            for kind in ('full','height','color'):
                with Image.open(root/'engine/textures'/f'{key}_{kind}.png') as im:
                    im.load()
                    h=round(256*(item['size_ft'][1]-2*item.get('fringe_m',0)/.3048))
                    assert im.size==((round(item['size_ft'][0]*256),h) if kind=='full' else (768,768))
    else:
        assert item['url'] is None and item['size_ft']==[5,8]
allowed={'index.html','mark.svg','studio.js','studio.css','space.js','icons.js','gestures.js','renderer.js','cover.webp',
         'assets.js','fit.js','catalog.json','geist.woff2','font-license.txt','model/room.bin','model/dining.bin'}
allowed.update('swatches/'+k+'.jpg' for k in rugs)
allowed.update(f'products/{k}-{i}.webp' for k,i in product(rugs[:-1],[0,1,5]))
expected={f'images/{k}__{v}__{l}.jpg':dims for k,(v,dims),l in product(rugs,views.items(),lights)}
allowed.update(expected)
allowed.update(['details.js','status.json'])
release=json.loads((dist/'status.json').read_text())
assert set(release)=={'live','stills'}
assert len(release['live'])==33 and set(release['live'])=={k+'-'+l for k,l in product(rugs,lights)}
assert len(release['stills'])==165 and {f'images/{k}.jpg' for k in release['stills']}==set(expected)
transport={f'model/compressed/{part}.bin' for part in ('dining','room')}
allowed.update(transport)
thumbs={f'thumbs/{k}-{l}.webp' for k,l in product(rugs,lights)}
allowed.update(thumbs)
for sub in ['model','model/compact']:
    for light in lights:
        allowed.add(f'{sub}/room-{light}.webp')
        for rug in rugs:
            allowed.add(f'{sub}/dining-{rug}-{light}.webp')
            allowed.add(f'{sub}/{rug}-{light}.webp')
allfiles={p.relative_to(dist).as_posix() for p in dist.rglob('*') if p.is_file()}
assert allfiles==allowed,dict(missing=sorted(allowed-allfiles),unexpected=sorted(allfiles-allowed))
assert not any(p.is_symlink() for p in dist.rglob('*'))
hashes={};images=set()
for name in sorted(allowed):
    path=dist/name
    data=path.read_bytes()
    assert len(data)>50,name
    assert b'/Users/' not in data and b'IMG_40' not in data and b'ref/room/' not in data,name
    hashes[name]=hashlib.sha256(data).hexdigest()
    if path.suffix in ('.webp','.jpg'):
        with Image.open(path) as im:
            im.load()
            assert not im.getexif().get(34853),name
            assert im.width and im.height
            if name in expected:
                assert im.size==expected[name],(name,im.size,expected[name])
            if name in thumbs:
                assert im.size==(144,1000),name
            if name.startswith('model/'):
                assert max(im.size)<=(2048 if '/compact/' in name else 3584),name
                assert im.getextrema()[0][1]>22,name
                key=path.stem.split('-')[0]
                if key in ref:
                    w,h=ref[key]['size_ft']
                    assert abs(im.width/im.height-w/h)<.0015,(name,im.size)
                    if ref[key].get('fringe_m'):
                        assert im.mode=='RGBA',name
                        mask=im.getchannel('A')
                        for y in (0,im.height-3):
                            assert mask.crop((0,y,im.width,y+3)).getextrema()[0]==0,name
                        assert mask.crop((15,im.height//10,im.width-15,9*im.height//10)).getextrema()==(255,255),name
            rgb=im.convert('RGB').tobytes()
            fingerprint=hashlib.sha256(rgb).digest()
            assert fingerprint not in images,('duplicate image',name)
            images.add(fingerprint)
    if path.suffix=='.bin':
        if name in transport:
            assert gzip.decompress(data)==(dist/'model'/path.name).read_bytes()
            assert len(data)<(dist/'model'/path.name).stat().st_size*.5
            print(name,len(data),'compressed bytes')
            continue
        assert data==(root/'cache/atlas'/path.with_suffix('.original').name).read_bytes()
        n,*counts=struct.unpack('<8I',data[:32])
        assert len(data)==32+20*n+4*sum(counts)
        assert n>6000 and all(c%3==0 for c in counts)
        assert max(struct.unpack('<%dI'%sum(counts),data[32+20*n:]))<n
        print(name,n,'vertices,',sum(counts)//3,'triangles')
    if path.suffix in ('.html','.css','.js'):
        assert not re.search(r'(?:src=|fetch\(|url\()[\s\x22\x27]*https?://',data.decode()),name
checks=root/'checks'
inputs=json.loads((checks/'room-inputs.json').read_text())
inputs_here=[*(root/'engine').glob('*.py'),root/'engine/rugs.json',*(root/'engine/textures').glob('*.png'),
             *[root/'tools'/(k+'.json') for k in ('windows','kitchen','cover','details')]]
assert inputs=={str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs_here}
assert {'engine/'+k+'.py' for k in ('dining','piano','buffet','lounge','side_hall','finishes','joinery','millwork','final_details')}<=inputs.keys()
original_frames=0
for f in (source/'renders').glob('*.jpg'):
    if f'images/{f.name}' in expected:
        assert f.read_bytes()!=(dist/'images'/f.name).read_bytes(),f.name
        original_frames+=1
assert original_frames==35,original_frames
assert (root/'engine/room.py').read_bytes()!=(source/'room.py').read_bytes()
original=json.loads((source/'rugs.json').read_text())
assert original=={k:v for k,v in ref.items() if k not in new}
for tex in (source/'textures').glob('*.png'):
    assert tex.read_bytes()==(root/'engine/textures'/tex.name).read_bytes()
# A new chair, door or sliver of window glass changes direct light and bounce.
# Keep the independent rug source inputs and replace every room-dependent file.
previous=json.loads((root/'cache/previous/assets-sha256.json').read_text())
assert set(previous)==allowed-transport-thumbs-{'details.js','status.json'}
replaced={name for name in previous if name.startswith(('images/','model/')) or name=='cover.webp'}
retained={name for name in allowed if name.startswith(('products/','swatches/')) or name=='catalog.json'}
assert len(replaced)==306 and len(retained)==42
assert len(expected)==165 and len(images)==378 and len(allowed)==397
assert sum(name.startswith('model/') and name.endswith('.webp') for name in replaced)==138
for name in sorted(replaced):assert hashes[name]!=previous[name],('stale room asset',name)
for name in sorted(retained):assert hashes[name]==previous[name],('changed catalog entry',name)
assert not {hashes[name] for name in replaced|thumbs|set(expected)}.intersection(previous.values())
print('Rebuilt room assets:',len(replaced),'Unchanged catalog files:',len(retained))
for f in (source/'ref/room').glob('*'):
    if f.is_file():assert hashlib.sha256(f.read_bytes()).hexdigest() not in hashes.values()
(checks/'assets-sha256.json').write_text(json.dumps(hashes,indent=2)+'\n')
print(len(allowed),'files;',len(images),'unique images;',len(expected),'new full-size renders.')
print('Full matrix, geometry, color inputs, links and asset privacy checks passed.')
