"""Render two stills from the room file, including a portrait view for comparison."""
from pathlib import Path
import bpy as b
D=Path(__file__).resolve().parent
s=b.context.scene
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='METAL';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='METAL'
s.cycles.device='GPU' if any(dev.use for dev in prefs.devices) else 'CPU'
s.cycles.samples=42
s.cycles.adaptive_threshold=.025
s.render.resolution_percentage=100
s.render.image_settings.color_depth='16'
s.render.image_settings.compression=10
s.render.image_settings.file_format='PNG'
out=D/'door-raw';out.mkdir(exist_ok=True)
for frame,name in [(13,'Stair-corner'),(14,'Window-door')]:
 s.frame_set(frame)
 s.view_settings.exposure=-2.2
 if frame==14:
  s.camera.data.lens=25.72
  s.render.resolution_x=1230;s.render.resolution_y=1640
 s.render.filepath=str(out/(name+'.png'))
 print(s.camera.name,flush=True)
 b.ops.render.render(write_still=True)
