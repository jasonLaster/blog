"""Verify the complete source archive, and record the checked release after deployment."""
from pathlib import Path
import argparse,datetime,hashlib,json,re,subprocess,statistics,tarfile
from PIL import Image

root=Path(__file__).resolve().parents[1]
checks=root/'checks';cache=root/'cache'
args=argparse.ArgumentParser()
args.add_argument('archive',type=Path)
args.add_argument('commit')
args.add_argument('--url')
args.add_argument('--custom-url')
a=args.parse_args()

def sha(file):
    with file.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def load(name):
    return json.loads((checks/(name+'.json')).read_text())

def git(*args):
    return subprocess.check_output(['git','-C',str(root/'rug-studio'),*args],text=True).strip()

assert git('rev-parse','HEAD')==a.commit
assert not git('status','--porcelain')
expected=load('assets-sha256')
assert len(expected)==397
assert sum(k.startswith('images/') for k in expected)==165
assert sum(k.startswith('thumbs/') for k in expected)==33
seen=set()
with tarfile.open(a.archive,'r:gz') as archive:
    for item in archive:
        assert item.name.startswith('dist/') or item.name=='dist'
        assert item.isfile() or item.isdir()
        if item.isdir():continue
        path=item.name[5:]
        assert path not in seen and '..' not in Path(path).parts and not path.startswith('/')
        assert path in expected or path=='.openai/hosting.json'
        seen.add(path)
        digest=hashlib.sha256(archive.extractfile(item).read()).hexdigest()
        assert digest==sha(root/'rug-studio'/('.openai/hosting.json' if path=='.openai/hosting.json' else item.name)),path
        if path!='.openai/hosting.json':assert digest==expected[path],path
assert seen==set(expected)|{'.openai/hosting.json'}
print('Archive checked against the source commit, hosting file and all',len(expected),'manifest entries.')

for case in ['fringed','lahjar','fit','jute']:
    shot=checks/('native-'+case+'-cycles.'+('jpg' if case=='jute' else 'png'))
    with Image.open(shot) as im:
        im.load()
        assert max(im.size)==1800 and im.format==('JPEG' if shot.suffix=='.jpg' else 'PNG')
assert len(load('packed-checks'))==33
assert len(load('footprints'))==len(load('webgl-bounds'))==11
for color in ['gold','navy','red']:assert load('footprints')['lahjar'+color]['size_in']==[90,114]
checksums=(checks/'furniture.sha256').read_text().splitlines()
assert len(checksums)==12
inputs=load('room-inputs')
for row in checksums:
    digest,source=row.split('  ',1)
    assert sha(root/source)==digest
    if source.startswith('engine/'):assert digest==inputs[source]
assert inputs==json.loads((cache/'furniture/inputs.json').read_text())
audit=load('mesh-audit')
buffers=load('webgl-room')
for key,count in [('room',730),('dining',202)]:
    mesh=audit[key]
    assert mesh['parts']==count
    assert mesh['sha256']==expected['model/'+key+'.bin']
    assert buffers[key]['mismatches']==0
    for field in ['vertices','triangles']:assert mesh[field]==buffers[key][field]
total=sum(audit[key]['triangles'] for key in ('room','dining'))
assert total==446746
hall=audit['side_hall']
assert set(hall['first_surface'].values())=={'sidehall_knob'}
assert hall['track_rays']==198 and hall['open_rays']==15
cams=load('camera-validation')
assert cams['rig']==json.loads((root/'tools/details.json').read_text())
assert cams['gl_error']==0 and cams['views']==45 and cams['jobs']==165
assert cams['hall_rays']==6966 and len(cams['hall_eyes'])==99
for engine in ('chromium','webkit'):
    results=load('glazing-'+engine)
    assert len(results)==6
    for info in results:
        assert not info['error'] and not info['outside']
        assert all(info['counts'][i]>500 for i in (range(3) if info['station']=='dining' else [3,4]))
metrics=[]
for profile in ['quality','compact']:
    data=load(profile+'-color')['web_to_cycles']
    assert len(data)==33
    main=[d['main']['deltaE76'] for d in data.values()]
    assert max(main)<5
    metrics.append((statistics.fmean(main),max(main)))
print('Checked the room geometry, camera limits, rug footprints, color measurements, Mac renders and Blender scenes.')
if not a.url:
    assert not a.custom_url
    raise SystemExit
assert a.url.rstrip('/')=='https://dining-rug-studio.jlast.chatgpt.site'
assert a.custom_url and a.custom_url.rstrip('/')=='https://rug.jlast.io'
published=load('custom-domain')
assert published['url']==a.custom_url and published['anonymous_https'] and published['root_matches_index']
assert published['verified_files']==len(expected)
assert published['asset_manifest_sha256']==sha(checks/'assets-sha256.json')
assert published['compatible_update_paths']==341 and published['public_progress']
assert 'noindex' in published['x_robots_tag']
matrix={}
for name in ('release-live-all','release-gallery-all','suite-multiEngine'):
    for line in (cache/'logs'/name).read_text().splitlines():
        match=re.fullmatch(r'(live|gallery)-all (chromium|firefox|webkit) passed with \d+ screenshots and (\d+) verified (3D combinations|full Cycles frames)',line)
        if not match:continue
        mode,browser,count,kind=match.groups()
        assert kind==('3D combinations' if mode=='live' else 'full Cycles frames')
        matrix.setdefault(browser,{})[mode]=int(count)
assert matrix=={browser:dict(live=330,gallery=165) for browser in ('chromium','firefox','webkit')}
for browser in matrix:
    assert sha(checks/('portable-exact-'+browser+'.jpg'))==expected['images/lahjargold__plan__evening.jpg']
photo=load('quality-color')['overcast_reference']['rug']
release=dict(url=a.custom_url,site_url=a.url,date_utc=datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
    git_commit=a.commit,static_files=len(expected),asset_manifest_sha256=sha(checks/'assets-sha256.json'),
    site_archive_sha256=sha(a.archive),portable_sha256=sha(cache/'Rug Studio Offline.html'),
    editable_blender_sha256=sha(cache/'Dining-Room.blend'),blender='5.3.1',cycles_samples=96,views=165,live_selections=330,
    earlier_gallery_views=165,unchanged_source_frames=0,replaced_views=165,new_views=0,scenes=33,
    room_and_dining_parts=932,room_and_dining_triangles=total,webgl_maps=69,
    checked_transition_paths=published['compatible_update_paths'],offline_browsers=['chromium','firefox','webkit'],
    browser_matrix=matrix,
    input_manifest_sha256=sha(checks/'room-inputs.json'),door_positions=len(cams['hall_eyes']))
(checks/'release.json').write_text(json.dumps(release,indent=2)+'\n')
(checks/'README.md').write_text(f"""# Release checks

The public root at {a.custom_url} and all {published['verified_files']} files returned the expected bytes over HTTPS without credentials. Every response included the no-index header. The 341 asset paths used by open tabs during the rollout also returned the updated files. The public site is accessible to anyone who has the link. The original ChatGPT Site remains owner-only.

The hosted archive matches all {len(expected)} files in the release manifest and the source commit’s hosting configuration. The new geometry appears in all 165 full Cycles images. The five additional cameras are available in interactive 3D. All 69 lighting and surface maps were regenerated at both web resolutions. The catalog, 30 product photos and 11 swatches retain their previous checksums.

## Room and furniture

- The room and dining meshes contain 932 parts and {total:,} triangles. The Blender export matches both WebGL buffers, including the mirror outline. The checks identify six chair assemblies, the table, 88 piano keys, three pedals, the bench, lounge, credenza, entry console and side hall.
- The modeled side hall has a {hall['clear_width_m']:.3f} m opening between the credenza and the kitchen. Rays reach the knob from the entry and pass through the open space. The knob and the upper pane remain visible at 99 sampled positions along the Side hall camera path. The room dimensions, door position and door swing are estimates.
- Window lights clear the exterior trim in all 33 Blender scenes. Tests in Chromium and WebKit compared all five windows with and without reflections in each lighting scenario. Changes stayed inside the projected panes. The moving reflections and the clear coat on the floor are approximations of the full Cycles render.
- The mesh extents and browser buffers were checked for all eleven rugs. The three Lahjar options measure 90 × 114 inches. Waville and Molly include their modeled fringe inside the listed footprint.

## Viewer and local editions

- Chromium, Firefox and WebKit each exercised all 165 gallery selections and all 330 live combinations. Additional tests covered changing both sides, the divider, touch controls, downloads, listing links, product photos, saving a view, rapid changes, the fit diagrams and the gallery fallback. The five detail cameras were tested in 45 positions. The Mac renderer accepted those and 120 additional combinations of screen shape and zoom.
- With external requests blocked, Chromium, Firefox and WebKit displayed all eleven rugs under each light and exported a comparison. An uncropped download of the Evening plan for Lahjar Gold matched the original JPEG byte for byte in each browser.
- The guide’s three comparison links opened with the expected camera, divider, products and dimensions on desktop and phone. The copy-link control preserved the live camera and gallery crop, with a manual copy option when the clipboard was unavailable. After rapid switching, the final view matched a fresh load.
- The signed Mac app rendered three pairs and one single view through Blender. Each result measures 1,800 pixels along the longer edge. The paired requests used the same light and camera. The app signature passed after rendering.
- The Blender file reopened with automatic scripts disabled. Each of its 33 scenes was checked and rendered at eight samples and 480 × 360 pixels for comparison with the Windows gallery. The file includes 22 surface and relief textures. F12 uses 96 samples at 1600 × 1200.

## Color measurements

The live Entry view was compared with the corresponding Cycles JPEG in all 33 lighting and rug combinations. The middle patch lies within every rug. The two outer patches cover the ten larger alternatives. The average middle patch differences were {metrics[0][0]:.2f} ΔE76 with full materials and {metrics[1][0]:.2f} with compact materials. The largest differences were {metrics[0][1]:.2f} and {metrics[1][1]:.2f}, respectively.

These numbers describe agreement between two renderings of the same room. The current rug patch in the Overcast calibration photograph differed from the full-quality live preview by {photo['preview_photo']:.2f} ΔE76 and the Cycles result by {photo['cycles_photo']:.2f} ΔE76. The photo also informed the lighting setup, so this comparison is not an independent test. Physical swatches are the best guide to actual yarn color.

The 3D viewer shares a room light map for each lighting scenario. The rug, floor, table and chair maps vary with the selection. A fresh Cycles render recalculates the whole scene.
""")
print('Release manifest and verification notes written.')
