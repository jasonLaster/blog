from pathlib import Path
import bpy as b,sys,math
D=Path(__file__).resolve().parent
s=b.context.scene
s.frame_set(8)
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='METAL';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='METAL'
s.cycles.device='GPU' if any(dev.use for dev in prefs.devices) else 'CPU'
s.cycles.samples=12 if 'proof' in sys.argv else 34
s.cycles.adaptive_threshold=.055 if 'proof' in sys.argv else .032
s.render.image_settings.color_depth='16'
s.render.image_settings.compression=10
s.render.image_settings.file_format='PNG'
s.animation_data_clear()
s.timeline_markers.clear()
p=b.data.cameras.new('360');p.type='PANO';p.panorama_type='EQUIRECTANGULAR';p.clip_start=.01
c=b.data.objects.new('360',p);s.collection.objects.link(c);c.rotation_euler=(math.pi/2,0,0)
s.camera=c
s.render.resolution_x=1440 if 'proof' in sys.argv else 3584
s.render.resolution_y=s.render.resolution_x//2
s.render.resolution_percentage=100
s.view_settings.exposure=-2.2
folder=D/('proof-new' if 'proof' in sys.argv else 'tour-final');folder.mkdir(exist_ok=True)
for place,pos in [('entry',(2.76,-3.36,1.53)),('desk',(.80,-1.11,1.53)),('window',(.43,-2.83,1.49)),('corner',(2.68,-.68,1.54))]:
 if len(sys.argv)>sys.argv.index('--')+2 and place not in sys.argv:continue
 c.location=pos
 for finish in (['Maple'] if 'all' not in sys.argv else ['Maple','Olive','Midnight','Marine']):
  b.data.objects['Desktop • top surface only'].active_material=b.data.materials['Desktop • '+finish]
  file=folder/(place+'-'+finish+'.png')
  if file.exists() and 'proof' not in sys.argv:continue
  s.render.filepath=str(file)
  b.ops.render.render(write_still=True)
