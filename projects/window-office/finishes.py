"""Run with blender -b Maple.blend --python-exit-code 1 -P finishes.py"""
import bpy as b
from pathlib import Path
D=Path(__file__).resolve().parent
s=b.context.scene
top=b.data.objects['Maple • top surface only']
top.name='Desktop • top surface only'
base=top.active_material
palette={'Maple':('953c2b','a54330'),'Olive':('6e733f','7a814b'),'Midnight':('122336','182d40'),'Marine':('0c4173','144d81')}
def color(h):
 return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
materials=[]
for name,tones in palette.items():
 m=base if name=='Maple' else base.copy()
 m.name='Desktop • '+name
 m.use_fake_user=True
 m.diffuse_color=color(tones[0])
 ramp=next(n for n in m.node_tree.nodes if n.type=='VALTORGB')
 for element,hexcode in zip(ramp.color_ramp.elements,tones):element.color=color(hexcode)
 materials.append(m)
s.frame_set(1)
s['Desktop']='Select the top surface and choose Desktop • Maple, Olive, Midnight or Marine in Material Properties.'
for ob in b.context.selected_objects:ob.select_set(False)
b.context.view_layer.objects.active=top
top.select_set(True)
for area in b.context.screen.areas:
 if area.type=='PROPERTIES': area.spaces.active.context='MATERIAL'
s.render.filepath='//renders/Window-Office.png'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'Desk-Studio.blend'))
# Use fixed raw headroom on repeated renders, independent of animated display exposure.
s.animation_data_clear()
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='METAL';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='METAL'
s.cycles.device='GPU' if any(dev.use for dev in prefs.devices) else 'CPU'
s.cycles.samples=78;s.cycles.adaptive_threshold=.018
s.render.resolution_x=1760;s.render.resolution_y=1320
s.render.image_settings.color_depth='16'
out=D/'finish-raw';out.mkdir(exist_ok=True)
for idx,mode in enumerate(('overcast','sunny','evening')):
 for cam in range(2):
  s.frame_set(2*idx+cam+1)
  s.view_settings.exposure=(-.35 if mode=='sunny' else 0)-3
  print(s.camera.name,mode,s.view_settings.exposure,flush=True)
  for mat in materials[1:]:
   top.active_material=mat
   s.view_settings.exposure=(-.35 if mode=="sunny" else 0)-3
   filename=out/(mat.name.split()[-1].lower()+f'-{cam}-{mode}.png')
   if filename.exists():continue
   s.render.filepath=str(filename)
   b.ops.render.render(write_still=True)
