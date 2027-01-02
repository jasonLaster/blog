"""An original ink wash and drawn brass filaments, in metres on the alcove.
No photographs, raster art or external fonts are used.
"""
from math import sin, cos, pi
import room
from room import M
from finishes import Surface
from joinery import mesh,block

def wash(name):
    s=Surface(name,(.769,.690,.636),.685,spec=.25)
    xyz=s.node('SeparateXYZ',-2070,360)
    s.put(xyz.inputs[0],s.coords)
    # One larger diagonal sweep with narrow translucent channels at its edge.
    d=s.math('SUBTRACT',xyz.outputs['Y'],xyz.outputs['Z'],-1880,350)
    drift=s.math('MULTIPLY_ADD',d,.236,-1620,340,.44)
    broad=s.noise(s.coords,1.24,3.05,-2060,-24,'Wash')
    middle=s.noise(s.coords,3.26,4.08,-1820,-186,'Pigment')
    small=s.noise(s.coords,11.3,5.75,-1520,-315,'Feather')
    fibres=s.noise(s.coords,423,2,-1310,-611,'Cotton paper').outputs[0]
    band=drift
    for idx,(node,amp) in enumerate([(broad,.48),(middle,.099),(small,.019)]):
        term=s.math('SUBTRACT',node.outputs[0],.5,-1480+idx*233,72-idx*165)
        band=s.math('MULTIPLY_ADD',term,amp,-1260+idx*229,424-idx*75,band)
    steps=[(.015,(.781,.756,.707)),(.91,(.879,.723,.698)),
           (.291,(.844,.801,.748)),(.312,(.814,.749,.700)),(.32,(.704,.584,.521)),
           (.331,(.807,.734,.681)),(.384,(.806,.773,.739)),(.416,(.75,.69,.654)),
           (.421,(.569,.488,.460)),(.425,(.699,.624,.574)),(.456,(.742,.676,.623)),
           (.469,(.75,.620,.51)),(.476,(.675,.604,.578)),(.503,(.724,.642,.623)),
           (.527,(.632,.570,.571)),(.531,(.456,.398,.402)),(.534,(.562,.479,.467)),
           (.54,(.756,.628,.604)),(.561,(.851,.688,.657)),(.58,(.878,.732,.697)),
           (.612,(.857,.693,.664)),(.621,(.752,.492,.477)),(.623,(.634,.442,.416)),
           (.632,(.776,.581,.552)),(.653,(.824,.647,.616)),(.772,(.857,.747,.702))]
    pigments=s.ramp(band,steps,-305,383,'Mineral pigment, blush and smoke')
    # A very subtle paper tooth across all colours.
    fine=s.math('MULTIPLY_ADD',fibres,.163,-327,-220,.915)
    result=s.vector('MULTIPLY',pigments,fine,221,184)
    s.put(s.bs.inputs['Base Color'],result)
    s.relief(fibres,.13,.00012)
    return s.mat

def outline():
    """Clipped lobes made from families of cubic curves with shared roots."""
    x=room.ALCOVE_X-.00236
    low,high=room.ALCOVE_Y
    metal=room.principled('Mural · muted gold ink',(.428,.263,.128),rough=.43,metal=.46)
    # Coordinates run left to right when standing in front of the console.
    width=high-low
    verts=[];faces=[]
    def trace(points,stroke):
        old=None
        for j,(u,v) in enumerate(points):
            if u<.004 or u>width-.004 or v<.121 or v>2.419:
                old=None
                continue
            p,q=points[max(0,j-1)],points[min(len(points)-1,j+1)]
            du,dv=q[0]-p[0],q[1]-p[1]
            d=.5*stroke/max(.00001,(du*du+dv*dv)**.5)
            y=high-u
            ix=len(verts)
            verts.extend([(x,y+dv*d,v+du*d),(x,y-dv*d,v-du*d)])
            if old is not None:faces.append((old,old+1,ix+1,ix))
            old=ix
    def scallop(a,b,n0,n1,depth,count,skew=.2,stroke=.00385):
        u,v=a
        x1,y1=b
        du=x1-u;dv=y1-v
        length=(du**2+dv**2)**.5
        ny,nz=-dv/length,du/length
        for i in range(count):
            t=i/(count-1)
            h=depth*(t+.08*sin(t*pi))
            start=(n0-.21*t)*length
            end=(n1+.22*t)*length
            # The displaced tangents create a family of overlapping petal edges.
            c1=(u+du/length*start+ny*h*(.41-skew),v+dv/length*start+nz*h*(.41-skew))
            c2=(u+du/length*end+ny*h*(1.55+skew),v+dv/length*end+nz*h*(1.55+skew))
            pts=[]
            for j in range(49):
                f=j/48;g=1-f
                pts.append(tuple(g**3*a[k]+3*g*g*f*c1[k]+3*g*f*f*c2[k]+f**3*b[k] for k in range(2)))
            trace(pts,stroke*(.92+.08*cos(2.774*i)))
    # Upper sweep over the mirror and the pair of large fans by the entrance.
    scallop((1.103,2.556),(1.97,2.326),.4,.90,-.505,18,-.09)
    scallop((1.103,2.556),(1.97,2.326),.5,.73,.257,12)
    scallop((1.967,2.323),(2.455,1.535),.18,1.19,-.53,22,.04)
    scallop((1.967,2.323),(2.455,1.535),.16,.91,.319,14,-.12)
    scallop((2.455,1.535),(3.246,2.311),.26,.95,-.515,22,.018)
    scallop((2.455,1.535),(3.246,2.311),.28,.90,.392,18,-.108)
    scallop((2.675,2.04),(3.341,2.625),.31,.85,.351,16,.085)
    scallop((1.98,2.326),(2.78,2.561),.29,.83,-.278,12,.092)
    # Top left edge, and a smaller, shallower group tucked behind the plant.
    scallop((.343,2.601),(.078,1.945),.22,.89,.372,15,.07)
    scallop((.343,2.601),(.078,1.945),.18,.94,-.254,11)
    scallop((.015,1.93),(-.115,1.411),.31,.8,.274,11,-.03)
    scallop((.414,1.146),(1.242,1.097),.25,.95,.249,12,-.05)
    scallop((.414,1.146),(1.242,1.097),.13,.94,-.356,14)
    scallop((1.26,1.116),(1.862,.763),.32,1.11,.251,12,.11)
    # The lower border rolls up above the skirting near the little oak console.
    scallop((1.454,.145),(2.083,.437),.14,.91,.313,15,-.11)
    scallop((1.454,.145),(2.083,.437),.24,1.01,-.273,11)
    scallop((2.085,.434),(2.614,.234),.23,1.03,.248,12,-.18)
    scallop((2.085,.434),(2.614,.234),.29,.88,-.284,12,-.1)
    scallop((2.607,.236),(3.373,.585),.08,1.055,.373,17,.04)
    scallop((2.607,.236),(3.373,.585),.17,.99,-.403,17,.10)
    o=mesh('mural_fans · drawn gold line',None,verts,faces,metal)
    o.visible_shadow=False
    for z in [.131,2.402]:
        block('mural_rail',None,(x-.009,(high+low)/2,z),(.018,high-low,.031),M.trim,.0025)
        block('mural_cap',None,(x-.018,(high+low)/2,z),(.009,high-low,.013),M.trim,.003)
    for y in [low+.009,high-.009]:
        block('mural_border',None,(x-.012,y,1.264),(.026,.019,2.251),M.trim,.0025)
    return o
