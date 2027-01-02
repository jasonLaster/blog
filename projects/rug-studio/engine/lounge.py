"""Raked lounge frame and individually tailored, removable cushions."""
from math import pi,sin,cos,sqrt,atan2,exp
from mathutils import Vector
from joinery import handle, loft, post, mesh, block, disk, rect, tube
from finishes import wood
from room import M

def perimeter(w,d,r):
    """Equal station counts from the outer seams to the cushion crown."""
    outline=[]
    for j,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for k in range(8):
            angle=(j+k/8)*pi/2
            outline.append(((w/2-r)*a+r*cos(angle),(d/2-r)*b+r*sin(angle)))
        x,y=outline[-1]
        if j%2==0:
            for k in range(24):outline.append(((w/2-r)*a*(1-k/12),d/2*b))
        else:
            for k in range(20):outline.append((w/2*a,(d/2-r)*b*(1-k/10)))
    return outline

def cushion(root,name,center,angle,w,d,h,rad,back=False):
    # Sections roll into a small cord just below the face. More open rings
    # span the crowned face so the foam can dip gently at the middle.
    rings=[]
    specs=[(.12,-.99),(.46,-1),(.77,-.995),(.899,-.99),(.953,-.964),(.977,-.89),
           (.982,-.73),(.992,-.54),(.998,-.28),(1,.08),(.998,.35),
           (.992,.515),(.987,.598),(.989,.631),(.985,.666),(.981,.715),
           (.978,.749),(.980,.77),(.976,.807),(.967,.843),(.943,.90),
           (.898,.947),(.83,.986),(.745,1.005),(.65,1.018),(.55,1.03),(.43,1.046),
           (.30,1.048),(.167,1.045),(.06,1.043)]
    for j,(scale,zh) in enumerate(specs):
        pts=perimeter(w*scale,d*scale,rad*scale)
        ring=[]
        for x,y in pts:
            a,b=x/(w/2),y/(d/2)
            z=zh*h/2
            edge=a**4+b**4
            # Soft fullness and light tension around the corners. Neither pillow
            # is mirrored on its centreline.
            lip=sin(6*a+1.2*b)*.0015+cos(9*b-a)*.00105
            x+=a*.0029*cos(3.6*b+zh)
            y+=b*.0038*cos(4.21*a-.5*zh)
            z+=lip*max(.2,scale)
            if back:
                x*=1+.025*b
                z+=max(zh,0)*(.009*(1-b*b)-.008*exp(-5*a*a-4*(b-.24)**2))
                z+=.006*b*b
                y-=.005*max(0,-b)*(1-a*a)
                z+=max(zh,0)*.0027*sin(12*a+2*b)*cos(b*2)
                z+=max(zh,0)*.0017*sin(33*a+b*5)*b**4
            else:
                z-=.013*exp(-3.35*a*a-4*(b+.02)**2)*max(0,zh)
                z+=.004*edge+.0035*cos(7*a+b)*sin(4*b+.8)*max(0,zh)
                z+=.0015*sin(47*a-b*6)*max(zh,0)*b**4
                y+=.0054*b*(1-a*a)
            ring.append((x,y,z))
        rings.append(ring)
    ob=loft('ac_'+name,root,rings,M.lounge,at=center,rot=(angle,0,0),smooth=True)
    ob['piece']='Loose back' if back else 'Loose seat'
    # Rounded welt and a second fine seam on the outside below it.
    tube('ac_'+name+' welt',ob,rings[13],.00136,M.welt,7,True)
    tube('ac_'+name+' stitch',ob,rings[16],.00055,M.welt,5,True)
    return ob

def side(root,s):
    x=.362*s
    tag='R' if s>0 else 'L'
    # Each joint grows into the arm and seat rails with a small inside radius.
    # Coordinates are (height, outside y, inside y) in the side elevation.
    front=[
      (0,.409,.375),(.046,.400,.364),(.17,.371,.326),
      (.206,.362,.311),(.226,.357,.300),(.239,.354,.284),
      (.246,.352,.267),(.249,.351,.245),(.290,.342,.245),(.293,.341,.259),
      (.301,.339,.270),(.314,.336,.278),(.329,.332,.280),(.370,.322,.274),
      (.495,.291,.252),(.518,.285,.245),(.533,.281,.237),(.538,.280,.228),
      (.541,.279,.211),(.579,.268,.211),(.582,.263,.211),(.584,.255,.211)]
    rear=[
      (0,-.365,-.331),(.036,-.364,-.330),(.162,-.353,-.309),
      (.187,-.351,-.302),(.199,-.349,-.293),(.205,-.348,-.279),
      (.207,-.348,-.252),(.248,-.344,-.252),(.251,-.344,-.274),
      (.258,-.343,-.286),(.274,-.342,-.298),(.313,-.34,-.299),
      (.475,-.324,-.286),(.506,-.322,-.28),(.527,-.322,-.276),
      (.54,-.323,-.269),(.548,-.325,-.26),(.55,-.326,-.245),
      (.589,-.340,-.245),(.591,-.341,-.264),(.601,-.345,-.282),
      (.614,-.35,-.297),(.64,-.36,-.313),(.702,-.384,-.342),
      (.743,-.399,-.357),(.75,-.397,-.36),(.754,-.389,-.369)]
    for idx,(path,description) in enumerate([(front,'front'),(rear,'rear')]):
        rings=[rect(0,(a+b)/2,.037,abs(a-b),z) for z,a,b in path]
        o=loft('ac_'+description+' stile '+tag,root,rings,wood('Lounge','Z',idx+1,flow=((0,.391,0,-.244) if idx==0 else (0,-.348,0,.089,.555,0,-.372))),
               edge=.0057,at=(x,0,0),angle=.52,segments=4)
    # Rail ends are vertical to butt into the shaped stiles.
    for name,ya,yb,za,zb,height in [('arm',-.245,.211,.5695,.5625,.039),
                                   ('side rail',-.252,.245,.2275,.2695,.041)]:
        rings=[]
        for y,z in [(ya,za),(yb,zb)]:
            rings.append([(u*.0185,y,v*height/2) for u,v in [(-1,-1),(-1,1),(1,1),(1,-1)]])
            rings[-1]=[(a,b,c+z-(za+zb)/2) for a,b,c in rings[-1]]
        loft('ac_'+name+' '+tag,root,rings,wood('Lounge','Y',2+s),edge=.0059,segments=4,
             at=(x,0,(za+zb)/2))

def build():
    root=handle('Lounge · move',(.605,.615,0),-.57,
                estimate_m=[.759,.808,.862],frame='Pale oak. Back pitch and hidden rails estimated.')
    for s in (-1,1):side(root,s)
    for i,(y,z) in enumerate([(-.279,.225),(.253,.272)]):
        block('ac_seat cross rail '+str(i),root,(0,y,z),(.69,.044,.044),
              wood('Lounge','X',2+i),.0048,rot=(.083,0,0))
    for i,(y,z) in enumerate([(-.317,.442),(-.339,.632),(-.374,.737)]):
        block(f'ac_back rail {i+1}',root,(0,y,z),(.69,.032,.037),wood('Lounge','X',i+1),
              .006,rot=(.29,0,0))
    block('ac_seat decking',root,(0,-.01,.264),(.702,.596,.021),
          wood('Lounge','X',1,flat=True),.0038,rot=(.084,0,0))
    for s in (-1,1):
        block(f'ac_rail rebate {s}',root,(s*.331,-.003,.256),(.034,.51,.026),
              wood('Lounge','Y',2),.0025,rot=(.084,0,0))
    cushion(root,'seat',(0,.032,.347),.082,.682,.693,.143,.076)
    cushion(root,'back',(0,-.216,.605),-pi/2+.228,.669,.464,.193,.068,True)
    return root

