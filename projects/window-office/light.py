group('08 • Cameras / lighting')
def aim(o,pos,tgt):
 o.location=pos;o.rotation_euler=(V(tgt)-V(pos)).to_track_quat('-Z','Y').to_euler();return o
def camera(n,pos,tgt,lens):
 c=b.data.cameras.new(n);c.lens=lens;c.clip_start=.025
 return aim(obj(n,c),pos,tgt)
def light(n,pos,tgt,sz,col,kind='AREA'):
 d=b.data.lights.new(n,kind);d.color=col
 if kind=='AREA':d.shape='DISK';d.size=sz
 else:d.angle=.075
 return aim(obj(n,d),pos,tgt).data
cams=[camera('Window • perspective',(2.94,-3.39,1.54),(1.05,-1.15,.995),27),camera('Gallery • front',(1.88,-3.76,1.48),(1.22,-.66,.996),33)]
win=light('Window daylight',(-.19,-1.82,1.55),(1.6,-1.07,.83),2.35,(.9,.95,1))
win.shape='RECTANGLE';win.size_y=1.58
fill=light('Adjacent window',(1.28,-3.85,1.8),(.87,-.9,.88),1.87,(.95,.97,1))
bulb=light('Warm ceiling wash',(1.77,-1.82,2.58),(1.58,-1.35,0),1.2,(1,.69,.43))
sun=light('Autumn sun',(-2,-3.35,3.4),(.92,-1.7,.88),0,(1,.841,.65),'SUN')
def lighting(mode):
 a,v,w,f,h,d={'overcast':(.34,1.36,61,31,0,0),'sunny':(.32,2.15,40,22,0,3.25),'evening':(.044,.11,5,3,87,0)}[mode]
 sky.inputs['Strength'].default_value=a
 for p in exteriors:p.inputs['Emission Strength'].default_value=v
 win.energy=w;fill.energy=f;bulb.energy=h;sun.energy=d
 s.view_settings.exposure=-.35 if mode=='sunny' else 0
 s['Lighting']=mode
def render(cam,mode,scale,samples,name):
 lighting(mode);s.camera=cams[cam]
 s.cycles.samples=samples;s.cycles.adaptive_threshold=.025 if samples>32 else .08
 s.render.resolution_x=scale;s.render.resolution_y=int(scale*.75)
 s.render.filepath=str(D/'renders'/(name+'.png'))
 b.ops.render.render(write_still=True)
if 'final' in sys.argv:
 lighting('overcast');s.camera=cams[0];s.cycles.samples=96
 s.render.resolution_x=1920;s.render.resolution_y=1440
 s.render.filepath='//renders/Maple.png'
 s['Source']='Visual study based on IMG_4323 and IMG_4320, gallery based on Oak and Olive P03. Dimensions approximate.'
 for ar in b.context.screen.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.region_3d.view_perspective='CAMERA'
 b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(D/'Maple.blend'))
 for mood in ['overcast','sunny','evening']:
  for i in [0,1]:render(i,mood,1760,78,str(i)+'-'+mood)
else:
 for i,mode in enumerate(['overcast','overcast','sunny','evening']):render(i%2,mode,800,10,'test'+str(i))
