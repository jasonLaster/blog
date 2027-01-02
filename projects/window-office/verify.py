import bpy
s=bpy.context.scene
print('Packed files:',[(i.name,i.size[:]) for i in bpy.data.images if i.packed_file])
print(len(s.objects), 'objects')
for i in range(1,7):
 s.frame_set(i)
 print(i,s.camera.name,s['Lighting'],s.view_settings.exposure,[l.energy for l in bpy.data.lights])
