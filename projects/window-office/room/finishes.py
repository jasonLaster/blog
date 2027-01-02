from pathlib import Path
import bpy as b,json
D=Path(__file__).resolve().parent
s=b.context.scene
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='METAL';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='METAL'
s.cycles.device='GPU' if any(dev.use for dev in prefs.devices) else 'CPU'
s.cycles.samples=48
s.cycles.adaptive_threshold=.022
s.render.resolution_percentage=100
s.render.image_settings.color_depth='16'
s.render.image_settings.compression=10
s.render.image_settings.file_format='PNG'
s.animation_data_clear()
out=D/'finishes-raw';out.mkdir(exist_ok=True)
for idx,mode in enumerate(('overcast','sunny','evening')):
 for cam in range(2):
  s.frame_set(2*idx+cam+1)
  for fn in json.loads((D.parent/'swatches.json').read_text()):
   s.view_settings.exposure=[.8,.31,.13][idx]-3
   b.data.objects['Desktop • top surface only'].active_material=b.data.materials['Desktop • '+fn]
   file=out/(('' if fn=='Maple' else fn.lower()+'-')+f'{cam}-{mode}.png')
   if file.exists():continue
   print(fn,mode,s.camera.name,flush=True)
   s.render.filepath=str(file)
   b.ops.render.render(write_still=True)
