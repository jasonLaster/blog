"""Build the v5 room with precisely the original renderer and grade."""
import bpy, sys, json, os
from pathlib import Path
import OpenImageIO as oiio
import numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import room, final_details
RUGS=json.loads((HERE/'rugs.json').read_text())
TEX=str(HERE/'textures')
LIGHTS=list(room.LIGHTING)

def setup(samples=96):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    room.build_room(TEX)
    final_details.apply(sc)
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'METAL'
        prefs.get_devices()
        # Avoid stalling Metal on much slower CPU tiles during interactive jobs.
        metal=any(d.type=='METAL' for d in prefs.devices)
        for d in prefs.devices:d.use=d.type==('METAL' if metal else 'CPU')
        sc.cycles.device = 'GPU' if metal else 'CPU'
        print('Cycles device:',sc.cycles.device,flush=True)
    except Exception as e:
        print('GPU setup failed, using CPU', e)
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 10
    sc.cycles.diffuse_bounces = 5
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.view_settings.view_transform = 'Standard'   # plain sRGB: PBR Neutral subtracts up to 4% reflectance and crushed navy/charcoal; AgX desaturates
    sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'     # 16-bit, 3 stops under, so grade.py can shape highlights without re-rendering
    sc.render.image_settings.color_depth = '16'

    sc.camera=bpy.data.objects["across_room"]
    return sc

def rug(key):
    import woven
    return woven.build(key,RUGS[key],TEX)

def lighting(key):
    room.set_lighting(key)
    bpy.context.scene.view_settings.exposure -= 3

def render(sc,path):
    sc.render.filepath=str(path)
    print('Rendering',path,flush=True)
    bpy.ops.render.render(write_still=True)

# v5 grade.py, limited to row batches so 4K+ assets stay within memory.
def grade(raw,out,toe=.4,quality=94,with_alpha=False):
    buf = oiio.ImageBuf(str(raw))
    w,h = buf.spec().width,buf.spec().height
    channels=4 if with_alpha else 3
    result = np.empty((h,w,channels),np.uint8)
    for top in range(0,h,256):
        bottom=min(top+256,h)
        v = buf.get_pixels(oiio.FLOAT,oiio.ROI(0,w,top,bottom,0,1,0,channels)).astype(np.float64)
        if with_alpha:
            # OIIO associates alpha on read. Grade only the thread color.
            alpha=v[...,3:]
            v=v[...,:3]/np.maximum(alpha,1e-8)
            result[top:bottom,:,3:] = (alpha.clip(0,1)*255+.5).astype(np.uint8)
        l = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4) * 8
        m = l.max(-1, keepdims=True); s = .6
        l = l * np.where(m > s, (s + (1 - s) * (1 - np.exp(-(m - s) / (1 - s)))) / np.maximum(m, 1e-9), 1)
        v = np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - .055)
        v = np.where(v < .5, v + toe * v * (1 - v) * (2 * v - 1), v)
        result[top:bottom,:,:3] = (v.clip(0, 1) * 255 + .5).astype(np.uint8)
    spec=oiio.ImageSpec(w,h,channels,oiio.UINT8)
    if with_alpha:spec.attribute('oiio:UnassociatedAlpha',1)
    spec['Compression']='jpeg:'+str(quality)
    if str(out).endswith('jpg'): spec['jpeg:subsampling']='4:4:4'
    o=oiio.ImageOutput.create(str(out))
    assert o.open(str(out),spec) and o.write_image(result) and o.close(), o.geterror()
