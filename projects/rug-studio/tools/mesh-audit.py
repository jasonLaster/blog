"""Inspect the *shipped* Blender index buffers and ray-test the right-hand door.

With --probe, read an isolated preflight export instead of the site.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--probe',type=Path)
parser.add_argument('--tracks',type=Path,help='Camera positions saved from the live renderer')
args=parser.parse_args()
probe=args.probe
model=probe or root/'rug-studio/dist/model'
checks=probe or root/'checks'
summary={}

class Mesh:
    def __init__(self,key):
        raw=(model/(key+'.bin')).read_bytes()
        if not probe:
            assert raw==(root/'cache/atlas'/(key+'.original')).read_bytes()
        self.parts=json.loads((checks/(key+'-parts.json')).read_text())
        n,*counts=map(int,np.frombuffer(raw,'<u4',8))
        positions=np.frombuffer(raw,'<f4',n*5,32).reshape(-1,5)
        indices=np.frombuffer(raw,'<u4',offset=32+20*n)
        assert np.isfinite(positions).all() and positions[:,3:].min()>=0 and positions[:,3:].max()<=1
        assert len(indices)==sum(counts) and indices.max()<n
        self.points=positions[:,:3]
        self.faces=indices.reshape(-1,3)
        self.spans={}
        self.labels=np.full(len(self.faces),-1,dtype=int)
        self.names=list(self.parts)
        for i,(name,p) in enumerate(self.parts.items()):
            layer,start,size=(p[a] for a in ('layer','start','count'))
            assert not start%3 and not size%3 and size>0 and 0<=start<start+size<=counts[layer],name
            a=(sum(counts[:layer])+start)//3
            span=slice(a,a+size//3)
            assert np.all(self.labels[span]==-1),name
            self.labels[span]=i
            self.spans[name]=span
        assert self.labels.min()>=0
        summary[key]=dict(parts=len(self.parts),vertices=n,triangles=len(self.faces),
                          sha256=hashlib.sha256(raw).hexdigest())
        print(key,len(self.parts),'mesh parts,',len(self.faces),'triangles')
    def bounds(self,name):
        verts=self.points[self.faces[self.spans[name]].ravel()]
        return np.stack((verts.min(0),verts.max(0))).astype(float)
    def find(self,prefix,count):
        keys=[k for k in self.parts if k.startswith(prefix)]
        assert len(keys)==count,(prefix,len(keys),count)
        return keys

room=Mesh('room')
dining=Mesh('dining')
assert room.parts['mirror_glass']['layer']==6
assert [k for k,b in room.parts.items() if b['layer']==6]==['mirror_glass']
glass=room.bounds('mirror_glass')
assert np.allclose(glass,[[3.935,1.311,1.317],[3.941,2.329,1.883]],atol=.001),glass
assert np.allclose(dining.bounds('table_top'),[[1.495,1.385,.72],[2.465,3.215,.76]],atol=.001)
dining.find('table_leg_',4)
seats=[]
for j in range(6):
    prefix='chair'+str(j)+'_'
    dining.find(prefix,31)
    for part in ['front leg','back leg']:dining.find(prefix+part,2)
    for end in ['front','back']:
        for pad in dining.find(prefix+end+' glide ',2):
            assert abs(dining.bounds(pad)[0,2])<1e-5
    crest,=dining.find(prefix+'crest',1)
    seat,=dining.find(prefix+'seat',1)
    assert dining.bounds(crest)[1,2]>dining.bounds(seat)[1,2]>.4
    seats.append(dining.bounds(seat).mean(0))
assert len(set(tuple(np.round(p,3)) for p in seats))==6
for kind,total in [('natural',52),('sharp',36)]:
    keys=room.find('piano_'+kind+' ',total)
    spans=[room.bounds(k) for k in keys]
    assert len(set(round(float(p[:,1].mean()),4) for p in spans))==total
for k in ['piano_pedal 1','piano_pedal 2','piano_pedal 3','bench_welt','ac_seat','ac_back',
          'ac_seat welt','ac_back welt','sb_top','sidehall_switch plate','sidehall_door upper light',
          'hall_case_l','hall_case_r','hall_case_t','front_door','door_arch transom',
          'lead_axis','mural_fans · drawn gold line']:
    assert k in room.parts,k
for label,n in [('bench_leg ',4),('bench_seat',1),('ac_arm ',2),('sb_cane',4),
                ('pic_shelf_board',2),('pic_shelf_leg',4),('sidehall_door field',3),('door_lite ',5)]:
    room.find(label,n)
assert room.bounds('sb_top')[1,1]<room.bounds('sidehall_near jamb')[0,1]
assert room.bounds('hall_case_t')[0,1]>room.bounds('sidehall_far jamb')[1,1]
assert room.bounds('front_door')[1,1]<0
for name in ['sidehall_floor','sidehall_edge floor','sidehall_next room floor']:
    assert room.parts[name]['layer']==3
summary['mirror_m']=glass.round(4).tolist()
summary['seats_m']=np.round(seats,4).tolist()

# Cast in world coordinates against all double-sided triangles, across both
# buffers, including the passage, furniture and adjoining kitchen walls.
tris=np.vstack([m.points[m.faces] for m in (room,dining)]).astype(float)
lo=tris.min(1);hi=tris.max(1)
def first_hit(origin,target):
    origin=np.asarray(origin,dtype=float)
    direction=np.asarray(target,dtype=float)-origin
    # First reject boxes completely outside this finite segment.
    test=(hi>=np.minimum(origin,target))&(lo<=np.maximum(origin,target))
    ids=np.flatnonzero(test.all(1))
    a,b,c=tris[ids].transpose(1,0,2)
    edge1=b-a;edge2=c-a
    dot=lambda x,y:np.sum(x*y,axis=-1)
    h=np.cross(direction,edge2)
    det=dot(edge1,h)
    inv=np.divide(1.,det,out=np.zeros_like(det),where=np.abs(det)>1e-13)
    s=origin-a
    u=inv*dot(s,h)
    q=np.cross(s,edge1)
    v=inv*dot(direction,q)
    t=inv*dot(edge2,q)
    where=np.flatnonzero((u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(t>1e-7)&(t<=1+1e-8))
    if not len(where):return None
    idx=ids[where[np.argmin(t[where])]]
    if idx<len(room.faces):return room.names[room.labels[idx]]
    return dining.names[dining.labels[idx-len(room.faces)]]

knob=room.bounds('sidehall_knob').mean(0)
assert knob[0]>4 and 4.7<knob[1]<5.3 and .92<knob[2]<1.12
views={'Entry Cycles':[2.05,-.75,1.55],'Entry 3D':[1.98,-.72,1.55],
       'Blender Entrance':[2.272,-1.27,1.57],'Blender Hall':[2.385,.762,1.46],
       'Side hall 3D and Cycles':json.loads((root/'tools/details.json').read_text())['sidehall']['eye']}
hits={name:first_hit(eye,knob) for name,eye in views.items()}
print('Door line of sight',hits)
assert set(hits.values())=={'sidehall_knob'},hits
near=room.bounds('sidehall_near jamb')[1,1]
far=room.bounds('sidehall_far jamb')[0,1]
assert 3.50<near<3.75 and 4.60<far<4.85 and .94<far-near<1.22
for y in np.linspace(near+.08,far-.08,5):
    for z in [.1,1.,1.95]:
        hit=first_hit([3.35,y,z],[4.43,y,z])
        assert hit is None,(y,z,hit)
summary['side_hall']=dict(knob_m=knob.round(4).tolist(),clear_width_m=round(far-near,4),
                          open_rays=15,first_surface=hits)
if args.tracks:
    track=json.loads(args.tracks.read_text())
    assert track['rig']==json.loads((root/'tools/details.json').read_text())
    eyes=track['hall_eyes']
    assert len(eyes)==99 and len({tuple(p) for p in eyes})==99
    pane=room.bounds('sidehall_door upper light').mean(0)
    for pos in eyes:
        for target,name in [(knob,'sidehall_knob'),(pane,'sidehall_door upper light')]:
            found=first_hit(pos,target)
            assert found==name,(pos,found,name)
    summary['side_hall']['track_rays']=2*len(eyes)
    print('Knob and upper pane are clear at all',len(eyes),'sampled camera positions.')
(checks/'mesh-audit.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print('Table, six chairs, 88 keys, bench, credenza, mirror, lounge, console and right-hand hall verified.')
