import hashlib, json, struct, pathlib

root = pathlib.Path("../../ikea_room")
raw = (root / "office.glb").read_bytes()
if hashlib.sha256(raw).hexdigest() != "122f667554df7454913ad286638e7d373d85b88fd96b4c8aa29c988bf77f18da":
    raise ValueError("Room export changed. Review node and material IDs before extracting.")
end = 20 + struct.unpack_from("<I", raw, 12)[0]
j = json.loads(raw[20:end])
buf = raw[end + 8 :]

import numpy as np
from scipy.spatial.transform import Rotation
from PIL import Image
import io


def read(k):
    a = j["accessors"][k]
    v = j["bufferViews"][a["bufferView"]]
    return np.frombuffer(
        buf,
        {5126: "f", 5123: "H", 5125: "I", 5121: "B"}[a["componentType"]],
        count=a["count"] * {"SCALAR": 1, "VEC3": 3, "VEC2": 2}[a["type"]],
        offset=v.get("byteOffset", 0) + a.get("byteOffset", 0),
    ).reshape(a["count"], -1)


def xform(n):
    a = np.eye(4)
    a[:3, :3] = Rotation.from_quat(
        n.get("rotation", [0, 0, 0, 1])
    ).as_matrix() @ np.diag(n.get("scale", [1] * 3))
    a[:3, 3] = n.get("translation", [0] * 3)
    return a


world = {}


def walk(i, M):
    n = j["nodes"][i]
    world[i] = M @ xform(n)
    for k in n.get("children", []):
        walk(k, world[i])


for i in j["scenes"][0]["nodes"]:
    walk(i, np.eye(4))
for i, name in [(3, "slab"), (7, "art")]:
    v = j["bufferViews"][j["images"][i]["bufferView"]]
    start = v["byteOffset"]
    Image.open(io.BytesIO(buf[start : start + v["byteLength"]])).convert("RGB").save(
        "context/" + name + ".jpg", quality=97
    )
groups = {}
colors = {}


def add(name, v, f, uv):
    if name not in groups:
        groups[name] = [[], [], []]
    vs, fs, us = groups[name]
    fs.append(f + sum(len(q) for q in vs))
    vs.append(v)
    us.append(uv)


for i in [
    *range(1, 5),
    *range(13, 23),
    *range(33, 39),
    *range(53, 70),
    *range(71, 92),
    *range(135, 205),
    *range(210, 216),
    *range(317, 327),
    *range(380, 388),
]:
    n = j["nodes"][i]
    if "mesh" not in n:
        continue
    for p in j["meshes"][n["mesh"]]["primitives"]:
        a = p["attributes"]
        pos = read(a["POSITION"])
        M = world[i]
        v = pos @ M[:3, :3].T + M[:3, 3]
        v = v[:, [0, 2, 1]] * [1, -1, 1]
        mat = j["materials"][p["material"]]["pbrMetallicRoughness"]
        name = "mat" + str(p["material"])
        name = "counter" if i >= 317 else name
        colors[name] = mat.get("baseColorFactor", [0.55, 0.32, 0.14])[:3]
        add(
            name,
            v,
            read(p["indices"]).reshape(-1, 3).astype(int),
            read(a["TEXCOORD_0"]) if "TEXCOORD_0" in a else np.zeros((len(v), 2)),
        )
for name, (vs, fs, us) in groups.items():
    v = np.vstack(vs)
    f = np.vstack(fs)
    uv = np.vstack(us)
    with open("context/" + name + ".ply", "wb") as out:
        out.write(
            f"ply\nformat binary_little_endian 1.0\nelement vertex {len(v)}\nproperty float x\nproperty float y\nproperty float z\nproperty float u\nproperty float v\nelement face {len(f)}\nproperty list uchar int vertex_indices\nend_header\n".encode()
        )
        out.write(np.c_[v, uv].astype("f").tobytes())
        t = np.empty(len(f), dtype=[("n", "u1"), ("ids", "i4", 3)])
        t["n"] = 3
        t["ids"] = f
        out.write(t.tobytes())
json.dump(colors, open("context/colors.json", "w"))
