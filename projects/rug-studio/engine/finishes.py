"""Procedural finishes in object-space metres. No scans or external textures."""
import bpy, math
import room
from room import M

class Surface:
    def __init__(self,name,color,rough,**kw):
        self.mat=room.principled(name,color,rough=rough,**kw)
        self.nt=self.mat.node_tree
        self.bs=next(n for n in self.nt.nodes if n.type=='BSDF_PRINCIPLED')
        self.bs.location=(1130,200)
        next(n for n in self.nt.nodes if n.type=='OUTPUT_MATERIAL').location=(1440,200)
        self.coords=self.node('TexCoord',-2300,0).outputs['Object']
    def put(self,socket,val):
        if isinstance(val,bpy.types.NodeSocket):self.nt.links.new(val,socket)
        else:socket.default_value=val
    def node(self,kind,x,y,label=''):
        n=self.nt.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        if label:n.label=label
        return n
    def vector(self,op,a,b,x,y,c=None,label=''):
        n=self.node('VectorMath',x,y,label)
        n.operation=op
        self.put(n.inputs[0],a)
        if b is not None:self.put(n.inputs[1],b)
        if c is not None:self.put(n.inputs[2],c)
        return n.outputs[1 if op=='LENGTH' else 0]
    def math(self,op,a,b,x,y,c=None,label=''):
        n=self.node('Math',x,y,label)
        n.operation=op
        self.put(n.inputs[0],a)
        if b is not None:self.put(n.inputs[1],b)
        if c is not None:self.put(n.inputs[2],c)
        return n.outputs[0]
    def noise(self,coords,scale,detail,x,y,label):
        n=self.node('TexNoise',x,y,label)
        self.put(n.inputs[0],coords)
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.58
        return n
    def ramp(self,src,colors,x,y,label):
        n=self.node('ValToRGB',x,y,label)
        self.put(n.inputs[0],src)
        e=n.color_ramp.elements
        for i,(position,col) in enumerate(colors):
            element=e[i] if i<2 else e.new(position)
            element.position=position
            element.color=(*col,1)
        return n.outputs[0]
    def relief(self,src,strength,distance):
        n=self.node('Bump',890,-360,'Open pores')
        n.inputs['Distance'].default_value=distance
        n.inputs['Strength'].default_value=strength
        self.put(n.inputs['Height'],src)
        self.put(self.bs.inputs['Normal'],n.outputs[0])

def tint(color,s):
    return tuple(c*s for c in color)

# Representative centre colours in scene-linear space.
OAK={
    'Table': ((.507,.343,.204),.38,.12),
    'Chair': ((.477,.253,.113),.335,.18),
    'Piano': ((.576,.398,.236),.39,.11),
    'Lounge':((.561,.341,.158),.375,.125),
    'Buffet':((.443,.268,.134),.36,.14),
    'Sill':((.134,.063,.022),.37,.2),
}
def wood(style,axis='X',cut=0,center=0,flat=False,bent=False,flow=None):
    """Perturbed concentric growth rings with offset pith, plus axial pores.

    The radial plane remains continuous over rounded edges and crosses end grain.
    Board centre and saw angle are material parameters, independent of placement.
    """
    key=(style,axis,cut,center,flat,bent,flow)
    if key in _woods:return _woods[key]
    color,rough,coat=OAK[style]
    s=Surface(f'{style} · oak {axis} / {cut:02}',color,rough,coat=coat,spec=.365)
    s.bs.inputs['Coat Roughness'].default_value=.28
    # Transform object axes to (across, radial depth, along).
    xyz=s.node('SeparateXYZ',-2090,50)
    s.put(xyz.inputs[0],s.coords)
    comb=s.node('CombineXYZ',-1900,50,'Grain axis '+axis)
    orient={'X':(2,1,0),'Y':(0,2,1),'Z':(0,1,2)}[axis]
    if flat and axis=='X':orient=(1,2,0)
    for i,ax in enumerate(orient):s.put(comb.inputs[i],xyz.outputs[ax])
    if bent:
        # Unroll the chair crest before sampling the rings. Length follows the
        # bend and radial depth stays local to the curved shell.
        x,y,z=xyz.outputs[:3]
        xx=s.math('MULTIPLY',x,x,-2710,910)
        dy=s.math('SUBTRACT',.311**2,xx,-2510,910)
        arc=s.math('SQRT',dy,None,-2300,910)
        arc=s.math('ADD',arc,y,-2090,910)
        depth=s.math('MULTIPLY_ADD',z,.255,-1880,910,arc)
        s.put(comb.inputs[1],depth)
    q=comb.outputs[0]
    if flow is not None:
        # Shear back to a straight blank. Bent laminations get a second
        # section from the knee up, so fibres never run across a raked leg.
        bx,by,dx,dy=flow[:4]
        along=xyz.outputs[orient[2]]
        path=s.vector('MULTIPLY_ADD',along,(dx,dy,0),-2320,-610,(bx,by,0))
        if len(flow)==7:
            k,dx2,dy2=flow[4:]
            rest=s.math('SUBTRACT',along,k,-2520,-890)
            rest=s.math('MAXIMUM',rest,0,-2320,-890)
            path=s.vector('MULTIPLY_ADD',rest,(dx2-dx,dy2-dy,0),-2110,-655,path)
        q=s.vector('SUBTRACT',q,path,-1870,-575,label='Follow the rake')
    drift=math.sin(45.2*cut)
    lean=(.010+.017*abs(drift))*(1 if cut%2 else -1)
    across=-(center+.017*drift)
    thick=(.113+.07*math.sin(2.29*cut)) if flat else (.088+.05*drift)
    base=s.vector('ADD',q,(across,thick,.31*cut),-1690,180,label='Pith offset')
    warp=s.vector('MULTIPLY',base,(1.65,1.6,.47),-1490,530)
    grain=s.noise(warp,5.4,3.5,-1280,550,'Annual variation')
    tilt=s.vector('MULTIPLY',xyz.outputs[orient[2]],(.012*drift,lean,0),-1480,80)
    a=s.vector('ADD',tilt,base,-1260,105)
    b=s.vector('MULTIPLY_ADD',grain.outputs['Color'],(.014,.015,0),-1050,240,a,label='Wandering growth')
    c=s.vector('MULTIPLY',b,(1.,.94,0),-860,245)
    radius=s.vector('LENGTH',c,None,-670,250,label='Distance from core')
    scale=1/(.00335+.00055*drift)
    cycles=s.math('MULTIPLY',radius,scale,-475,270)
    # A narrow dark earlywood line and broad warm summer growth.
    phase=s.math('FRACT',cycles,None,-285,270)
    spring=s.math('POWER',phase,4.5,-90,270)
    direction=s.vector('MULTIPLY',base,(1.,1.,.055),-1300,-275,label='Long fibres')
    veins=s.noise(direction,145,3,-1070,-245,'Medullary streaks').outputs[0]
    pores=s.noise(direction,1180,2,-790,-330,'Axial pores').outputs[0]
    # Reduce the contrast in the heart of each growth band.
    body=s.math('MULTIPLY_ADD',grain.outputs[0],.7,115,565,-.365)
    fine=s.math('MULTIPLY_ADD',veins,.83,-415,-255,body)
    grain_mix=s.math('MULTIPLY_ADD',pores,.43,-185,-225,fine)
    value=s.math('MULTIPLY_ADD',spring,-.325,145,155,grain_mix)
    tone=1.+.046*math.cos((cut+2)*3.8)
    col=s.ramp(value,[(.05,tint(color,.47*tone)),(.91,tint(color,1.24*tone)),
                      (.40,tint(color,.904*tone)),(.68,tint(color,1.095*tone))],495,275,'Oiled oak')
    s.put(s.bs.inputs['Base Color'],col)
    polish=s.math('MULTIPLY_ADD',pores,.2,400,-80,rough-.1)
    s.put(s.bs.inputs['Roughness'],polish)
    height=s.math('MULTIPLY_ADD',spring,-.35,415,-360,pores)
    s.relief(height,.245,.00022)
    _woods[key]=s.mat
    return s.mat

def upholstery(name,color,kind):
    fabric=kind=='tweed'
    s=Surface(name,color,.89 if fabric else .52,sheen=.19 if fabric else .095,
              spec=.23 if fabric else .31,coat=.018 if not fabric else 0)
    s.bs.inputs['Sheen Tint'].default_value=(*tint(color,1.18),1)
    mottled=s.noise(s.coords,22,4,-1860,500,'Dye variation').outputs[0]
    nap=s.noise(s.coords,385 if fabric else 225,4,-1550,60,'Short fibres' if fabric else 'Grain').outputs[0]
    grain=s.noise(s.coords,1370 if fabric else 845,2,-1500,-350,'Fine relief').outputs[0]
    if fabric:
        # Opposite diagonals make a small, slightly irregular heathered weave.
        coords=s.node('SeparateXYZ',-1875,-385)
        s.put(coords.inputs[0],s.coords)
        yarn=[]
        for i,j in enumerate([1,-1]):
            v=s.math('MULTIPLY_ADD',coords.outputs['X'],j*.89,-1240,-730+i*320,coords.outputs['Y'])
            v=s.math('MULTIPLY_ADD',v,4250,-1020,-730+i*320,nap)
            yarn.append(s.math('SINE',v,None,-820,-730+i*320))
        cross=s.math('MULTIPLY',yarn[0],yarn[1],-625,-730)
        grain=s.math('MULTIPLY_ADD',cross,.18,-320,-550,grain)
    tone=s.math('MULTIPLY_ADD',mottled,.26,-860,325,-.13)
    tone=s.math('MULTIPLY_ADD',nap,.68,-565,150,tone)
    tone=s.math('MULTIPLY_ADD',grain,.32,-55,55,tone)
    amp=.52 if fabric else .14
    col=s.ramp(tone,[(.16,tint(color,1-amp)),(.81,tint(color,1+amp))],350,180,'Heather' if fabric else 'Soft hide')
    s.put(s.bs.inputs['Base Color'],col)
    s.relief(grain,.48 if fabric else .26,.00043 if fabric else .00022)
    return s.mat

_woods={}
def make():
    _woods.clear()
    M.seat=upholstery('Chair · warm graphite basketweave',(.307,.285,.267),'tweed')
    M.bench=upholstery('Bench · mushroom',(.20,.147,.101),'hide')
    M.lounge=upholstery('Lounge · linen hide',(.643,.51,.386),'hide')
    M.welt=room.principled('Lounge · rolled seam',(.482,.367,.268),rough=.64)
    M.thread=room.principled('Oak shadow stitch',(.24,.175,.123),rough=.92)
    M.anthracite=room.principled('Piano · satin ebony',(.007,.0075,.009),rough=.258,coat=.13)
    M.key=room.principled('Piano · ivory resin',(.859,.846,.781),rough=.275,coat=.11)
    M.felt=room.principled('Piano · wool damper',(.163,.014,.009),rough=.94,sheen=.12)
    M.hole=room.principled('Recess · shadow',(.006,.004,.0028),rough=.74,spec=.16)
    M.hardware=room.principled('Blackened fixings',(.034,.026,.019),rough=.385,metal=.62)
    M.knob=room.principled('Spun graphite',(.012,.014,.017),rough=.265,metal=.48)
    M.pedal=room.principled('Satin brass · pedals',(.74,.482,.189),rough=.218,metal=.92)
    M.buffet=room.principled('Credenza · midnight blue',(.018,.029,.052),rough=.38,spec=.385,coat=.072)
    M.iron=room.principled('Credenza · blue-black mesh',(.029,.049,.081),rough=.43,metal=.17)
    M.bronze=room.principled('Credenza · aged champagne',(.449,.274,.119),rough=.39,metal=.73)
    M.inside=room.principled('Credenza · inner shadow',(.005,.008,.012),rough=.78)


def picket_tile(name):
    """Distance to the six sides of a picket on each of two staggered grids."""
    s=Surface(name,(.84,.843,.829),.216,coat=.236)
    xyz=s.node('SeparateXYZ',-2050,50)
    s.put(xyz.inputs[0],s.coords)
    unit=.077
    step=.134
    u=s.math('MULTIPLY',xyz.outputs[0],1/unit,-1860,320)
    v=s.math('MULTIPLY',xyz.outputs[2],.5/step,-1860,-18)
    def grid(stagger,level):
        def offset(coord,y):
            h=s.math('ADD',coord,stagger,-1660,y)
            h=s.math('FRACT',h,None,-1470,y)
            h=s.math('SUBTRACT',h,.5,-1280,y)
            return s.math('ABSOLUTE',h,None,-1090,y)
        a,b=offset(u,level),offset(v,level-200)
        x=s.math('SUBTRACT',.5,a,-890,level+105)
        h=s.math('MULTIPLY_ADD',b,-2,-890,level-245,.642)
        diag=s.math('MULTIPLY_ADD',a,-.568,-702,level-141,h)
        diag=s.math('MULTIPLY',diag,1.23,-518,level-200)
        return s.math('MINIMUM',x,diag,-327,level-30)
    dist=s.math('MAXIMUM',grid(0.,526),grid(.5,-210),-88,189)
    col=s.ramp(dist,[(.008,(.384,.399,.396)),(.027,(.859,.854,.831)),
                    (.014,(.453,.462,.459)),(.048,(.827,.828,.814))],125,380,'Picket porcelain')
    s.put(s.bs.inputs['Base Color'],col)
    relief=s.math('MINIMUM',dist,.04,164,-120)
    relief=s.math('MAXIMUM',relief,.007,362,-120)
    s.relief(relief,.5,.035)
    return s.mat


def paper_pleats(mat,cx,cy,zc,pleats):
    """Narrow seam and two chevron rows on the folded lantern.
    Use local metres so that both the original lamp and the atlas see the lines.
    """
    nt=mat.node_tree
    diff=next(n for n in nt.nodes if n.type=='BSDF_DIFFUSE')
    trans=next(n for n in nt.nodes if n.type=='BSDF_TRANSLUCENT')
    def node(kind,x,y):
        obj=nt.nodes.new('ShaderNode'+kind);obj.location=(x,y)
        return obj
    def math2(op,a,b,x,y):
        n=node('Math',x,y);n.operation=op
        for j,value in enumerate((a,b)):
            if value is None:continue
            if isinstance(value,bpy.types.NodeSocket):nt.links.new(value,n.inputs[j])
            else:n.inputs[j].default_value=value
        return n.outputs[0]
    co=node('TexCoord',-2730,0)
    sub=node('VectorMath',-2530,0)
    sub.operation='SUBTRACT'
    sub.inputs[1].default_value=(cx,cy,zc)
    nt.links.new(co.outputs['Object'],sub.inputs[0])
    xyz=node('SeparateXYZ',-2340,0);nt.links.new(sub.outputs[0],xyz.inputs[0])
    a=math2('ARCTAN2',xyz.outputs['Y'],xyz.outputs['X'],-2130,130)
    f=math2('MULTIPLY',a,pleats/math.tau,-1950,130)
    f=math2('SUBTRACT',f,.25,-1760,130)
    u=math2('PINGPONG',f,.5,-1570,130)
    # Each centre fold is vertical. Its ends meet the zigzag at the shoulder.
    z=math2('ABSOLUTE',xyz.outputs['Z'],None,-1900,-420)
    h=math2('MULTIPLY',u,-.093,-1390,-250)
    h=math2('ADD',h,.067,-1210,-250)
    edge=math2('SUBTRACT',z,h,-1030,-250)
    edge=math2('ABSOLUTE',edge,None,-850,-250)
    edge=math2('LESS_THAN',edge,.00114,-660,-250)
    ridge=math2('LESS_THAN',u,.0165,-1160,160)
    far=math2('GREATER_THAN',u,.487,-1160,340)
    rise=math2('MAXIMUM',ridge,far,-965,160)
    color=math2('MAXIMUM',rise,edge,-462,100)
    for i,nd in enumerate([diff,trans]):
        mix=node('MixRGB',-232,310-330*i)
        mix.inputs[1].default_value=(.89,.83,.717,1) if i==0 else (.934,.748,.461,1)
        mix.inputs[2].default_value=(.547,.343,.172,1) if i==0 else (.514,.290,.126,1)
        nt.links.new(color,mix.inputs[0]);nt.links.new(mix.outputs[0],nd.inputs[0])
        nd.location=(0,320-i*330)
    for nd in nt.nodes:
        if nd.type in ('MIX_SHADER','EMISSION'):nd.location=(240,280 if nd.type=='MIX_SHADER' else 40)
        elif nd.type=='ADD_SHADER':nd.location=(457,250)
        elif nd.type=='OUTPUT_MATERIAL':nd.location=(665,250)
    mat.diffuse_color=(.88,.784,.621,1)

