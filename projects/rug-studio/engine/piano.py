"""Open-frame digital piano. Local X runs bass to treble, +Y to the wall."""
from math import pi, sin, cos
from mathutils import Vector
import room
from room import M
from finishes import wood
from joinery import (handle, block, disk, span, prism, loft, post, linked,
                     lathe, rect, rounded, tube)

def keyboard(parent):
    bed=handle('piano_keyboard · 88 keys',(0,0,0),parent=parent)
    pitch=.02348
    start=-26*pitch
    # Boundaries following white keys A B C D E F G, beginning on A0.
    # Black key centres are staggered slightly to leave even white-key tails.
    offsets={0:.0014,2:-.0018,3:.0018,5:-.0023,6:0}
    gaps={i:start+(i+1)*pitch+offsets[i%7] for i in range(51) if i%7 in offsets}
    assert len(gaps)==36
    span('piano_action bed',parent,(-.619,-.169,.707),(.619,-.006,.728),M.anthracite,.001)
    span('piano_felt',parent,(-.616,-.019,.749),(.616,-.013,.755),M.felt,.00075)
    for i in range(52):
        x=start+(i+.5)*pitch
        lo,hi=-pitch/2+.00048,pitch/2-.00048
        outline=[(lo,-.077),(hi,-.077)]
        if i in gaps:
            t=gaps[i]-x-.00645
            outline.extend([(hi,-.0238),(t,-.0238),(t,.074)])
        else:outline.append((hi,.074))
        if i-1 in gaps:
            t=gaps[i-1]-x+.00645
            outline.extend([(t,.074),(t,-.0238),(lo,-.0238)])
        else:outline.append((lo,.074))
        key='ABCDEFG'[i%7]+str((i+5)//7)
        ob=prism(f'piano_natural {i+1:02} · {key}',bed,outline,-.012,.012,M.key,
                 .00066,at=(x,-.09,.74),segments=2)
        ob['key']=key
    base=None
    for j,(i,x) in enumerate(gaps.items()):
        name=f'piano_sharp {j+1:02}'
        if base is None:
            # Black key fronts slope away from the player, with a small crown.
            rings=[rect(0,0,.01112,.093,0),rect(0,0,.01106,.093,.012),
                   rect(0,.00135,.010,.0903,.024),rect(0,.002,.00985,.089,.0251)]
            base=loft(name,bed,rings,M.anthracite,.00063,at=(x,-.063,.739),segments=2)
            ob=base
        else:ob=linked(base,name,bed,at=(x,-.063,.739))
        ob['after_white']=i+1
    for s in (-1,1):
        block('piano_cheek '+str(s),parent,(s*.631,-.09,.741),(.039,.152,.037),
              wood('Piano','Y',3),.002)
    # Discreet on/off button and a short row of control pads on the bass cheek.
    disk('piano_power ring',parent,(-.63,-.054,.7593),.0082,.0022,M.bronze)
    disk('piano_power',parent,(-.63,-.054,.7601),.00675,.00155,M.knob)
    for i in range(4):
        block(f'piano_control_{i}',parent,(-.631,-.08-i*.013,.7595),(.014,.009,.002),
              M.hardware,.0008,segments=2)

def pedals(parent):
    base=handle('piano_pedals · 3 brass levers',(0,.024,0),parent=parent)
    prism('piano_pedal plate',base,rounded(.275,.237,.024),.004,.015,
          wood('Piano','X',2,flat=True),.0026,at=(0,.01,0))
    for u in (-1,1):
        for v in (-1,1):
            disk('piano_pedal foot',base,(u*.106,.01+v*.093,.002),.011,.004,M.hardware)
    block('piano_pedal case',base,(0,.065,.055),(.255,.113,.08),
          M.bronze,.009,segments=5)
    block('piano_pedal cap',base,(0,.066,.096),(.256,.115,.011),
          wood('Piano','X',3,flat=True),.004)
    for i,x in enumerate([-.074,0,.074]):
        block('piano_pedal slot '+str(i+1),base,(x,.008,.051),(.036,.004,.032),M.hole,.0017)
        # Consecutive elliptical sections across the blade, toward the toe.
        sections=[(.016,.052,.022,.013),(-.031,.050,.021,.012),(-.059,.048,.027,.011),
                  (-.080,.048,.036,.012),(-.089,.049,.036,.012),(-.096,.050,.029,.011),
                  (-.100,.051,.019,.008),(-.1015,.052,.007,.005)]
        rings=[]
        for y,z,w,h in sections:
            rings.append([(w/2*cos(j*pi/9),y,z+h/2*sin(j*pi/9)) for j in range(18)])
        loft(f'piano_pedal {i+1}',base,rings,M.pedal,at=(x,0,0),smooth=True)

def bench(parent):
    root=handle('bench_move',(0,-.265,0),parent=parent)
    w,d=.57,.315
    for s in (-1,1):
        for t in (-1,1):
            post('bench_leg '+str((s,t)),root,[(0,0,.027,.028,0),(0,0,.036,.036,.387),
                (0,0,.036,.036,.431)],wood('Piano','Z',2+s),.004,
                at=(s*(w/2-.024),t*(d/2-.023),0))
        block(f'bench_front rail {s}',root,(0,s*(d/2-.024),.404),(.487,.031,.054),wood('Piano','X',1),.0026)
        block(f'bench_side rail {s}',root,(s*(w/2-.025),0,.404),(.031,.234,.054),wood('Piano','Y',1),.0025)
    block('bench_deck',root,(0,0,.429),(.559,.303,.012),wood('Piano','X',2,flat=True),.002)
    rings=[]
    for z,shrink in [(-.033,.013),(-.031,.005),(-.026,.001),(-.021,0),(.007,0),
                     (.018,.003),(.026,.010),(.032,.022),(.034,.037)]:
        rings.append([(x,y,z) for x,y in rounded(w-2*shrink,d-2*shrink,.032,8)])
    # Turn the upper panel down into an oval relief without a split at the centre.
    from math import atan2
    outer=rings[-1]
    for a,b,z,t in [(.226,.109,.034,.32),(.216,.105,.032,.59),
                    (.210,.102,.027,.80),(.202,.097,.023,1),(.187,.087,.022,1),
                    (.159,.072,.022,1),(.11,.048,.021,1),(.046,.022,.021,1)]:
        ring=[]
        for x,y,_ in outer:
            phi=atan2(y/.121,x/.248)
            ring.append((x*a/.248*(1-t)+cos(phi)*a*t,y*b/.121*(1-t)+sin(phi)*b*t,z))
        rings.append(ring)
    loft('bench_seat · padded',root,rings,M.bench,at=(0,0,.465),smooth=True)
    tube('bench_welt',root,[(x,y,.484) for x,y in rounded(.564,.309,.030,9)],.00117,M.bench,loop=True)
    return root

def build():
    root=handle('Piano · move',(.215,2.617,0),pi/2,
                estimate_m=[1.370,.372,.921],keyboard='52 natural and 36 raised notes')
    # Slim keyboard carcass with the sound module visible below the keybed.
    block('piano_console',root,(0,.075,.694),(1.309,.172,.128),wood('Piano','X',1),.0035)
    block('piano_front apron',root,(0,-.171,.689),(1.308,.021,.085),wood('Piano','X',4),.0024)
    block('piano_shelf below action',root,(0,-.012,.647),(1.303,.309,.031),wood('Piano','X',2),.002)
    block('piano_speaker box',root,(0,.017,.615),(1.104,.239,.053),M.anthracite,.006)
    block('piano_underside',root,(0,.068,.569),(1.097,.135,.05),M.knob,.006)
    block('piano_key slip',root,(0,-.01,.757),(1.308,.009,.028),wood('Piano','X',2),.0018)
    block('piano_top deck',root,(0,.083,.766),(1.323,.183,.019),wood('Piano','X',3,flat=True),.002)
    # Full-width inclined music desk, resting lip and two small hinge knuckles.
    rail=handle('piano_music rest · pivot',(0,.051,.785),parent=root)
    rail.rotation_euler.x=-.49
    block('piano_music rest',rail,(0,0,.069),(1.304,.019,.142),wood('Piano','X',2,-.124),.004)
    block('piano_slope support',root,(0,.133,.841),(1.295,.014,.137),wood('Piano','X',3),.003)
    block('piano_score ledge',root,(0,.010,.781),(.64,.022,.013),wood('Piano','X',3,flat=True),.0023)
    for s in (-1,1):
        disk(f'piano_hinge {s}',root,(s*.571,.056,.782),.006,.074,M.bronze,(1,0,0))
        block(f'piano_end {s}',root,(s*.668,.002,.707),(.028,.323,.139),wood('Piano','Y',4),.002)
        # Slightly cambered side rails over the cheeks.
        block(f'piano_rim {s}',root,(s*.668,.003,.783),(.033,.365,.014),
              wood('Piano','Y',3),.004,rot=(.021,0,0))
        for u in (-1,1):
            post(f'piano_leg {s} {u}',root,
                 [(s*.006,u*.005,.0215,.024,0),(0,0,.031,.034,.59),
                  (0,0,.032,.038,.776+u*.003)],
                 wood('Piano','Z',2+u),.0043,at=(s*.668,u*.164,0))
            disk(f'piano_foot {s} {u}',root,(s*.674,u*.169,.001),.009,.002,M.hardware)
        block(f'piano_side stretcher {s}',root,(s*.669,.002,.156),(.023,.306,.034),
              wood('Piano','Y',2),.002)
        disk(f'piano_bolt {s}',root,(s*.683,.165,.361),.005,.002,M.knob,(s,0,0))
    block('piano_low back rail',root,(0,.158,.36),(1.314,.023,.053),wood('Piano','X',1),.0026)
    keyboard(root)
    pedals(root)
    bench(root)
    return root
