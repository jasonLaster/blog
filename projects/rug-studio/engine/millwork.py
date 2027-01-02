"""The mouldings, leaded light and entrance leaf seen around the furniture."""
from math import cos, sin, pi
import room
from room import M
from joinery import block, span, tube, handle, lathe, disk, prism, mesh

def leadlight(y0,y1,z0,z1):
    """Draw one quadrant in proportions of the visible sash, then reflect it."""
    root=handle('lead_window · floral came',(0,(y0+y1)/2,(z0+z1)/2))
    half_y=(y1-y0)/2-.048
    half_z=(z1-z0)/2-.048
    came=room.principled('Lead · soldered pewter',(.066,.059,.048),rough=.34,metal=.53)
    def line(label,points,u=1,v=1,r=.00235,closed=False):
        pts=[(-.033,u*y*half_y,v*z*half_z) for y,z in points]
        tube('lead_'+label,root,pts,r,came,8,loop=closed)
    def bez(points):
        a,b,c,d=points
        return [tuple((1-t)**3*a[k]+3*(1-t)**2*t*b[k]+3*t**2*(1-t)*c[k]+t**3*d[k]
                      for k in (0,1)) for t in [j/15 for j in range(16)]]
    # Thin perimeter rail and the divided border between the diamonds.
    line('axis',[(0,-1),(0,1)],r=.002)
    for u in [-1,1]:
        line('shoulder',[(.925,-1),(.925,1)],u,r=.002)
        line('ribbon',[(.469,-1),(.469,1)],u,r=.0019)
        line('stem',[(.701,0),(1,0)],u)
        line('bud',bez([(.556,0),(.606,.135),(.649,.13),(.727,0)])[:-1]+
             bez([(.727,0),(.651,-.127),(.606,-.139),(.556,0)])[:-1],u,closed=True)
        line('finial',[(.727,0),(.793,.079),(.86,0),(.793,-.079)],u,closed=True)
        for v in [-1,1]:
            line('skirt',[(.0,.794),(1,.794)],u,v,r=.0019)
            line('jewel',[(.871,.794),(.925,.65),(.981,.794),(.925,.938)],u,v,closed=True)
            line('swag',bez([(.0,.43),(.122,-.008),(.416,.040),(.469,.30)]),u,v)
            line('hinge',bez([(.0,.495),(.022,.301),(.166,.106),(.30,.052)])[:-1]+
                bez([(.30,.052),(.40,.009),(.472,.029),(.546,0)]),u,v,r=.00195)
            line('inner leaf',bez([(.552,0),(.544,.137),(.444,.175),(.469,.31)])[:-1]+
                 bez([(.469,.31),(.534,.276),(.596,.137),(.552,0)])[:-1],u,v,closed=True)
            line('outer leaf',bez([(.581,.041),(.597,.102),(.581,.183),(.548,.221)])[:-1]+
                 bez([(.548,.221),(.645,.211),(.635,.104),(.605,.067)]),u,v,r=.00205)
            line('bail',bez([(0,.766),(.058,.699),(.046,.57),(0,.49)]),u,v)
    for v in [-1,1]:
        line('centre diamond',[(0,.928),(.061,.795),(0,.659),(-.061,.795)],1,v,closed=True)
    return root

def frame(label,parent,origin,axis,a,b,low,high,profiles):
    """One mitred, closed stepped moulding. Profile is (inset, projection)."""
    p=[];f=[]
    for inset,depth in profiles:
        for y,z in [(a+inset,low+inset),(b-inset,low+inset),
                    (b-inset,high-inset),(a+inset,high-inset)]:
            p.append((origin+depth,y,z) if axis=='X' else (y,origin+depth,z))
    n=len(profiles)
    for j in range(n):
        m=(j+1)%n
        for i in range(4):
            k=(i+1)%4
            f.append((j*4+i,j*4+k,m*4+k,m*4+i))
    return mesh(label,parent,p,f,M.trim,.00057,recalc=True,segments=2,angle=.58)

BEAD=[(0,0),(0,.004),(.002,.007),(.004,.008),(.006,.008),
      (.009,.011),(.011,.012),(.014,.011),(.016,.008),(.019,.007),(.022,.007),(.022,0)]

def inset_panels():
    root=handle('pane_fitted trim')
    for i,(ya,yb) in enumerate([(1.023,1.877),(3.273,4.127)]):
        frame('pane_apron '+str(i),root,0,'X',ya,yb,.221,.678,BEAD)
    frame('pane_keyboard wall',root,0,'X',1.96,3.198,.206,1.424,BEAD)
    frame('pane_leaded light',root,0,'X',1.944,3.208,1.371,2.287,BEAD)
    for j,(a,b) in enumerate([(.101,.95),(2.993,3.836)]):
        frame('pm_entry panel '+str(j),None,0,'Y',a,b,.215,2.114,BEAD)
    for i,(y0,y1) in enumerate([(1.05,1.85),(3.3,4.10)]):
        span('win_sill nosing '+str(i),root,(.023,y0-.105,.773),(.054,y1+.105,.792),M.trim,.0035)
        for y in [y0+.106,y1-.106]:
            block('win_sash lift',root,(-.014,y,.868),(.018,.052,.014),M.trim,.0026)
            block('win_sash lift lip',root,(-.004,y,.872),(.006,.051,.016),M.trim,.0024)
    # In the photographs the painted skirting has a small ogee cap.
    for i,(x0,x1) in enumerate([(0,1.05),(2.9,3.941)]):
        span('base_entry cap '+str(i),None,(x0,.005,.146),(x1,.024,.165),M.trim,.004)
    span('base_window cap',None,(0,.004,.149),(.023,4.92,.165),M.trim,.005)
    span('base_window bead',None,(0,.004,.166),(.016,4.92,.174),M.trim,.003)
    # The thermostat is a useful scale cue by the lounge chair.
    x,y,z=.462,.004,1.593
    block('pane_thermostat plate',root,(x,y,z),(.139,.009,.143),M.trim,.004)
    disk('pane_thermostat rim',root,(x,.020,z),.045,.026,M.steel,(0,1,0),48,.0024)
    disk('pane_thermostat readout',root,(x,.033,z),.039,.004,M.knob,(0,1,0),48,.0017)
    disk('pane_thermostat glass',root,(x,.035,z),.030,.003,M.hardware,(0,1,0),48,.001)
    # Flanking recessed panels inside the foyer.
    for i,(a,b) in enumerate([(.612,1.409),(2.637,3.311)]):
        frame('foyer_panel '+str(i),None,-2.48,'Y',a,b,.236,2.063,BEAD)
        span('foyer_base '+str(i),None,(a-.12,-2.48,0),(b+.115,-2.461,.148),M.trim,.002)
    return root

def front_leaf():
    """Keep the existing front door footprint. Cut the arch and five lites."""
    y=-2.46
    root=handle('front_door · foyer',(2.025,y,0))
    w=.475
    # All rails have coordinates local to the centre of the door.
    def plank(label,a,b,z0,z1):
        return span(label,root,(a,-.020,z0),(b,.020,z1),M.door_white,.0016)
    plank('front_door',-w,w,.009,1.076)
    plank('door_mid rail',-w,w,1.189,1.297)
    plank('door_transom rail',-w,w,1.539,1.652)
    for i,(a,b) in enumerate([(-w,-.264),(-.151,.151),(.264,w)]):
        plank('door_lower stile '+str(i),a,b,1.076,1.189)
    for i,(a,b) in enumerate([(-w,-.264),(-.151,-.085),(.085,.151),(.264,w)]):
        plank('door_upper stile '+str(i),a,b,1.297,1.539)
    def window(a,b,z0,z1,tag):
        pane=span('door_lite '+tag,root,(a,-.005,z0),(b,.001,z1),M.glass,.0007)
        pane.visible_shadow=False
        frame('door_bead '+tag,root,.019,'Y',a-.014,b+.014,z0-.014,z1+.014,
              [(0,0),(0,.004),(.005,.008),(.009,.008),(.015,.003),(.015,-.011),(.011,-.011),(.011,0)])
    for s in (-1,1):
        a,b=sorted([s*.151,s*.264])
        window(a,b,1.076,1.189,'lower '+str(s))
        window(a,b,1.297,1.539,'side '+str(s))
    window(-.085,.085,1.297,1.539,'middle')
    arc=[(.264*cos(i*pi/40),1.690+.124*sin(i*pi/40)) for i in range(41)]
    # Extrude in XZ. Wide rail over the arch and two short shoulders.
    crown=[(-w,1.652),(-.264,1.652)]+list(reversed(arc))+[(.264,1.652),(w,1.652),(w,2.05),(-w,2.05)]
    prism('door_arch fanlight rail',root,crown,-.020,.020,M.door_white,.0017,rot=(pi/2,0,0))
    profile=[(-.264,1.652),(.264,1.652)]+arc
    glass=prism('door_arch transom',root,profile,-.001,.005,M.glass,.0008,rot=(pi/2,0,0))
    glass.visible_shadow=False
    tube('door_arch bead',root,[(x,.021,z) for x,z in profile],.007,M.trim,10,loop=True)
    # Short reveals and a shaded exterior beyond the actual glazing.
    for s in (-1,1):
        block('entry_door frame '+str(s),root,(s*.524,.002,1.032),(.087,.106,2.064),M.trim,.0028)
        block('entry_door stop '+str(s),root,(s*.487,.057,1.032),(.019,.012,2.064),M.trim,.002)
        block('entry_door jamb '+str(s),root,(s*.477,-.077,1.031),(.016,.127,2.062),M.trim,.0015)
    block('entry_door header',root,(0,.003,2.116),(1.169,.106,.110),M.trim,.0024)
    block('entry_door top stop',root,(0,.046,2.057),(1.015,.035,.021),M.trim,.002)
    block('entry_door sill',root,(0,.026,.006),(.951,.122,.012),M.inlay,.003)
    for j,z in enumerate([.22,1.03,1.861]):
        disk(f'door_barrel {j}',root,(-.474,.025,z),.006,.082,M.bronze)
    block('entry_door plate',root,(.398,.026,.992),(.067,.012,.095),M.knob,.003)
    disk('entry_door rose',root,(.398,.045,.992),.023,.037,M.hardware,(0,1,0))
    tube('entry_door handle',root,[(.398,.047,.992),(.398,.065,.992),
         (.394,.07,.992),(.384,.072,.992),(.311,.072,.992)],.0104,M.knob,16)
    disk('entry_door deadbolt',root,(.398,.032,1.116),.023,.024,M.steel,(0,1,0))
    block('foyer_daylight',root,(0,-.43,1.40),(1.94,.03,2.25),M.garden,0)
    return root

