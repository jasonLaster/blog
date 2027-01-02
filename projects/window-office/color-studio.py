"""Re-light the scene with consistent sRGB finish references, preserving camera positions."""
from pathlib import Path
import bpy as b, sys, json
D=Path(__file__).resolve().parent
s=b.context.scene
test='test' in sys.argv
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='METAL';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='METAL'
s.cycles.device='GPU' if any(dev.use for dev in prefs.devices) else 'CPU'
s.cycles.samples=16 if test else 56;s.cycles.adaptive_threshold=.042 if test else .021
s.render.resolution_x=880 if test else 1760;s.render.resolution_y=int(s.render.resolution_x*.75)
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_depth='16'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=15
for img in b.data.images:
 if img.name in ['tree.jpg','garden.jpg','office.jpg']:img.colorspace_settings.name='Display P3'
def color(h):
 def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return tuple(linear(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
def shader(m):return m.node_tree.nodes.get('Principled BSDF')
def ramp(m):return next(n for n in m.node_tree.nodes if n.type=='VALTORGB').color_ramp.elements
def flat(name,h):
 m=b.data.materials[name]
 shader(m).inputs['Base Color'].default_value=m.diffuse_color=color(h)
flat('Warm plaster','deddd8')
flat('Satin trim','e0deda')
flat('Ivory lacquer','eeefec')
flat('Graphite coating','18191d')
flat('Black elastomer','111216')
for i,m in enumerate(sorted([m for m in b.data.materials if m.name.startswith('Fir plank')],key=lambda m:m.name)):
 a,c=[('382323','825c4d'),('362629','755247'),('46312b','835f56'),('3e2b28','694b42')][i]
 for el,v in zip(ramp(m),[a,c]):el.color=tuple(c*1.16 for c in color(v)[:3])+(1,)
 shader(m).inputs['Roughness'].default_value=.29
 shader(m).inputs['Specular IOR Level'].default_value=.42
for name,h,k in [('Birch face','dfa973','f7dcaf'),('Birch crossband','865331','c18a62')]:
 for el,v in zip(ramp(b.data.materials[name]),[h,k]):el.color=color(v)
top=b.data.objects['Desktop • top surface only']
palette=json.loads((D/'swatches.json').read_text())
for name,h in palette.items():
 m=b.data.materials['Desktop • '+name]
 m.diffuse_color=color(h)
 for el,factor in zip(ramp(m),[.94,1.06]):
  el.color=tuple(k*factor for k in color(h)[:3])+(1,)
 p=shader(m)
 p.inputs['Roughness'].default_value=.53
 p.inputs['Specular IOR Level'].default_value=.068
 next(n for n in m.node_tree.nodes if n.type=='BUMP').inputs['Strength'].default_value=.14
 m['Reference sRGB']='#'+h
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.745,.835,1,1)
win,fill,bulb,sun=[b.data.lights[n] for n in ('Window daylight','Adjacent window','Warm ceiling wash','Autumn sun')]
win.color=(.824,.905,1);fill.color=(.917,.945,1);bulb.color=(1,.77,.596);sun.color=(1,.895,.75)
win.size=2.8;win.size_y=1.75
b.data.objects['Window daylight'].location=(-.62,-1.82,1.72)
fill.size=2.45
sky=s.world.node_tree.nodes.get('Background').inputs['Strength']
glass=[shader(m).inputs['Emission Strength'] for m in b.data.materials if m.name.startswith('Garden view')]
lights=[(.38,.574,57,19,0,0,.80),(.42,1.28,48,21,0,4.4,.31),(.036,.073,6,2.2,36,0,.13)]
for idx,(amb,outside,w,f,h,d,ev) in enumerate(lights):
 for frame in [2*idx+1,2*idx+2]:
  s.frame_set(frame)
  sky.default_value=amb;sky.keyframe_insert('default_value',frame=frame)
  for g in glass:g.default_value=outside;g.keyframe_insert('default_value',frame=frame)
  for lamp,power in zip([win,fill,bulb,sun],[w,f,h,d]):
   lamp.energy=power;lamp.keyframe_insert('energy',frame=frame)
  s.view_settings.exposure=ev;s.view_settings.keyframe_insert('exposure',frame=frame)
s.frame_set(1)
s['Color reference']='Digital concept swatches sampled from desk-autumn.png and desk-blues.png. No physical samples.'
s['Top']='All four finishes use the same low-sheen surface. Maple denotes rust red.'
s.render.filepath='//renders/Window-Office.png'
b.context.preferences.filepaths.save_version=0
if not test:b.ops.wm.save_as_mainfile(filepath=str(D/'Color-Studio.blend'))
s.animation_data_clear()
out=D/('proof-raw' if test else 'color-raw');out.mkdir(exist_ok=True)
for idx,mode in enumerate(('overcast','sunny','evening')):
 for cam in range(2):
  s.frame_set(2*idx+cam+1)
  for name in palette:
   if test and (cam,idx,name) not in [(0,0,n) for n in palette]+[(1,0,'Midnight'),(0,1,'Olive'),(1,2,'Marine')]:continue
   top.active_material=b.data.materials['Desktop • '+name]
   s.view_settings.exposure=lights[idx][-1]-3
   filename=out/(('' if name=='Maple' else name.lower()+'-')+f'{cam}-{mode}.png')
   if not test and filename.exists():continue
   s.render.filepath=str(filename)
   b.ops.render.render(write_still=True)
