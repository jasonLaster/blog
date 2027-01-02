"""Small mesh tools for the furniture. All distances are in metres.

Pieces are always ordinary editable meshes, with local axes for the finish.
A hierarchy of empties supplies handles without hiding geometry from the baker.
"""
from math import pi, cos, sin, atan2, sqrt, copysign, tau
from mathutils import Vector, Quaternion
import bpy, bmesh
import room

def handle(name, location=(0,0,0), angle=0, parent=None, **notes):
    o=room._link(bpy.data.objects.new(name,None))
    o.parent=parent
    o.empty_display_type='PLAIN_AXES'
    o.empty_display_size=.095
    o.location=location
    o.rotation_euler.z=angle
    for k,v in notes.items(): o[k]=v
    return o

def finish(o,edge=0,segments=3,angle=.51,smooth=False):
    if smooth:
        for f in o.data.polygons:f.use_smooth=True
    if edge:
        b=o.modifiers.new('Eased edge','BEVEL')
        b.width=edge
        b.segments=segments
        b.limit_method='ANGLE'
        b.angle_limit=angle
        b.harden_normals=True
        b.loop_slide=True
        b.use_clamp_overlap=True
        if not smooth:
            w=o.modifiers.new('Flat faces','WEIGHTED_NORMAL')
            w.keep_sharp=True
            w.weight=50
    return o

def mesh(name,parent,verts,faces,mat,edge=0,at=(0,0,0),rot=None,smooth=False,
         recalc=False,segments=3,angle=.51,indices=None):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    for m in mat if isinstance(mat,(list,tuple)) else [mat]:
        data.materials.append(m)
    if indices is not None:
        assert len(indices)==len(faces)
        data.polygons.foreach_set('material_index',indices)
    if recalc:
        bm=bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
    data.update()
    obj=room._link(bpy.data.objects.new(name,data))
    obj.parent=parent
    obj.location=at
    if rot is not None: obj.rotation_euler=rot
    return finish(obj,edge,segments,angle,smooth)

def block(name,parent,at,dim,mat,edge=.0015,rot=None,segments=3):
    assert min(dim)>0,(name,dim)
    o=room.cbox(name,(0,0,0),dim,mat)
    o.parent=parent
    o.location=at
    if rot is not None:o.rotation_euler=rot
    return finish(o,edge,segments)

def span(name,parent,a,b,mat,edge=.0015,**kwargs):
    a,b=Vector(a),Vector(b)
    return block(name,parent,(a+b)*.5,b-a,mat,edge,**kwargs)

def ringfaces(n,count,closed=True):
    faces=[]
    for j in range(count-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    if closed:
        faces+=[tuple(range(n-1,-1,-1)),tuple(range((count-1)*n,count*n))]
    return faces

def loft(name,parent,rings,mat,edge=0,**kwargs):
    """Section loops, counter-clockwise looking toward the first station."""
    n=len(rings[0])
    assert all(len(r)==n for r in rings)
    verts=[tuple(p) for row in rings for p in row]
    return mesh(name,parent,verts,ringfaces(n,len(rings)),mat,edge,**kwargs)

def rect(x,y,w,d,z):
    return [(x+u*w/2,y+v*d/2,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]

def post(name,parent,sections,mat,edge=.003,at=(0,0,0),rot=None,**kwargs):
    return loft(name,parent,[rect(*s) for s in sections],mat,edge,at=at,rot=rot,**kwargs)

def bar(name,parent,a,b,w,d,mat,edge=.002,end=None):
    """Local Z runs along the length. End sections are perpendicular to it."""
    a,b=Vector(a),Vector(b)
    v=b-a
    e=end or (w,d)
    return post(name,parent,[(0,0,w,d,-v.length/2),(0,0,*e,v.length/2)],mat,
                edge,at=(a+b)*.5,rot=v.to_track_quat('Z','Y').to_euler())

def lathe(name,parent,at,profile,mat,normal=(0,0,1),n=28,edge=0):
    rings=[[(r*cos(i*tau/n),r*sin(i*tau/n),z) for i in range(n)] for z,r in profile]
    o=loft(name,parent,rings,mat,edge,at=at,rot=Vector(normal).to_track_quat('Z','Y').to_euler())
    for f in list(o.data.polygons)[:-2]:f.use_smooth=True
    return o

def disk(name,parent,at,r,h,mat,normal=(0,0,1),n=24,edge=.00045):
    return lathe(name,parent,at,[(-h/2,r),(h/2,r)],mat,normal,n,edge)

def prism(name,parent,points,z0,z1,mat,edge=0,**kwargs):
    return loft(name,parent,[[(x,y,z) for x,y in points] for z in [z0,z1]],
                mat,edge,recalc=True,**kwargs)

def rounded(w,d,r,n=6):
    """A rounded rectangle with true corner radii, in the XY plane."""
    p=[]
    for j,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(n+1):
            a=(j+i/n)*pi/2
            p.append((u*(w/2-r)+r*cos(a),v*(d/2-r)+r*sin(a)))
    return p

def tube(name,parent,path,r,mat,n=8,loop=False,at=(0,0,0),rot=None):
    """Small swept cord. Parallel transport keeps the sections continuous."""
    p=[Vector(v) for v in path]
    y=Vector((0,0,1))
    rings=[]
    for i,center in enumerate(p):
        k=(i+1)%len(p) if loop else min(i+1,len(p)-1)
        j=i-1 if loop else max(i-1,0)
        t=(p[k]-p[j]).normalized()
        if abs(t.dot(y))>.995:y=Vector((1,0,0))
        x=y.cross(t).normalized()
        y=t.cross(x).normalized()
        radius=r[i] if isinstance(r,(tuple,list)) else r
        rings.append([center+radius*(x*cos(a*tau/n)+y*sin(a*tau/n)) for a in range(n)])
    faces=ringfaces(n,len(p),not loop)
    if loop:
        base=(len(p)-1)*n
        faces.extend((base+i,base+(i+1)%n,(i+1)%n,i) for i in range(n))
    return mesh(name,parent,[v for row in rings for v in row],faces,mat,at=at,rot=rot,smooth=True)

def linked(source,name,parent,at=None,rot=None):
    o=room._link(source.copy())
    o.name=name
    o.parent=parent
    if at is not None:o.location=at
    if rot is not None:o.rotation_euler=rot
    return o

def signed_power(t,p):
    return copysign(abs(t)**p,t)

def soft_rect(a,w,d,p):
    return .5*w*signed_power(cos(a),p), .5*d*signed_power(sin(a),p)

