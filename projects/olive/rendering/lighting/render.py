import mitsuba as mi, numpy as np, json, sys, time, glob

mi.set_variant("metal_ad_rgb")
T = mi.ScalarTransform4f


def pt(p):
    return (np.array(p) * 0.0254).tolist()


def rgb(c):
    return dict(type="rgb", value=c)


def look(a, b):
    return T.look_at(origin=pt(a), target=pt(b), up=[0, 0, 1])


w, spp = map(int, sys.argv[1:3])
scene = dict(
    type="scene",
    integrator=dict(type="path", max_depth=7, hide_emitters=True),
    sensor=dict(
        type="perspective",
        fov=76.094,
        fov_axis="x",
        to_world=look([57, 10, 57], [124, 103, 43]),
        film=dict(
            type="hdrfilm", width=w, height=w * 3 // 4, filter=dict(type="gaussian")
        ),
    ),
)
colors = json.load(open("colors.json"))
colors.update(
    white=[0.73, 0.72, 0.7],
    case=[0.8, 0.8, 0.8],
    mat20=[0.46, 0.128, 0.06],
    mat27=[0.98, 0.98, 0.97],
)
for path in glob.glob("*.ply"):
    name = path[:-4]
    if name in ["oak", "end", "floor"]:
        bsdf = dict(
            type="roughplastic",
            alpha=0.13,
            int_ior=1.5,
            diffuse_reflectance=dict(
                type="bitmap", filename="floor.jpg" if name == "floor" else "satin.jpg"
            ),
        )
    elif name == "brass":
        bsdf = dict(
            type="roughconductor",
            eta=rgb([0.74, 0.87, 1.12]),
            k=rgb([1.48, 1.05, 0.62]),
            alpha=0.14,
        )
    else:
        bsdf = dict(type="diffuse", reflectance=rgb(colors[name]))
    smooth = name in ["mat20", "mat21", "mat9"]
    if smooth:
        path = "lighting/" + path
        if name == "mat20":
            bsdf = dict(
                type="principled",
                base_color=rgb([0.407, 0.099, 0.036]),
                roughness=0.76,
                sheen=0.27,
                specular=0.21,
            )
        else:
            bsdf = dict(
                type="roughplastic",
                alpha=0.48,
                int_ior=1.14 if name == "mat9" else 1.41,
                diffuse_reflectance=rgb(
                    [0.023, 0.015, 0.012] if name == "mat9" else colors[name]
                ),
            )
    scene[name] = dict(
        type="ply",
        filename=path,
        face_normals=not smooth,
        bsdf=dict(type="twosided", bsdf=bsdf),
    )
scene["seal"] = dict(
    type="cube",
    to_world=T.translate(pt([85, 65, 96])) @ T.scale(pt([92, 72, 0.7])),
    bsdf=dict(type="diffuse", reflectance=rgb([0.72, 0.7, 0.66])),
)


from lights import cards, spots
from pathlib import Path
from PIL import Image

out = Path("lighting")


def emitter(k, col):
    if k in cards:
        a, b, x, y = cards[k]
        return dict(
            type="rectangle",
            to_world=look(a, b) @ T.scale([x * 0.0127, y * 0.0127, 1]),
            emitter=dict(type="area", radiance=rgb(col)),
        )
    a, b, angle, beam = spots[int(k[1:])]
    d = np.subtract(b, a)
    return dict(
        type="spot",
        to_world=look(a + 3 * d / np.linalg.norm(d), b),
        cutoff_angle=angle,
        beam_width=beam,
        intensity=rgb(col),
    )


def draw(config, samples):
    solver = mi.load_dict(config)
    acc = 0
    for i in range(0, samples, 32):
        count = min(samples - i, 32)
        acc += np.array(mi.render(solver, spp=count, seed=i)) * count
    return acc / samples


if sys.argv[3] != "studio" and sys.argv[3] != "basis":
    from views import render_view
    render_view(scene, sys.argv[3], w, spp, draw, look, rgb, T, pt)
    sys.exit()

keys = list(cards) + ["s" + str(i) for i in range(len(spots))]
if sys.argv[3] == "basis":
    for k in keys:
        if (out / (k + ".npy")).exists():
            continue
        a = draw(dict(scene, source=emitter(k, [1.0, 1.0, 1.0])), spp)
        print(k, a.mean(), flush=True)
        np.save(out / (k + ".npy"), a)
else:
    t = time.time()
    weights = json.load(open("lighting/" + sys.argv[3] + ".json"))
    a = 0
    # Separate studio sources into passes to keep fill cards out of the beam paths.
    second = {"topright", "topback", "floor", "chairkey", "desk", "door", "glance"}
    for group, portion in [
        (set(cards) - second, 0.43),
        (second, 0.31),
        ([k for k in weights if k.startswith("s") and k[1:].isdigit()], 0.26),
    ]:
        lamps = {k: emitter(k, v) for k, v in weights.items() if k in group}
        if lamps:
            a += draw(dict(scene, **lamps), int(portion * spp))
    scene["integrator"] = dict(type="path", max_depth=1)
    scene["forest"] = dict(
        type="envmap",
        filename="forest.exr",
        scale=0.26,
        to_world=T.rotate([1, 0, 0], 90),
    )
    a += draw(scene, 16)
    np.save(out / (sys.argv[3] + ".npy"), a)
    print("seconds", time.time() - t)
