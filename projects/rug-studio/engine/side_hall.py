"""The side opening immediately after the credenza, separate from hall_* at the
far kitchen wall. Photo 7 constrains the view but not dimensions or door swing.
"""
from math import pi, radians
import room
from room import M
import bpy
from joinery import handle, span, block, disk, lathe
from finishes import wood

WALL=3.945
NEAR,FAR=3.660,4.705
HIGH=2.075
RETURN=4.91
JAMB=.146
DOOR=(5.022,5.182,0)
LEAF=.852
SWING=12.

def add():
    x,xa,xb,z=WALL,NEAR,FAR,HIGH
    x1=x+JAMB
    cx=3.071
    root=handle('Side hall · cased opening',clear_m=[xb-xa,z],
                geometry='Estimated from the entrance. Door depth, hinge side and angle are conjectural.')
    def part(label,p0,p1,mat=None,r=.0009):
        return span('sidehall_'+label,root,p0,p1,mat or M.trim,r)
    # The dining wall terminates at a casing. Do not bridge this gap with any
    # skirting, trim, wall or cabinet. The perpendicular return shields the fridge.
    part('end of mural',(x,room.ALCOVE_Y[1],0),(x1,xa-.019,room.CEIL),M.wall,0)
    part('near skirting',(x-.017,room.ALCOVE_Y[1],0),(x,xa-.090,.148))
    part('head',(x,xa-.019,z+.019),(x1,xb+.019,room.CEIL),M.wall,0)
    part('kitchen pier',(x,xb+.019,0),(x1,RETURN+.116,room.CEIL),M.wall,0)
    part('return',(cx,RETURN,0),(x,RETURN+.116,room.CEIL),M.wall,.0025)
    part('kitchen enclosure',(room.ROOM_W,RETURN+.116,0),
         (room.ROOM_W+.14,room.KITCHEN_END,room.CEIL),M.wall,0)
    part('pier base',(x-.017,xb+.09,0),(x,RETURN,.148))
    part('base on return',(cx,RETURN-.015,0),(x-.017,RETURN,.148))
    part('cap on base',(cx,RETURN-.02,.14),(x-.017,RETURN,.159))
    part('end stile',(cx-.006,RETURN-.013,0),(cx+.083,RETURN,2.34))
    part('soffit trim',(cx,RETURN-.011,2.31),(x,RETURN,2.367))
    # Close the edge of the existing kitchen floor and ceiling behind the return.
    part('ceiling',(room.ROOM_W+.12,room.DINING_L,room.SOFFIT),
         (x1,RETURN+.116,room.SOFFIT+.064),M.ceiling,0)
    part('edge sill',(room.ROOM_W+.1,room.DINING_L-.18,-.02),
         (room.ALCOVE_X+.1,room.DINING_L+.18,0),M.floor_x,0)
    part('edge floor',(room.ROOM_W+.1,room.DINING_L+.18,-.02),
         (room.ALCOVE_X+.1,RETURN+.12,0),M.floor,0)
    # Inner boards of the cased passage plus stepped mouldings on both faces.
    part('near jamb',(x-.002,xa-.019,0),(x1+.002,xa,z))
    part('far jamb',(x-.002,xb,0),(x1+.002,xb+.019,z))
    part('soffit',(x-.002,xa-.019,z),(x1+.002,xb+.019,z+.019))
    for f,edge in [(-1,x),(1,x1)]:
        def face(label,y0,y1,z0,z1,p,q):
            left,right=sorted([edge+f*p,edge+f*q])
            return part(label+(' inside' if f==1 else ' room'),(left,y0,z0),(right,y1,z1))
        for t,y in [(-1,xa),(1,xb)]:
            tag='near' if t<0 else 'far'
            def band(a,b):return sorted((y+t*a,y+t*b))
            face(tag+' casing',*band(.004,.092),0,z+.005,0,.019)
            face(tag+' bead',*band(.004,.015),0,z+.005,.016,.024)
            face(tag+' shadow step',*band(.081,.093),0,z+.005,.019,.025)
            face(tag+' plinth',*band(.003,.099),0,.17,.018,.029)
        face('head casing',xa-.101,xb+.101,z+.005,z+.125,0,.020)
        face('header bead',xa-.104,xb+.104,z+.005,z+.017,.017,.027)
        face('header cap',xa-.11,xb+.11,z+.124,z+.137,0,.03)
    # Picture-frame moulding and the three distinct rockers visible at the turn.
    for j,(a,b,low,high,th,deep) in enumerate([
        (cx+.109,x-.124,.218,2.047,.018,.011),
        (cx+.127,x-.142,.236,2.029,.008,.017)]):
        for i,(l,r,bot,top) in enumerate([(a,b,low,low+th),(a,b,high-th,high),
             (a,a+th,low+th,high-th),(b-th,b,low+th,high-th)]):
            part(f'panel {j}.{i}',(l,RETURN-deep,bot),(r,RETURN,top),M.trim,.0023)
    block('sidehall_switch plate',root,(cx+.268,RETURN-.007,1.156),(.186,.014,.122),M.white_plastic,.005)
    for j in range(3):
        pc=cx+.222+j*.046
        block(f'sidehall_rocker bezel {j}',root,(pc,RETURN-.014,1.156),(.035,.004,.065),M.trim,.0015)
        block(f'sidehall_rocker {j}',root,(pc,RETURN-.018,1.156),(.027,.007,.056),M.white_plastic,.0016,
              rot=(.062 if j==0 else -.055,0,0))
        for k in (-1,1):disk(f'sidehall_face screw {j}.{k}',root,(pc,RETURN-.014,1.156+k*.042),.0023,.0017,M.steel,(0,-1,0),12)
    # A threshold flush with the wood floors and a short, enclosed return hall.
    end=5.835
    south=3.206
    north=5.202
    part('threshold',(x-.03,xa,.0001),(x1+.024,xb,.008),wood('Sill','Y',2,flat=True),.0028)
    part('floor',(room.ALCOVE_X+.1,south,-.02),(end,north,0),M.floor_x,0)
    part('ceiling beyond',(x1,south,2.539),(end+.1,north+.1,2.61),M.ceiling,0)
    part('near reveal',(x1,south,0),(end,south+.105,2.54),M.wall,0)
    part('end wall',(end,south,0),(end+.1,north+.1,2.54),M.wall,0)
    part('inner base short',(x1,south+.105,0),(end,south+.122,.144))
    part('inner base end',(end-.016,south+.122,0),(end,north,.144))
    part('return cheek',(x1-.087,RETURN+.114,0),(x1,north+.099,2.542),M.wall,0)
    part('near cheek',(x1-.096,south,0),(x1,room.ALCOVE_Y[1],2.54),M.wall,0)
    # Separate doorway across the visible return. Cut the wall and give the
    # ajar leaf a real opening behind it, including a floor and a light stop.
    l,r=DOOR[0]-LEAF-.009,DOOR[0]+.008
    part('inner wall L',(x1,north,0),(l,north+.099,2.54),M.wall,0)
    part('inner wall R',(r,north,0),(end,north+.099,2.54),M.wall,0)
    part('inner lintel',(l,north,2.058),(r,north+.099,2.54),M.wall,0)
    part('inner case L',(l-.064,north-.033,0),(l,north,2.063))
    part('inner case R',(r,north-.033,0),(r+.064,north,2.063))
    part('inner case head',(l-.071,north-.033,2.063),(r+.071,north,2.14))
    part('inner skirting',(r+.064,north-.014,0),(end-.017,north,.144))
    part('next room back',(l-.18,6.22,0),(r+.18,6.34,2.45),M.wall,0)
    part('next room floor',(l-.18,north,-.02),(r+.18,6.24,0),M.floor,0)
    part('next room ceiling',(l-.18,north+.099,2.35),(r+.18,6.24,2.45),M.ceiling,0)
    for ax in [l-.18,r+.12]:
        part('next room side',(ax,north+.099,0),(ax+.06,6.24,2.36),M.wall,0)
    door=handle('sidehall_door · estimated swing',DOOR,radians(SWING),parent=root,
                note='Rotate about local Z to change the estimated opening angle.',angle_estimate=SWING)
    def leaf(name,minx,maxx,minz,maxz,depth=.039,middle=0,radius=.0017):
        return block('sidehall_door '+name,door,((minx+maxx)/2,middle,(minz+maxz)/2),
                     (maxx-minx,depth,maxz-minz),M.door_white,radius)
    # The oblique photograph shows an upper light over three recessed panels.
    left,right=-LEAF+.105,-.105
    leaf('hinge stile',right,0,.012,2.047)
    leaf('lock stile',-LEAF,left,.012,2.047)
    z0=.175;space=.083;h=(1.16-z0-space*2)/3
    leaf('foot rail',left,right,.012,z0)
    for i in range(3):
        za=z0+i*(space+h);zb=za+h
        leaf('field '+str(i+1),left,right,za,zb,.011)
        for side in (-1,1):
            leaf(f'edge {side}.{i}',left+.014,right-.014,za+.014,zb-.014,.009,side*.007,.0036)
        if i<2:leaf(f'rail {i+1}',left,right,zb,zb+space)
    leaf('lock rail',left,right,1.16,1.273)
    leaf('head rail',left,right,1.829,2.047)
    leaf('bead lower',left,right,1.273,1.287,.023)
    leaf('bead upper',left,right,1.815,1.829,.023)
    leaf('bead left',left,left+.014,1.287,1.815,.023)
    leaf('bead right',right-.014,right,1.287,1.815,.023)
    pane=block('sidehall_door upper light',door,(-LEAF/2,0,1.551),
               (right-left-.028,.005,.528),M.frosted,.0006)
    pane.visible_shadow=False
    part('window glow',(l+.150,6.192,1.31),(r,6.217,1.98),M.garden,0)
    for j,z in enumerate([.245,1.03,1.816]):
        disk(f'sidehall_hinge {j}',door,(0,-.021,z),.006,.088,M.hardware)
    for s in (-1,1):
        tag='knob' if s<0 else 'knob inside'
        lathe('sidehall_'+tag,door,(-LEAF+.070,s*.019,1.008),
              [(0,.033),(.004,.033),(.008,.028),(.009,.015),(.020,.012),(.027,.016),
               (.035,.024),(.041,.029),(.055,.029),(.062,.024),(.067,.012),(.068,.004)],
               M.knob,(0,s,0),32)
    # A small secondary source is confined to the new hall.
    light=bpy.data.lights.new('side passage','AREA')
    light.shape='RECTANGLE';light.size=.84;light.size_y=.58;light.energy=16
    light.color=(.92,.96,1.0)
    lamp=room._link(bpy.data.objects.new('side_passage_fill',light))
    lamp.location=(4.741,4.115,2.476)
    lamp.visible_camera=False;lamp.visible_glossy=False
    return root

def background_gate():
    """The gated opening by the round mirror is beyond the refrigerator."""
    y=room.KITCHEN_END+.028
    root=handle('Kitchen passage · gate')
    for i in range(10):
        disk(f'hall_gate spindle {i}',root,(2.133+.0758*i,y,.351),.0056,.662,M.white_plastic,n=12)
    for z in [.028,.685]:
        block('hall_gate rail',root,(2.475,y,z),(.723,.019,.023),M.white_plastic,.004)
    for x in (2.118,2.831):
        block('hall_gate stile',root,(x,y,.351),(.021,.023,.692),M.white_plastic,.004)
    block('hall_gate latch',root,(2.644,y-.007,.686),(.100,.038,.053),M.trim,.009)
    block('hall_gate catch',root,(2.644,y-.029,.686),(.068,.011,.025),M.bronze,.004)

