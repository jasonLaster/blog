import json, numpy as np

groups = {}
colors = {}


def add(name, v, f, uv):
    if name not in groups:
        groups[name] = [[], [], []]
    vs, fs, us = groups[name]
    fs.append(f + sum(len(q) for q in vs))
    vs.append(v)
    us.append(uv)


for p in json.load(open("wall.json")):
    v = np.array(p["v"])
    f = np.array([[t[0], t[k], t[k + 1]] for t in p["f"] for k in range(1, len(t) - 1)])
    name = p["mat"]
    uv = v[:, [1, 0]] if name == "end" else v[:, :2]
    add(name, v * 0.0254, f, (uv + v[:, 2:3] * [0, 1]) / 45)
for name, (vs, fs, us) in groups.items():
    v = np.vstack(vs)
    f = np.vstack(fs)
    uv = np.vstack(us)
    with open(name + ".ply", "wb") as out:
        out.write(
            f"ply\nformat binary_little_endian 1.0\nelement vertex {len(v)}\nproperty float x\nproperty float y\nproperty float z\nproperty float u\nproperty float v\nelement face {len(f)}\nproperty list uchar int vertex_indices\nend_header\n".encode()
        )
        out.write(np.c_[v, uv].astype("f").tobytes())
        t = np.empty(len(f), dtype=[("n", "u1"), ("ids", "i4", 3)])
        t["n"] = 3
        t["ids"] = f
        out.write(t.tobytes())
