group('07 • Window pothos / hand painted ceramic')
px=.453;py=-1.822
cream=mat('Glazed cream','f6edcd',.23);yellow=mat('Ochre glaze','e4b027',.24);flower=mat('Blue cornflower','4061a2',.22)
def ring(n,h,r,th,m):
 line(n,[(px+r*cos(t*pi/36),py+r*sin(t*pi/36),Z+h) for t in range(72)],th,m,True)
rod('Saucer',(px,py,Z),(px,py,Z+.02),.084,cream,.096,64)
ring('Saucer band',.018,.095,.004,yellow)
rod('Planter',(px,py,Z+.019),(px,py,Z+.152),.068,cream,.099,64)
rod('Glazed rim',(px,py,Z+.146),(px,py,Z+.163),.105,yellow,.105,64)
ring('Rim',.144,.1,.0024,flower);ring('Rim',.164,.104,.003,cream)
rod('Soil',(px,py,Z+.162),(px,py,Z+.166),.092,walnut,k=64)
for angle in range(5):
 a=angle*2*pi/5;c=cos(a);d=sin(a)
 for j in range(5):
  t=2*pi*j/5;r=.084+.0025*sin(t)
  ball('Petal',(px+r*c-.01*cos(t)*d,py+r*d+.01*cos(t)*c,Z+.087+.01*sin(t)),(.006,.006,.007),flower)
 ball('Centre',(px+.084*c,py+.084*d,Z+.087),(.005,.005,.005),yellow)
greens=[grain('Leaf',a,c,(8,8,5),.36) for a,c in [('38551d','8aa72c'),('284815','5d812a'),('233d0d','729235'),('4b7417','b6c648')]]
for i in range(25):
 a=i*2.3999;dx=cos(a);dy=sin(a);rad=R(.054,.199);tip=R(.24,.337)+(.133-rad)*.81
 if i in [6,10,15]:rad=.232;tip=.14
 start=V((px,py,Z+.162));end=V((px+dx*rad,py+dy*rad,Z+tip))
 verts=[];faces=[];rib=[];length=R(.084,.143);width=R(.039,.058)
 matl=pick(greens);side=V((-dy,dx,R(-.38,.38)))
 line('Stem',[start+(end-start)*j/14+V((0,0,.038*sin(pi*j/14))) for j in range(15)],.0023,matl)
 for j in range(17):
  f=j/16;w=width*(sin(f*pi)**.64)*(1.27-.72*f)
  mid=end+V((dx*length*(.19*sin(pi*f)+.48*f),dy*length*(.19*sin(pi*f)+.48*f),-length*(f**1.38)+.008*sin(pi*f)))
  rib.append(mid)
  for k in range(7):
   u=k/3-1;verts.append(mid+u*w*side+V((dx,dy,.48))*(-abs(u)*w*.35+u*u*.015*sin(pi*f)))
   if k*j:
    p=j*7+k;faces.append((p-8,p-7,p,p-1))
 mesh('Heart leaf',verts,faces,matl,0,True);line('Midrib',rib,.00066,greens[0])
