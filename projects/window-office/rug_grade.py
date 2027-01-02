"""raw 16-bit PNG (exposure -3) -> JPG. python grade.py RAW_DIR OUT_DIR [toe]"""
import sys, os, glob, numpy as np, OpenImageIO as oiio   # run with Blender: blender -b -P grade.py -- RAW OUT [toe]
sys.argv = sys.argv[sys.argv.index('--'):]
raw, out = sys.argv[1:3]; toe = float(sys.argv[3]) if len(sys.argv) > 3 else .4
os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob(raw + '/*.png')):
    v = oiio.ImageBuf(f).get_pixels(oiio.FLOAT)[..., :3].astype(np.float64)
    l = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4) * 8
    m = l.max(-1, keepdims=True); s = .6                                  # highlights above .6 roll off instead of clipping
    l = l * np.where(m > s, (s + (1 - s) * (1 - np.exp(-(m - s) / (1 - s)))) / np.maximum(m, 1e-9), 1)
    v = np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - .055)
    v = np.where(v < .5, v + toe * v * (1 - v) * (2 * v - 1), v)           # mild shadow toe, supported by photo_7
    p = (v.clip(0, 1) * 255 + .5).astype(np.uint8); h, w = p.shape[:2]
    spec = oiio.ImageSpec(w, h, 3, oiio.UINT8); spec['Compression'] = 'jpeg:92'
    o = oiio.ImageOutput.create('x.jpg'); o.open(f"{out}/{os.path.basename(f)[:-4]}.jpg", spec); o.write_image(p); o.close()
