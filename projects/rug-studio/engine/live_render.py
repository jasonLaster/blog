"""Render an exact web camera through v5 Cycles, including extra still sets."""
import os,sys,json
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0,os.path.dirname(__file__))
from cycles_scene import *
from mathutils import Matrix

def prepare(samples):
    sc=setup(samples)
    # Close two narrow gaps outside the originally photographed sightlines.
    # Only these foyer margins are new. No object dimensions are rescaled.
    for start,end in [(.40,.60),(3.40,3.52)]:
        room.box('foyer_edge', (start,-2.6,-.02),(end,-.1,0.),room.M.floor_x)
    # The shared scene keeps the 5 mm glazing visible. The window fill
    # lights sit outside the trim and are hidden from camera and glass.
    sc.render.image_settings.color_mode='RGB'
    return sc

def surround(light):
    # A high, wide camera can see past the edge of the window backdrop.
    # Place a camera-only continuation behind it. It contributes no light
    # to the dining room and does not participate in indirect bounces.
    mat=room.M.garden.copy()
    mat.cycles.emission_sampling='NONE'
    room._emit(mat,room.LIGHTING[light]['garden'])
    garden=room.box('garden_surround',(-3.02,-36,-25),(-3.01,44,30),mat)
    garden.visible_diffuse=garden.visible_glossy=garden.visible_shadow=False
    garden.visible_transmission=True
    garden.visible_volume_scatter=False

def camera(sc,c,width):
    sc.render.resolution_x=width
    sc.render.resolution_y=round(width/c['aspect'])
    obj=bpy.data.objects['plan' if c['plan'] else 'across_room']
    sc.camera=obj
    obj.location=c['eye']
    obj.rotation_mode='QUATERNION'
    obj.rotation_quaternion=Matrix([Vector(c['right']),Vector(c['up']),-Vector(c['forward'])]).transposed().to_quaternion()
    cam=obj.data
    cam.sensor_fit='VERTICAL'
    cam.sensor_height=36.
    if c['plan']:cam.ortho_scale=2*c['t']
    else:cam.lens=18/c['t']
    cam.shift_x=-c['u']*c['aspect']/2
    cam.shift_y=-c['v']/2
    for key in ('lantern','lantern_rod','lantern_canopy'):
        bpy.data.objects[key].hide_render=c['plan']

def frame(sc,c,k,light,width,path):
    rug(k)
    lighting(light)
    camera(sc,c,width)
    png=path.with_suffix('.png')
    render(sc,png)
    grade(png,path)
    png.unlink()
    print('Graded',path,flush=True)

if __name__=='__main__':
    arg=sys.argv[sys.argv.index('--')+1:]
    if arg[0] in ('--windows','--kitchen'):
        sc=prepare(96)
        preset=arg[0][2:]
        view='toward_entry' if preset=='kitchen' else preset
        c=json.loads((HERE.parent/'tools'/f'{preset}.json').read_text())
        for key in arg[1:]:
            for light in LIGHTS:
                dest=HERE.parent/'rug-studio/dist/images'/f'{key}__{view}__{light}.jpg'
                if not dest.exists():
                    frame(sc,c,key,light,1200 if c['aspect']<1 else 1600,dest)
    else:
        job=json.loads(Path(arg[0]).read_text())
        sc=prepare(job['samples'])
        surround(job['light'])
        frame(sc,job['camera'],job['rug'],job['light'],job['width'],Path(arg[1]))
