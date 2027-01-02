"""Rebuild site photography from the Sculta wall and measured room meshes."""

import os
from pathlib import Path
import subprocess
import sys
from PIL import Image

os.chdir(Path(__file__).resolve().parent)
views = {
    "studio": ("cabinet-studio", 2304, 1200),
    "desk": ("desk-context", 1536, 1200),
    "bench": ("open-bench", 1024, 1120),
    "counter": ("counter-underside", 160, 1066),
    "base": ("standing-base", 160, 1000),
    "slab": ("finished-slab", 160, 1000),
    "corner": ("corner-closeup", 160, 1000),
    "edge": ("underside-profile", 160, 1000),
}


def encode(view):
    asset, _, height = views[view]
    with Image.open(f"lighting/{view}.png") as image:
        if image.size != (1600, height):
            raise ValueError(f"Unexpected {view} dimensions {image.size}")
        image.save(asset + ".tmp.webp", quality=95, method=6)
    os.replace(asset + ".tmp.webp", asset + ".webp")


if __name__ == "__main__":
    requested = sys.argv[1:] or list(views)
    if set(requested) - views.keys():
        sys.exit("Available views: " + ", ".join(views))
    subprocess.run(["node", "wall.mjs"], check=True)
    subprocess.run([sys.executable, "panels.py"], check=True)
    for view in requested:
        subprocess.run(
            [sys.executable, "lighting/render.py", "1600", str(views[view][1]), view],
            check=True,
        )
        subprocess.run([sys.executable, "lighting/finish.py", view], check=True)
        encode(view)
