import bpy
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='METAL';prefs.get_devices()
print("CYCLES DEVICES",[(d.name,d.type,d.use) for d in prefs.devices])
