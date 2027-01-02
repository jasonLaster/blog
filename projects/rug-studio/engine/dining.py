"""One oak table and one linked dining chair design. Local chair +Y faces in."""
from math import pi, sin, cos, sqrt, asin, atan2, tau
import bpy
from mathutils import Vector
import room
from room import M
from finishes import wood
from joinery import (handle, mesh, rect, loft, block, post, disk, prism, lathe,
                     bar, finish, linked, ringfaces, soft_rect, tube)

def tabletop(root):
    # Full thickness includes the tucked-in lower shoulder. 28 mm shows at the edge.
    # A single connected mesh keeps the glued board boundaries flush.
    w,l,h=room.TABLE_W,room.TABLE_L,room.TABLE_H
    cuts=[-.50,-.402,-.273,-.137,-.002,.128,.241,.39,.50]
    mats=[wood('Table','Y',i+1,(a+b)*w/2,True) for i,(a,b) in enumerate(zip(cuts,cuts[1:]))]
    # Successive sections follow the lower face, back, top and front.
    profile=[(-l/2+.0052,h-.04),(l/2-.0052,h-.04),(l/2,h-.028),
             (l/2,h),(-l/2,h),(-l/2,h-.028)]
    verts=[]
    for c in cuts:
        for i,(y,z) in enumerate(profile):
            x=c*w
            if abs(c)==.5 and i<2:x-=.0052*(1 if c>0 else -1)
            verts.append((x,y,z-h+.02))
    faces=ringfaces(len(profile),len(cuts))
    ids=[i for i in range(len(mats)) for j in profile]+[0,len(mats)-1]
    top=mesh('table_top',root,verts,faces,mats,.00245,at=(0,0,h-.02),segments=4,
             angle=.29,indices=ids)
    top['construction']='Eight edge-glued oak boards. Select a material slot to edit one board.'
    top['visible_edge_mm']=28

def table():
    root=handle('Table · move',(*room.TABLE_C,0),footprint_m=[room.TABLE_W,room.TABLE_L],
                height_m=room.TABLE_H,source='Photo estimate, 5 × 8 ft rug')
    tabletop(root)
    hw,hl=room.TABLE_W/2,room.TABLE_L/2
    # Taper to the floor, then roll into both rails under the same quarter round.
    w,h,r=.079,.675,.049
    reach=w+r
    outer_x=hw-.0045
    outer_y=hl-.0045
    for i,(u,v) in enumerate([(-1,-1),(1,-1),(-1,1),(1,1)]):
        dx,dy=u*outer_x,v*outer_y
        strikes=[(.006,.035,.015),(.035,.036,.014),(.315,.055,.006),(h-r,w,0)]
        for j in range(1,13):
            t=j*pi/24
            strikes.append((h-r+r*sin(t),w+r*(1-cos(t)),0.))
        strikes.append((.720,reach,0.))
        rings=[]
        for z,width,inset in strikes:
            rings.append(rect(-u*(width/2+inset),-v*(width/2+inset),width,width,z))
        leg=loft(f'table_leg_{i+1} · radiused haunch',root,rings,wood('Table','Z',i+1),.0024,
                 at=(dx,dy,0),segments=4,angle=.4)
        leg['radius_mm']=49
        # Shade only the small haunch facets as a continuous curve.
        for f in list(leg.data.polygons)[2*4:15*4]:f.use_smooth=True
        disk(f'table_glide_{i+1}',root,(dx-u*.0325,dy-v*.0325,.0035),.013,.007,M.hardware)
    for n,sg in enumerate([-1,1]):
        # Flat rail ends butt into the vertical grain at the top of the legs.
        block(f'apron_end_{n+1}',root,(0,sg*(outer_y-.0175),.6975),
              (2*(outer_x-reach),.035,.045),wood('Table','X',n+2),.00145)
        block(f'apron_long_{n+1}',root,(sg*(outer_x-.0175),0,.6975),
              (.035,2*(outer_y-reach),.045),wood('Table','Y',6+n),.00145)
    for i,y in enumerate([-.43,.43]):
        block(f'table_batten_{i+1}',root,(0,y,.705),(2*outer_x-.07,.060,.030),wood('Table','X',5),.002)
    return root

# The crest is swept about a vertical cylinder. Its tips, section, rake and
# lift are independent so the back curves in both plan and front elevation.
BOW=.311
SINE=.174/BOW
THETA=asin(SINE)
def back_y(x):
    return -.294+BOW-sqrt(max(0,BOW**2-x*x))

def crest(root):
    rings=[]
    # Rounded inner and outer edges, slightly thicker below the top lip.
    section=[(-.003,-1),(.003,-1),(.007,-.968),(.0097,-.90),(.0106,-.67),
             (.0108,0),(.0104,.72),(.0095,.91),(.007,.968),(.003,1),
             (-.003,1),(-.007,.965),(-.0094,.91),(-.0106,.70),(-.0107,0),
             (-.0106,-.7),(-.0094,-.91),(-.007,-.97)]
    for k in range(53):
        u=sin(pi*(k-26)/52)*.99994
        x=.236*u
        y=back_y(x)
        c=sqrt(1-(x/BOW)**2)
        lift=.015*u*u
        height=.063*(1-.105*u*u)*sqrt(1-abs(u)**8)
        ring=[]
        for side,up in section:
            t=side*min(1,.15+sqrt(1-abs(u)**28))
            z=lift+height*up
            ring.append((x-x/BOW*t,y+c*t-.255*z,z))
        rings.append(ring)
    ob=loft('chair0_crest · curved oak',root,rings,wood('Chair','X',2,-.068,bent=True),at=(0,0,.718),smooth=True)
    ob['span_mm']=472
    return ob

def cushion(root):
    # Low crown and eased underside. A narrower back clears the rising posts.
    steps=[(.16,-.030),(.45,-.031),(.68,-.030),(.83,-.027),(.93,-.022),
           (.977,-.015),(.995,-.008),(1,.001),(.995,.010),(.977,.019),
           (.942,.026),(.865,.033),(.74,.037),(.57,.038),(.34,.036),(.14,.034)]
    n=64
    rings=[]
    for scale,h in steps:
        ring=[]
        for j in range(n):
            x,y=soft_rect(j*tau/n,.454,.419,.745)
            x*=scale*(1+.062*y/.21)
            y*=scale
            z=h+.008*(x/.227)**2-.011*(y/.21)**4+.003*y/.21
            ring.append((x,y,z))
        rings.append(ring)
    o=loft('chair0_seat · heather grey',root,rings,M.seat,at=(0,.023,.433),smooth=True)
    o['cover']='Warm grey woven upholstery, shaped lip and shallow seat well'
    return o

def countersinks(obj,centers):
    """Cut paired counterbores before rounding the outside of each back post."""
    verts=[];faces=[]
    for x,y,z in centers:
        first=len(verts)
        rings=[(-.017,.00765),(-.0001,.00765),(.0019,.006),(.009,.006)]
        for dt,r in rings:
            for k in range(20):
                a=k*tau/20
                verts.append((x+r*cos(a),y+dt,z-r*sin(a)))
        faces.extend(tuple(first+i for i in f) for f in ringfaces(20,len(rings)))
    tool=mesh('_temporary drill',obj.parent,verts,faces,M.hole,at=obj.location,rot=obj.rotation_euler)
    mod=obj.modifiers.new('Counterbores','BOOLEAN')
    mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=tool
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    new=bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    obj.modifiers.clear()
    old=obj.data
    obj.data=new
    bpy.data.meshes.remove(old)
    new.name=obj.name
    old=tool.data
    bpy.data.objects.remove(tool,do_unlink=True)
    bpy.data.meshes.remove(old)
    assert len(obj.data.vertices)>85,'Counterbore did not cut'
    return obj

def upright(root,s):
    # Build the upright in its own tangent plane so the two bored sockets
    # land on the exposed face. The knee and back rake are continuous.
    label='L' if s<0 else 'R'
    a=s*THETA
    co,si=cos(a),sin(a)
    x0=s*(.174+.027*SINE)
    y0=back_y(.174)-.027*co
    rings=[]
    for z,x,y,w,d in [
        (.001,.183,-.231,.022,.026),(.034,.180,-.226,.0228,.0265),
        (.318,.146,-.199,.024,.037),(.366,.140,-.195,.025,.041),
        (.390,.138,-.194,.026,.042),(.409,.138,-.194,.026,.042),
        (.428,.140,-.196,.026,.042),(.452,.144,-.201,.026,.041)]:
        dx=s*x-x0;dy=y-y0
        rings.append(rect(dx*co+dy*si,-dx*si+dy*co,w,d,z))
    def section(z):
        return ((-.255*(z-.718))*si,(-.255*(z-.718))*co)
    for z,w,d,shift in [(.674,.027,.035,0),(.740,.027,.035,0),
                         (.748,.026,.033,.001),(.755,.024,.028,.003),(.760,.021,.021,.006),
                         (.763,.017,.012,.010),(.764,.012,.006,.013)]:
        x,y=section(z)
        rings.append(rect(x,y+shift,w,d,z))
    post=loft(f'chair0_back leg {label}',root,rings,wood('Chair','Z',3 if s<0 else 4,flow=(.014*s,.033,-.034*s,.145,.399,-.01*s,-.285)),
              at=(x0,y0,0),rot=(0,0,a))
    bores=[]
    for i,z in enumerate([.698,.728]):
        x,y=section(z)
        y-=.0175
        bores.append((x,y,z))
        pt=(x0+x*co-(y+.0069)*si,y0+x*si+(y+.0069)*co,z)
        disk(f'chair0_bolt {label}{i+1}',root,pt,.00545,.0028,M.hardware,(si,-co,0),20,.00048)
        pos=Vector(pt)+Vector((si,-co,0))*.00147
        disk(f'chair0_socket {label}{i+1}',root,pos,.00235,.0003,M.hole,(si,-co,0),6,0)
    countersinks(post,bores)
    finish(post,.00275,4,angle=.5)
    # A small dowel is visible at the meeting of the two rails.
    disk(f'chair0_dowel {label}',root,(s*.151,-.209,.384),.00325,.0037,
         M.thread,(s*.59,-.81,0),16,.0003)

def one_chair(root):
    crest(root)
    cushion(root)
    for s in (-1,1):
        side='L' if s<0 else 'R'
        upright(root,s)
        # Thin felt pads meet the floor, including the two legs outside
        # the edge of the current rug. The same mesh is used on all six chairs.
        fx=s*(.138+cos(.18)*.031+sin(.18)*.029)
        fy=.137-sin(.18)*.031+cos(.18)*.029
        disk(f'chair0_front glide {side}',root,(fx,fy,.00081),.0094,.00162,M.thread,n=20,edge=.00028)
        disk(f'chair0_back glide {side}',root,(s*.183,-.231,.00081),.0087,.00162,M.thread,n=20,edge=.00028)
        post(f'chair0_front leg {side}',root,
             [(s*.031,.029,.025,.027,.001),(s*.027,.026,.026,.028,.045),
              (0,0,.038,.04,.374),(0,0,.041,.043,.408)],
             wood('Chair','Z',5 if s>0 else 2,flow=(s*.031,.029,-s*.082,-.078)),.004,at=(s*.138,.137,0),rot=(0,0,-s*.18))
        # Diagonal halves meet at a compact saddle beneath the seat.
        for end,x,y in [('rear',.137,-.19),('front',.138,.138)]:
            p=Vector((s*x,y,.379))
            q=Vector((0,-.014,.384))
            mid=(p+q)/2
            length=(p-q).length
            ang=atan2(q.y-p.y,q.x-p.x)
            block('chair0_rail '+end+' '+side,root,mid,(length,.030,.049),
                  wood('Chair','X',1 if s>0 else 4),.003,(0,-.022,ang))
            if end=='rear':
                normal=Vector((-sin(ang),cos(ang),0))*s
                # Outward is toward the camera behind the chair.
                if normal.y>0:normal=-normal
                for j,z in enumerate([.370,.390]):
                    pt=p.lerp(q,.269)+normal*.015
                    pt.z=z
                    disk(f'chair0_rail bolt {side}{j}',root,pt,.00425,.0017,
                         M.hardware,normal,16,.0004)
        block(f'chair0_bearer {side}',root,(s*.099,.005,.404),(.037,.265,.018),
              wood('Chair','Y',2),.0025)
    block('chair0_saddle',root,(0,-.014,.385),(.068,.063,.05),wood('Chair','Y',3),.003)

def chairs():
    cx,cy=room.TABLE_C
    # The last two chairs are on the short ends. Small offsets follow the photos.
    # The end feet just overhang the 5 × 8 rug. All six rest on a larger rug.
    x=room.TABLE_W/2+.044
    y=room.TABLE_L/2+.108
    spots=[(-x,-.397,-pi/2-.035),(-x,.401,-pi/2+.032),
           (x,-.403,pi/2+.031),(x,.398,pi/2-.037),
           (-.031,-y,-.054),(.035,y+.022,pi+.046)]
    for i,(dx,dy,a) in enumerate(spots):
        root=handle('chair'+str(i), (cx+dx,cy+dy,0),a,
                    model='Oak dining chair · six linked sets of parts',position=i+1)
        if i==0:
            one_chair(root)
            originals=list(root.children)
        else:
            for part in originals:
                linked(part,part.name.replace('chair0',f'chair{i}',1),root)
