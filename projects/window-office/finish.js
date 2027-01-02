const fs=require('fs');let f=fs.readFileSync('maple.py','utf8').replace('x-.10+j*.0064','x-.22+j*.0064').replace('[.27,.79,.58]','[.33,.86,.52]').replace('(.27,.79,.58)','(.33,.86,.52)').replace('for j in [[1,2],[1.52],[1,2]]','for j in [[1.38,2],[1.52],[1,2]]').replace('(0,.585,9)','(0,.727,8)').replace('(1,.032,27)','(1,.032,26)').replace('(2,1.04,4)','(2,.968,5)').replace('1.315,H+2','1.308,H+2')
.replace('(.029','(.029').replace('(.985','(.985').replace('1.05,-1.15,.931),26.4','1.05,-1.15,.905),25.5').replace("[(85,713),(412,693),(407,216),(47,193)]","[(87,507),(414,526),(412,224),(24,185)]")
.replace('[(369,488),(573,381),(576,15),(235,15)]','[(324,488),(573,381),(576,15),(235,15)]')
.replace('(.025,.084,4,2.1,42,0)','(.025,.073,4,2.1,38,0)').replace('(1.84,-3.82,1.506),(1.13,-.66,.915),30.3','(1.77,-3.87,1.54),(1.156,-.66,.91),28.9')
.replace(' s.render.filepath=str(D/\'renders\'/(name+\'.png\'))',` if 'final' in sys.argv:
  s.frame_set(['overcast','sunny','evening'].index(mode)*2+1+cam)
  s.view_settings.exposure-=3
  s.render.image_settings.color_depth='16'
 s.render.filepath=str(D/('raw' if 'final' in sys.argv else 'renders')/(name+'.png'))`)
.replace(' b.ops.file.pack_all();',` s.frame_start=1;s.frame_end=6
 for idx,mode in enumerate(['overcast','sunny','evening']):
  for j,cam in enumerate(cams):
   frame=2*idx+j+1
   s.timeline_markers.new(mode.title()+' / '+cam.name,frame=frame).camera=cam
   lighting(mode)
   for node in [sky.inputs['Strength']]+[p.inputs['Emission Strength'] for p in exteriors]:node.keyframe_insert('default_value',frame=frame)
   for lightdata in (win,fill,bulb,sun):lightdata.keyframe_insert('energy',frame=frame)
   s.view_settings.keyframe_insert('exposure',frame=frame)
 s.frame_set(1);s.camera=cams[0]
 b.ops.file.pack_all();`)
.replace('s.view_settings.keyframe_insert(\'exposure\',frame=frame)',"s.view_settings.keyframe_insert('exposure',frame=frame)")
.replace('s.cycles.adaptive_threshold=.025','s.cycles.adaptive_threshold=.018')
fs.writeFileSync("maple.py",f)
