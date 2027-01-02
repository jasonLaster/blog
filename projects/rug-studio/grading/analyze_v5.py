"""Quantitative audit of v5 vs v4 (renders_v4_washed) vs v3 vs resolution-matched Wayfair & photo_7."""
import os, io, math
import numpy as np
from PIL import Image, ImageCms

BASE_V3 = '/Users/jasonlaster/dining-rug-studio'
BASE_V4 = '/Users/jasonlaster/dining-rug-studio-v4'
OUT_DIR = '/Users/jasonlaster/dining-rug-studio-grading-v3'
V3 = os.path.join(BASE_V3, 'renders')
V4 = os.path.join(BASE_V4, 'renders_v4_washed')
V5 = os.path.join(BASE_V4, 'renders')
REF = os.path.join(BASE_V3, 'ref')

def to_srgb(im):
    icc = im.info.get('icc_profile')
    if not icc:
        return im.convert('RGB')
    return ImageCms.profileToProfile(
        im.convert('RGB'),
        ImageCms.ImageCmsProfile(io.BytesIO(icc)),
        ImageCms.createProfile('sRGB'),
        outputMode='RGB',
    )

def srgb_to_lin(c):
    c = np.asarray(c, dtype=float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def lin_to_srgb(l):
    l = np.clip(l, 0.0, 1.0)
    return 255.0 * np.where(l <= 0.0031308, l * 12.92, 1.055 * (l ** (1.0 / 2.4)) - 0.055)

M_XYZ = np.array([
    [0.4124564, 0.3575761, 0.1804375],
    [0.2126729, 0.7151522, 0.0721750],
    [0.0193339, 0.1191920, 0.9503041],
])
WP = np.array([0.95047, 1.0, 1.08883])

def lin_to_lab_vec(lin):
    xyz = np.tensordot(lin, M_XYZ.T, axes=1) / WP
    eps = 216.0 / 24389.0
    kap = 24389.0 / 27.0
    f = np.where(xyz > eps, np.cbrt(xyz), (kap * xyz + 16.0) / 116.0)
    L = 116.0 * f[..., 1] - 16.0
    a = 500.0 * (f[..., 0] - f[..., 1])
    b = 200.0 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], axis=-1)

def de76(l1, l2): return float(np.linalg.norm(np.asarray(l1) - np.asarray(l2)))
def de_ab(l1, l2): return float(np.hypot(l1[1] - l2[1], l1[2] - l2[2]))
def chroma(lab): return float(np.hypot(lab[1], lab[2]))

def patch_stats(im, boxes):
    if isinstance(boxes, tuple):
        boxes = [boxes]
    arr = np.vstack([np.asarray(im.crop(b), dtype=float).reshape(-1, 3) for b in boxes])
    mean_srgb = arr.mean(0)
    lin_px = srgb_to_lin(arr)
    mean_lin = lin_px.mean(0)
    Y = float(0.2126729 * mean_lin[0] + 0.7151522 * mean_lin[1] + 0.0721750 * mean_lin[2])
    return dict(
        mean_srgb=mean_srgb,
        lin_srgb=lin_to_srgb(mean_lin),
        Y=Y,
        lab_s=lin_to_lab_vec(srgb_to_lin(mean_srgb)),
        lab_l=lin_to_lab_vec(mean_lin),
        lab_px=lin_to_lab_vec(lin_px),
        clip_pct=float(100.0 * (arr >= 254.5).any(1).mean()),
    )

def wayfair_crop_lin(fn):
    im = to_srgb(Image.open(os.path.join(REF, fn)))
    A = np.asarray(im, dtype=float)
    m = A.mean(2) < 235
    cols = np.where(m.mean(0) > 0.5)[0]; rows = np.where(m.mean(1) > 0.5)[0]
    crop = A[rows[0]+15:rows[-1]-15, cols[0]+15:cols[-1]-15]
    # PIC_L = 9ft = 274.32 cm along rows (per make_full_rugs.py: 2:3 ratio -> 6x9 ft)
    cm_per_px_y = (9.0 * 30.48) / (rows[-1] - rows[0])
    cm_per_px_x = (6.0 * 30.48) / (cols[-1] - cols[0])
    return srgb_to_lin(crop), cm_per_px_x, cm_per_px_y

def resample_lin_area(lin_img, out_h, out_w):
    """Downsample/resample float linear RGB image via area/box averaging (exact optical mixing)."""
    # Use PIL float per channel with BOX/LANCZOS or exact area averaging via PIL 'F' mode
    chans = []
    for c in range(3):
        im_f = Image.fromarray(lin_img[..., c].astype(np.float32), mode='F')
        im_r = im_f.resize((out_w, out_h), Image.BOX if (out_w < lin_img.shape[1] or out_h < lin_img.shape[0]) else Image.BICUBIC)
        chans.append(np.asarray(im_r, dtype=float))
    return np.stack(chans, axis=-1)

# Exact pinhole camera projection for toward_kitchen to find exact cm/px in X and Y at y_px=1317!
# Camera: loc=(2.05, -0.75, 1.55), target=(1.85, 4.2, 0.55), lens=22mm, sensor_fit=AUTO, res=(1200,1600)
# sensor_fit=AUTO -> max dim (1600) corresponds to sensor_width=36mm!
loc = np.array([2.05, -0.75, 1.55])
tgt = np.array([1.85, 4.2, 0.55])
fwd = tgt - loc; fwd /= np.linalg.norm(fwd)
up0 = np.array([0.0, 0.0, 1.0])
right = np.cross(fwd, up0); right /= np.linalg.norm(right)
up = np.cross(right, fwd)
f_px = (22.0 / 36.0) * 1600.0  # focal length in pixels

def img_to_floor(u, v, z=0.01):
    dx = (u - 600.0) / f_px
    dy = (800.0 - v) / f_px
    ray = fwd + dx * right + dy * up
    t = (z - loc[2]) / ray[2]
    return loc + t * ray

p_c = img_to_floor(300, 1317)
p_x = img_to_floor(301, 1317)
p_y = img_to_floor(300, 1318)
tk_cm_x = np.linalg.norm(p_x - p_c) * 100.0
tk_cm_y = np.linalg.norm(p_y - p_c) * 100.0
print(f"Exact camera geometry at toward_kitchen patch center (300,1317): {tk_cm_x:.3f} cm/px (X), {tk_cm_y:.3f} cm/px (Y), foreshortening={tk_cm_y/tk_cm_x:.2f}x")
# Plan view: ortho=5.6m on 1400px -> 0.400 cm/px? Wait: earlier we measured 0.323 x 0.319 cm/px directly from rug bbox! Let's verify on V5 plan!
tan_p = np.asarray(Image.open(os.path.join(V5, 'tan__plan__overcast.jpg')).convert('RGB'), float)
nav_p = np.asarray(Image.open(os.path.join(V5, 'navy__plan__overcast.jpg')).convert('RGB'), float)
ys, xs = np.where(np.abs(tan_p - nav_p).mean(2) > 15)
pl_cm_x = (7.5 * 30.48) / (xs.max() - xs.min() + 1)
pl_cm_y = (9.5 * 30.48) / (ys.max() - ys.min() + 1)
print(f"Exact plan__overcast rug scale: {pl_cm_x:.3f} cm/px (X), {pl_cm_y:.3f} cm/px (Y)")

PATCHES_TK = {
    'rug_lr':        [(210, 1270, 390, 1365), (790, 1270, 990, 1365)],
    'rug_cur':       (300, 1250, 420, 1310),
    'floor_fg':      (450, 1440, 750, 1580),
    'floor_fg_side': (120, 1440, 360, 1560),
    'wall_r':        (920, 560, 990, 780),
    'wall_l':        (20, 620, 95, 695),
    'ceiling_clean': (350, 130, 560, 230),
    'table':         (470, 830, 640, 880),
    'navy_cab':      (470, 700, 600, 760),
    'navy_sb':       (1110, 965, 1152, 1045),
    'seat_front':    (530, 1050, 640, 1100),
    'seat_side':     (350, 985, 415, 1015),
    'lantern':       (550, 490, 680, 560),
    'hotspot':       (520, 1490, 680, 1590),
}
PATCHES_P7 = {
    'floor_fg':      (600, 1800, 900, 1950),
    'floor_fg_side': (250, 1800, 500, 1950),
    'rug_cur':       (330, 1560, 520, 1620),
    'wall_r':        (1090, 650, 1200, 850),
    'wall_l':        (40, 780, 150, 940),
    'ceiling_clean': (600, 350, 900, 420),
    'table':         (560, 1090, 760, 1140),
    'navy_cab':      (690, 880, 760, 940),
    'navy_sb':       (1345, 1210, 1405, 1325),
    'seat_front':    (560, 1330, 680, 1380),
    'seat_side':     (455, 1220, 535, 1275),
    'lantern':       (700, 515, 840, 590),
}
PATCHES_AR = {
    'rug_all': [(170, 950, 360, 1045), (650, 1080, 780, 1170), (1170, 810, 1300, 900)],
    'floor_l': (40, 1050, 170, 1150),
    'foyer_w': (1040, 180, 1180, 360),
    'dining_w':(20, 300, 110, 500),
}
PATCHES_PLAN = {
    'rug_all': [(335, 360, 460, 460), (740, 360, 865, 460), (335, 935, 460, 1030), (740, 935, 865, 1030)],
    'floor_top': (450, 200, 750, 310),
}

# Wayfair full-res & resolution-matched linear resamples
wf_lin = {}
wf_lab = {}
for r in ['tan', 'gray', 'charcoal', 'navy']:
    lin_a, cx, cy = wayfair_crop_lin(f'{r}_0.jpg')
    wf_lin[r] = (lin_a, cx, cy)
    wf_lab[r] = lin_to_lab_vec(lin_a.reshape(-1, 3).mean(0))

def yarn_stats(label, lab_px):
    L, a, b = lab_px[:, 0], lab_px[:, 1], lab_px[:, 2]
    C = np.hypot(a, b)
    bm = b < np.median(b)
    fm = L > np.percentile(L, 85)
    print(f"  {label:30s}: L_mean={L.mean():4.1f} stdL={L.std():4.1f} | b_mean={b.mean():+5.1f} | "
          f"blue50%(L={L[bm].mean():4.1f},b={b[bm].mean():+5.1f},C={C[bm].mean():4.1f}) | "
          f"px(b<-10)={100*(b<-10).mean():5.1f}% px(b<-15)={100*(b<-15).mean():4.1f}% px(b>0)={100*(b>0).mean():4.1f}% | "
          f"fleck15%(L={L[fm].mean():4.1f},b={b[fm].mean():+5.1f})")

print("\n==========================================================================")
print("1. NAVY YARN/FLECK DISTRIBUTION: RESOLUTION-MATCHED WAYFAIR vs V3/V4/V5")
print("==========================================================================")
n_lin, n_cx, n_cy = wf_lin['navy']
# Resample navy_0 in linear light to match toward_kitchen patch (tk_cm_x, tk_cm_y) and plan patch (pl_cm_x, pl_cm_y)
out_w_tk = int(round(n_lin.shape[1] * n_cx / tk_cm_x))
out_h_tk = int(round(n_lin.shape[0] * n_cy / tk_cm_y))
out_w_pl = int(round(n_lin.shape[1] * n_cx / pl_cm_x))
out_h_pl = int(round(n_lin.shape[0] * n_cy / pl_cm_y))
print(f"  navy_0.jpg crop {n_lin.shape[1]}x{n_lin.shape[0]} ({n_cx:.3f}x{n_cy:.3f} cm/px) -> kitchen-matched {out_w_tk}x{out_h_tk}, plan-matched {out_w_pl}x{out_h_pl}")

n_tk_match = resample_lin_area(n_lin, out_h_tk, out_w_tk)
n_pl_match = resample_lin_area(n_lin, out_h_pl, out_w_pl)
# Also scale luminance of matched Wayfair to match V5 overcast mean Y so we compare chroma at equal lightness too!
v5_ov_n = Image.open(os.path.join(V5, 'navy__toward_kitchen__overcast.jpg')).convert('RGB')
v5_ov_Y = patch_stats(v5_ov_n, PATCHES_TK['rug_lr'])['Y']
wf_Y = (0.2126729*n_tk_match[...,0] + 0.7151522*n_tk_match[...,1] + 0.072175*n_tk_match[...,2]).mean()
n_tk_match_dim = n_tk_match * (v5_ov_Y / wf_Y)

yarn_stats("WF navy_0 full-res", lin_to_lab_vec(n_lin.reshape(-1, 3)))
yarn_stats("WF navy_0 kitchen-matched", lin_to_lab_vec(n_tk_match.reshape(-1, 3)))
yarn_stats("WF navy_0 kit-match + ov-dim", lin_to_lab_vec(n_tk_match_dim.reshape(-1, 3)))
yarn_stats("WF navy_0 plan-matched", lin_to_lab_vec(n_pl_match.reshape(-1, 3)))
for lt in ['sunny', 'overcast', 'evening']:
    for ver, folder in [('V3', V3), ('V4', V4), ('V5', V5)]:
        im = Image.open(os.path.join(folder, f'navy__toward_kitchen__{lt}.jpg')).convert('RGB')
        yarn_stats(f"{ver} kitchen/{lt}", patch_stats(im, PATCHES_TK['rug_lr'])['lab_px'])
for ver, folder in [('V3', V3), ('V4', V4), ('V5', V5)]:
    im = Image.open(os.path.join(folder, 'navy__across_room__evening.jpg')).convert('RGB')
    yarn_stats(f"{ver} across/evening", patch_stats(im, PATCHES_AR['rug_all'])['lab_px'])
for ver, folder in [('V3', V3), ('V4', V4), ('V5', V5)]:
    im = Image.open(os.path.join(folder, 'navy__plan__overcast.jpg')).convert('RGB')
    yarn_stats(f"{ver} plan/overcast", patch_stats(im, PATCHES_PLAN['rug_all'])['lab_px'])

# Save 4-panel visual crop: kitchen-matched WF (dimmed to overcast) | V3 | V4 | V5 (overcast)
wf_dim_im = Image.fromarray(lin_to_srgb(n_tk_match_dim).astype(np.uint8))
# crop 200x100 from center of wf_dim_im
cw, ch = wf_dim_im.size
c0 = wf_dim_im.crop((cw//2-100, ch//2-50, cw//2+100, ch//2+50)).resize((300, 150), Image.NEAREST)
c3 = Image.open(os.path.join(V3, 'navy__toward_kitchen__overcast.jpg')).crop((790, 1265, 990, 1365)).resize((300, 150), Image.NEAREST)
c4 = Image.open(os.path.join(V4, 'navy__toward_kitchen__overcast.jpg')).crop((790, 1265, 990, 1365)).resize((300, 150), Image.NEAREST)
c5 = Image.open(os.path.join(V5, 'navy__toward_kitchen__overcast.jpg')).crop((790, 1265, 990, 1365)).resize((300, 150), Image.NEAREST)
strip = Image.new('RGB', (1200, 150))
for idx, c in enumerate([c0, c3, c4, c5]):
    strip.paste(c, (idx*300, 0))
strip.save(os.path.join(OUT_DIR, '_navy_v3_v4_v5_matched.jpg'), quality=95)

print("\n==========================================================================")
print("2. ALL 4 RUGS: V3 vs V4 vs V5 (Lab, C*, dEab vs WF, L* spacing, char-navy dE)")
print("==========================================================================")
for view, lt_list, box_rug in [
    ('toward_kitchen', ['sunny', 'overcast', 'evening'], PATCHES_TK['rug_lr']),
    ('across_room', ['sunny', 'overcast', 'evening'], PATCHES_AR['rug_all']),
    ('plan', ['overcast'], PATCHES_PLAN['rug_all']),
]:
    for lt in lt_list:
        print(f"\n--- {view} / {lt} ---")
        for ver, folder in [('V3', V3), ('V4', V4), ('V5', V5)]:
            labs = {}
            parts = []
            for r in ['tan', 'gray', 'charcoal', 'navy']:
                im = Image.open(os.path.join(folder, f'{r}__{view}__{lt}.jpg')).convert('RGB')
                st = patch_stats(im, box_rug)
                labs[r] = st['lab_l']
                L, a, b = st['lab_l']
                parts.append(f"{r[:4]}({L:4.1f},{a:+4.1f},{b:+5.1f} C={chroma(st['lab_l']):4.1f} dEab={de_ab(st['lab_l'], wf_lab[r]):3.1f})")
            cn_de = de76(labs['charcoal'], labs['navy'])
            cn_ab = de_ab(labs['charcoal'], labs['navy'])
            span = labs['tan'][0] - labs['navy'][0]
            gaps = f"{labs['tan'][0]-labs['gray'][0]:.1f}/{labs['gray'][0]-labs['charcoal'][0]:.1f}/{labs['charcoal'][0]-labs['navy'][0]:.1f}"
            print(f"  {ver}: " + " | ".join(parts))
            print(f"      span={span:4.1f} ({gaps}) | char-navy dE={cn_de:4.1f} (dEab={cn_ab:4.1f}, dL={labs['charcoal'][0]-labs['navy'][0]:+.1f})")

print("\n==========================================================================")
print("3. ROOM MATERIALS & HIGHLIGHTS: photo_7 vs V3 vs V4 vs V5")
print("==========================================================================")
P7 = to_srgb(Image.open(os.path.join(REF, 'room/photo_7.jpg')))
p7s = {k: patch_stats(P7, b) for k, b in PATCHES_P7.items()}
ims_ov = {v: Image.open(os.path.join(f, 'current__toward_kitchen__overcast.jpg')).convert('RGB') for v, f in [('V3',V3),('V4',V4),('V5',V5)]}
ims_su = {v: Image.open(os.path.join(f, 'current__toward_kitchen__sunny.jpg')).convert('RGB') for v, f in [('V3',V3),('V4',V4),('V5',V5)]}
ims_ev = {v: Image.open(os.path.join(f, 'current__toward_kitchen__evening.jpg')).convert('RGB') for v, f in [('V3',V3),('V4',V4),('V5',V5)]}

for k in ['floor_fg', 'floor_fg_side', 'rug_cur', 'wall_r', 'wall_l', 'ceiling_clean', 'table', 'navy_cab', 'navy_sb', 'seat_front', 'seat_side', 'lantern']:
    ps = p7s[k]
    d3 = de76(ps['lab_s'], patch_stats(ims_ov['V3'], PATCHES_TK[k])['lab_s'])
    d4 = de76(ps['lab_s'], patch_stats(ims_ov['V4'], PATCHES_TK[k])['lab_s'])
    r5 = patch_stats(ims_ov['V5'], PATCHES_TK[k])
    d5 = de76(ps['lab_s'], r5['lab_s'])
    r5s = patch_stats(ims_su['V5'], PATCHES_TK[k])['mean_srgb'].round(0).astype(int).tolist()
    r5e = patch_stats(ims_ev['V5'], PATCHES_TK[k])['mean_srgb'].round(0).astype(int).tolist()
    print(f"  {k:14s}: V5_Ov={str(r5['mean_srgb'].round(0).astype(int).tolist()):14s} dE V3={d3:4.1f} V4={d4:4.1f} V5={d5:4.1f} | V5_Su={str(r5s):14s} V5_Ev={str(r5e):14s}")

# Floor R/B in V5
for lt, im in [('overcast', ims_ov['V5']), ('sunny', ims_su['V5']), ('evening', ims_ev['V5'])]:
    rgb = patch_stats(im, PATCHES_TK['floor_fg_side'])['mean_srgb']
    print(f"  V5 floor_fg_side {lt:8s}: sRGB={rgb.round(1).tolist()} R/B={rgb[0]/max(rgb[2],1):.2f}")

# Clipping & evening hotspot
print("\n  Highlights & hotspot:")
for ver, folder in [('V3', V3), ('V4', V4), ('V5', V5)]:
    ev_tk = Image.open(os.path.join(folder, 'gray__toward_kitchen__evening.jpg')).convert('RGB')
    ov_tk = Image.open(os.path.join(folder, 'gray__toward_kitchen__overcast.jpg')).convert('RGB')
    su_ar = Image.open(os.path.join(folder, 'gray__across_room__sunny.jpg')).convert('RGB')
    hs = patch_stats(ev_tk, PATCHES_TK['hotspot'])['lab_s'][0]
    fs = patch_stats(ev_tk, PATCHES_TK['floor_fg_side'])['lab_s'][0]
    lo = patch_stats(ov_tk, (500, 440, 720, 610))['clip_pct']
    le = patch_stats(ev_tk, (500, 440, 720, 610))['clip_pct']
    foy = patch_stats(su_ar, PATCHES_AR['foyer_w'])
    print(f"    {ver}: ev_hotspot L*={hs:.1f} vs side {fs:.1f} (dL={hs-fs:.1f}) | lantern clip% ov={lo:.1f}% ev={le:.1f}% | AR_su foyer={foy['mean_srgb'].round(0).astype(int).tolist()} clip={foy['clip_pct']:.1f}%")
