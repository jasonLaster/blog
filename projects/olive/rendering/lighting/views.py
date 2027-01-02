import json
import numpy as np
from pathlib import Path


def render_view(scene, name, width, samples, draw, look, rgb, T, pt):
    sensor = scene["sensor"]
    colors = json.load(open("context/colors.json"))
    textures = {
        "mat8": "context/slab.jpg",
        "mat26": "context/art.jpg",
        "counter": "satin.jpg",
    }
    colors["mat2"] = colors["mat4"] = [0.034, 0.04, 0.019]
    colors["mat10"] = [0.075, 0.095, 0.105]

    def mesh(key):
        bsdf = dict(type="diffuse", reflectance=rgb(colors[key]))
        if key in textures:
            bsdf["reflectance"] = dict(type="bitmap", filename=textures[key])
        scene["extra_" + key] = dict(
            type="ply",
            filename="context/" + key + ".ply",
            face_normals=True,
            bsdf=dict(type="twosided", bsdf=bsdf),
        )

    def card(key, pos, target, size, power):
        scene[key] = dict(
            type="rectangle",
            to_world=look(pos, target) @ T.scale(pt([size, size, 1])),
            emitter=dict(type="area", radiance=rgb(np.array([1, 0.94, 0.86]) * power)),
        )

    if name in ("counter", "slab", "edge", "corner", "base"):
        scene = dict(sensor=sensor, integrator=scene["integrator"])
        sensor.pop("fov")
        sensor.pop("fov_axis")
        sensor.update(
            type="orthographic",
            to_world=look([63, -4, -45], [129, 97, 35]) @ T.scale(1.778),
        )
        sensor["film"]["height"] = width * 2 // 3
        if name == "counter":
            mesh("counter")
        else:
            camera, target, span = {
                "base": ([116, 47, 57], [23, 93, 14], 85),
                "slab": ([100, 28, 95], [23, 93, 28], 92),
                "edge": ([90, 40, -1], [23, 93, 28], 90),
                "corner": ([66, 46, 40], [38, 64, 28], 26),
            }[name]
            sensor.update(to_world=look(camera, target) @ T.scale(span * 0.0127))
            sensor["film"]["height"] = width * 5 // 8
            mesh("mat7" if name=="base" else "mat8")

        scene["ambient"] = dict(type="constant", radiance=rgb([0.38, 0.35, 0.32]))
        scene["key"] = dict(
            type="directional",
            direction=[0.45, -0.55, -1 if name in ("slab", "corner", "base") else 0.42],
            irradiance=rgb([2.2, 2.1, 2.0]),
        )
    else:
        for key in colors:
            if key != "counter":
                mesh(key)
        if name == "bench":
            sensor.update(fov=58.72, to_world=look([107, 30, 43], [161, 32.25, 15]))
            sensor["film"]["height"] = width * 7 // 10
            card("key", [92, 70, 65], [155, 30, 16], 30, 3.9)
            card("fill", [89, 9, 35], [156, 32, 12], 18, 1.8)
            card("glass", [169, 34, 60], [135, 35, 25], 23, 3)
        else:
            sensor.update(to_world=look([151, 35, 57], [28, 96, 47]))
            card("key", [91, 43, 79], [24, 91, 30], 32, 3.8)
            card("fill", [55, 8, 53], [27, 89, 45], 25, 2.6)
            card("glass", [42, 143, 57], [42, 91, 57], 24, 5)
            for y in [67, 119]:
                scene["sconce" + str(y)] = dict(
                    type="spot",
                    to_world=look([4, y, 53.5], [2, y, 26]),
                    cutoff_angle=64,
                    beam_width=26,
                    intensity=rgb([0.33, 0.24, 0.13]),
                )
        radiance = draw(scene, samples)
        scene = {
            k: v
            for k, v in scene.items()
            if not isinstance(v, dict) or v["type"] not in ("spot", "rectangle")
        }
        scene["integrator"] = dict(type="path", max_depth=1)
        scene["forest"] = dict(
            type="envmap",
            filename="forest.exr",
            scale=0.26,
            to_world=T.rotate([1, 0, 0], 90),
        )
        np.save(Path("lighting") / (name + ".npy"), radiance + draw(scene, 16))
        return
    scene["integrator"] = dict(type="path", max_depth=5)
    np.save(Path("lighting") / (name + ".npy"), draw(scene, samples))
