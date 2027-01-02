"""Furniture-edition outliner, detail cameras and room bookmarks."""
import bpy
import room

# The first three are the room views. Later cameras are useful at furniture scale.
# Every entry stores eye, aim, lens and the intended still-image resolution.
VIEWS={
 '01-Entrance':((2.272,-1.27,1.57),(1.94,3.90,.605),26.4,(1800,2400)),
 '02-Kitchen':((1.363,6.225,1.40),(2.094,1.10,.64),25.6,(2400,1920)),
 '03-Hall':((2.385,.762,1.46),(3.92,4.24,1.095),35.5,(1800,2100)),
 '04-Piano':((1.465,.925,1.342),(.216,2.585,.939),26.65,(1760,2112)),
 '05-Table-and-chair':((1.523,-.36,1.091),(1.929,1.418,.444),43,(2080,1820)),
 '06-Credenza':((2.209,.344,1.319),(3.762,1.998,.816),25.7,(2048,1792)),
 '07-Lounge':((1.766,.813,1.252),(.565,.569,.437),27.4,(1856,1792)),
 '08-Console':((2.585,.952,1.003),(3.338,.138,.398),38,(1600,1900)),
 '09-Entry wide':((2.071,-.774,1.496),(1.997,3.902,.428),21.6,(2400,1800)),
 '10-Long view':((1.984,6.496,1.451),(1.369,1.54,.479),25.8,(1800,2400)),
}
GROUPS={
 'Table · move':'01  Dining table',
 'Piano · move':'03  Piano and bench',
 'Credenza · move':'04  Credenza',
 'Lounge · move':'05  Lounge chair',
 'Entry console · move':'06  Entry console',
 'Side hall · cased opening':'07  Hall and switch return',
 'Credenza plant · move':'08  Wall and plant',
}
CHAIR='02  Chair '
GALLERY={
 1:('Windows','Windows'),2:('Entry','09-Entry wide'),3:('Kitchen','02-Kitchen'),
 4:('Side hall','03-Hall'),5:('Piano','04-Piano'),6:('Joinery','05-Table-and-chair'),
 7:('Credenza','06-Credenza'),8:('Lounge','07-Lounge'),9:('Console','08-Console'),
 10:('Corner','across_room')
}

def more_cameras(sc):
    for name,(eye,aim,lens,(w,h)) in VIEWS.items():
        obj=room.add_camera(name,eye,aim,lens)
        obj.data.display_size=.096
        obj['still_pixels']=[w,h]
        # Preserve vertical field in the 4:3 viewport when showing a tall detail.
        obj.data.sensor_fit='VERTICAL'
        obj.data.sensor_height=36*min(1,h/w)
        obj.data.passepartout_alpha=.9
    sc.unit_settings.system='METRIC'
    sc.unit_settings.length_unit='METERS'

def bookmarks(sc):
    sc.frame_start=1
    sc.frame_end=max(GALLERY)
    for i,(label,name) in GALLERY.items():
        camera=sc.objects.get(name)
        assert camera and camera.type=='CAMERA',name
        m=sc.timeline_markers.new(label,frame=i)
        m.camera=camera
    sc.frame_set(1)

def arrange(source,common):
    # Group the *real* objects. The atlas sees the same names and mesh instances.
    collections={}
    def group(name,parent=common):
        if name not in collections:
            collections[name]=bpy.data.collections.new(name)
            parent.children.link(collections[name])
        return collections[name]
    furniture=group('Furniture')
    architecture=group('Room and openings')
    for i in range(1,7):group(CHAIR+f'{i:02}',group('02  Dining chairs',furniture))
    for obj in list(source.collection.objects):
        root=obj
        while root.parent:root=root.parent
        name=root.name
        if name in GROUPS:
            label=GROUPS[name]
            dest=group(label,furniture if int(label[:2])<7 else architecture)
        elif name in ['chair'+str(i) for i in range(6)]:
            dest=collections[CHAIR+f'{int(name[-1])+1:02}']
        elif obj.type=='CAMERA':dest=group('Cameras')
        elif name.startswith(('k_','fridge','globe_')):dest=group('Kitchen',architecture)
        elif name.startswith(('mirror_','wallpaper','mural_')):dest=group('08  Wall and plant',architecture)
        elif name.startswith(('front_door','foyer','entry_','door_','pm_entry','hall_','Kitchen passage')):
            dest=group('Foyer and kitchen opening',architecture)
        elif name.startswith(('win','lead_','pane_')):dest=group('Windows and trim',architecture)
        else:dest=group('Shell, floor and fittings',architecture)
        dest.objects.link(obj)
        source.collection.objects.unlink(obj)
    for i,coll in enumerate([furniture,architecture,collections['Cameras']]):
        coll.color_tag=['COLOR_03','COLOR_04','COLOR_05'][i]
    for label in GROUPS.values():
        assert label in collections and len(collections[label].objects)>2,label

HELP="""Rug Studio | Furniture edition

The Scene menu contains 11 rugs in three lights. Frame 1 opens on Lahjar
Gold in Overcast, with the original Windows camera. F12 renders in Cycles.
For scale against the photographs choose Current rug · Overcast.

Use the arrow keys or set the frame in the Timeline to change the view.
1 Windows    2 Entry    3 Kitchen    4 Side hall    5 Piano
6 Joinery    7 Credenza    8 Lounge    9 Console    10 Corner

Open Dining room > Furniture. Choose the parent empty to move a piece.
Each chair has its own transform. Edit a chair mesh in Edit Mode and the
matching parts on the other five update. In the piano, bench_move is separate.
The four front panels of the credenza and the side door have hinge pivots.
All 33 scenes share the room. Save a copy before editing.

Distances are metres. Room and furniture sizes are photo estimates.
The side hall runs through the wall after the credenza. Its depth, glazing,
door clearance, hinge side and swing are estimates. The opening beyond the
fridge and the front door in the foyer are separate.

The compositor applies the original per-light tone and white balance.
All 22 rug maps are packed. No automatic scripts or family photographs.
"""
