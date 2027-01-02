"""Midnight blue cabinet, pierced screens and the shallow entry console."""
from math import pi, sin, cos, tau
from random import Random
from mathutils import Vector
from joinery import (mesh, handle, block, lathe, post, disk, tube, linked,
                     loft, prism, rounded, ringfaces)
from finishes import wood
import room
from room import M

def perforated(name,root,w,h,center):
    """A pressed panel with octagonal openings. Front and back, real hole walls.

    Grid intersections are shared. The shallow crown gives the lacquer a grazing
    highlight rather than relying on a printed dot pattern or an opacity map.
    """
    nx,nz=26,40
    dx,dz=w/nx,h/nz
    verts=[];faces=[]
    def corner(i,k):return k*(nx+1)+i
    for k in range(nz+1):
        for i in range(nx+1):
            verts.append(((i-.5*nx)*dx,0,(k-.5*nz)*dz))
    for k in range(nz):
        for i in range(nx):
            x=(i+.5-.5*nx)*dx
            z=(k+.5-.5*nz)*dz
            j=len(verts)
            for q in range(8):
                a=q*pi/4+9*pi/8
                verts.append((x+.343*dx*cos(a),.00076,z+.343*dz*sin(a)))
            frame=(corner(i,k),corner(i+1,k),corner(i+1,k+1),corner(i,k+1))
            for a in range(4):
                b=(a+1)%4
                faces.append((frame[a],frame[b],j+2*a+1,j+2*a))
                faces.append((frame[b],j+2*b,j+2*a+1))
    obj=mesh(name,root,verts,faces,M.iron,at=center)
    solid=obj.modifiers.new('Punched sheet · 1.4 mm','SOLIDIFY')
    solid.thickness=.0014
    solid.offset=-1
    obj['holes']=nx*nz
    obj['grid']=[nx,nz]
    return obj

def build():
    root=handle('Credenza · move',(3.747,2.056,0),-pi/2,estimate_m=[1.83,.414,.824])
    w,d=1.824,.408
    edge=w/2
    top=.824
    toe=.123
    box_top=.800
    # Independent case sides, back, dividers and shelves behind the mesh.
    block('sb_body top',root,(0,0,.79),(w,d,.02),M.buffet,.002)
    block('sb_body bottom',root,(0,0,toe+.009),(w,d,.018),M.buffet,.002)
    block('sb_body back',root,(0,.195,.461), (w-.04,.018,.64),M.inside,.001)
    block('sb_top',root,(0,-.001,top-.012), (w+.006,d+.006,.024),
          wood('Buffet','X',2,flat=True),.003)
    for s in (-1,1):
        block('sb_body end '+str(s),root,(s*(edge-.0095),0,.4605),(.019,d,.639),M.buffet,.00165)
        block('sb_body shelf '+str(s),root,(s*.451,.002,.45),(.877,.356,.016),M.inside,.001)
        # Four inset shelf pins bridge the clearance at the divider and end.
        for q in (-1,1):
            for sx in [.016,.888]:
                disk('sb_body shelf support',root,(s*sx,q*.133,.438),.0043,.019,
                     M.hardware,(1,0,0),14,.00035)
            x,y=s*(edge-.036),q*(d/2-.034)
            block('sb_leg '+str((s,q)),root,(x,y,toe/2),(.023,.023,toe),M.buffet,.0025)
            block('sb_leg plate '+str((s,q)),root,(x,y,toe-.004),(.051,.044,.008),M.knob,.001)
    block('sb_body divider',root,(0,.009,.4605),(.023,.389,.639),M.buffet,.0024)
    pitch=(w-.046)/4
    width=pitch-.005
    height=.628
    rail=.015
    field=None
    for i in range(4):
        s=1 if i%2==0 else -1
        dx=(i-1.5)*pitch
        leaf=handle(f'sb_door {i+1} · hinge',(dx-s*width/2,-.197,.4605),parent=root)
        leaf['open_about_local_Z_degrees']=-s*84
        # Inset hinge plates on the stationary cabinet and little vertical pins
        # on the pivot. The paired pulls have working clearance at the seam.
        for j,hz in enumerate([-.217,.217]):
            plate_x=dx-s*width/2
            block(f'sb_body hinge {i+1}.{j}',root,(plate_x,-.180,.4605+hz),
                  (.018,.036,.037),M.hardware,.0016)
            disk(f'sb_door {i+1} hinge pin {j}',leaf,(0,0,hz),
                 .0048,.042,M.bronze,n=16)
        for q in (-1,1):
            block(f'sb_door {i+1} stile {q}',leaf,(s*width*.5+q*(width-rail)/2,0,0),
                  (rail,.019,height),M.bronze,.00125)
            block(f'sb_door {i+1} rail {q}',leaf,(s*width*.5,0,q*(height-rail)/2),
                  (width-2*rail,.019,rail),M.bronze,.00125)
        at=(s*width*.5,-.0042,0)
        if field is None:
            field=perforated('sb_cane1 · pierced panel',leaf,width-rail*2+.002,height-rail*2+.002,at)
        else:linked(field,f'sb_cane{i+1} · pierced panel',leaf,at=at)
        # The visible pair of small black pulls sits high at the first seam.
        if i<2:
            pt=(s*(width-.0168),-.009,.204)
            lathe(f'sb_pull{i+1}',leaf,pt,
                  [(0,.013),(.003,.015),(.006,.009),(.015,.008),(.018,.016),(.024,.017),
                   (.026,.016),(.027,.011)],M.knob,(0,-1,0),24)
    return root

def mirror():
    # A horizontal capsule, set in a narrow brown-black frame. Keep the
    # reflecting surface at x=3.935 as in the studio's stencil pass.
    def contour(r,x):
        return [(x,sg*.226+r*cos(t),r*sin(t)) for sg in (1,-1)
                for t in [(i/48-.5)*pi+(0 if sg==1 else pi) for i in range(49)]]
    # This contour traverses the right half from bottom to top, then the left.
    center=(3.935,1.82,1.6)
    glass=loft('mirror_glass',None,[contour(.283,0),contour(.283,.006)],
               M.mirror,.0004,at=center,segments=2)
    glass['capsule_half_run_m']=.226
    glass['capsule_radius_m']=.283
    bronze=room.principled('Mirror · umber lacquer',(.060,.034,.019),rough=.30,metal=.72)
    rings=[contour(r,x) for x,r in [(-.035,.29),(.041,.29),(.041,.2825),(-.035,.2825)]]
    n=len(rings[0])
    faces=ringfaces(n,4,False)
    faces.extend((3*n+i,3*n+(i+1)%n,(i+1)%n,i) for i in range(n))
    mesh('mirror_frame',None,[v for row in rings for v in row],faces,bronze,.0015,
         at=center,recalc=True,segments=3)

def console():
    """Open oak box on four very slim legs by the foyer. No photo insert."""
    root=handle('Entry console · move',(3.342,.137,0),pi,estimate_m=[.659,.185,.767])
    w,d,t=.659,.185,.021
    b,h=.503,.767
    for i,z in enumerate([b+t/2,h-t/2]):
        block(f'pic_shelf_board {i}',root,(0,0,z),(w,d,t),wood('Buffet','X',4+i,flat=True),.0018)
    for s in (-1,1):
        block(f'pic_shelf_end {s}',root,(s*(w-t)/2,0,(h+b)/2),(t,d,h-b-2*t),
              wood('Buffet','Z',1+s),.0018)
        for v in (-1,1):
            post(f'pic_shelf_leg {s}.{v}',root,[(s*.006,v*.004,.018,.018,0),
                 (0,0,.038,.034,b)],wood('Buffet','Z',2+s),.002,
                 at=(s*(w*.5-.041),v*.057,0))
    return root

def plant():
    """A single permanent plant by the casing. No prints or personal items."""
    root=handle('Credenza plant · move',(3.739,2.617,.824))
    rng=Random(278)
    pot=room.principled('Porcelain · warm white',(.726,.69,.622),rough=.44,coat=.12)
    clay=room.principled('Potting soil',(.018,.009,.005),rough=.89)
    leaves=[room.principled(f'Foliage {i}',col,rough=.43,sheen=.10,spec=.33) for i,col in enumerate([
        (.021,.093,.012),(.029,.139,.025),(.051,.17,.028),(.022,.115,.038)])]
    lathe('sb_pot',root,(0,0,0),[(0,.061),(.006,.070),(.023,.08),(.053,.084),
        (.151,.092),(.159,.091),(.160,.084),(.146,.082),(.122,.080)],pot,n=48)
    disk('sb_compost',root,(0,0,.138),.081,.008,clay,n=36)
    for i in range(22):
        a=i*2.4
        reach=rng.uniform(.185,.37)
        lift=rng.uniform(.117,.27)
        drop=rng.uniform(.07,.236)
        if i%5==0:
            reach*=.57;lift+=.115;drop*=-.32
        f=Vector((cos(a),sin(a)*1.16,0))
        # Bound leaf depth against the mirrored wall.
        if f.x>0:f.x*=.546
        cross=Vector((-sin(a),cos(a),0))
        xyz=lambda u:f*(reach*u)+Vector((0,0,.14+lift*(1-(1-u)**2)-drop*u**3))
        tube(f'sb_stem{i}',root,[xyz(j/20) for j in range(10)],.00195,leaves[1],6)
        w=rng.uniform(.028,.05)
        twist=rng.uniform(-.7,.7)
        verts=[];faces=[]
        for j in range(15):
            t=j/14
            v=xyz(.386+t*.614)
            half=w*(.006+sin(t*pi)**.81)*(1.34-.67*t)
            for k,q in enumerate([-1,-.75,-.39,0,.39,.75,1]):
                p=v+cross*(q*half)+Vector((0,0,half*(twist*q-.25*abs(q)+.041*q*q*sin(t*34))))
                verts.append(p)
                if j and k:
                    idx=len(verts)-1
                    faces.append((idx-8,idx-1,idx,idx-7))
        mesh(f'sb_leaf{i}',root,verts,faces,leaves[i%4],smooth=True)
    return root
