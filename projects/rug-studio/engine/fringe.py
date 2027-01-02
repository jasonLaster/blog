"""Short cut warp on Molly and bundles of knotted jute on Waville.

Dimensions include the ends. Strand length, knot spacing and yarn tint are
estimates taken from the corresponding face and detail photographs.
"""
from math import cos, sin, tau, exp
from random import Random

import bpy
import room


def add(key, width, body, thick, length):
    jute = key == 'waville'
    random = Random(47625 if jute else 32366)
    rand = random.uniform
    cx, cy = room.TABLE_C
    verts, faces, colors = [], [], []
    base = (.5663, .1178, .0851) if jute else (.535, .409, .293)
    palette = [room.principled(f'{key} thread {i}', tuple(x * k for x in base),
                               rough=.93, spec=.11, sheen=.11)
               for i, k in enumerate((.74, .88, .97, 1.03, 1.12, 1.24))]
    count = round(width / (.036 if jute else .0034))
    pitch = (width - .012) / count
    ring = [(cos(tau*i/6), sin(tau*i/6)) for i in range(6)]
    phases = (0, .075, .15, .23, .35, .52, .72, .91, 1) if jute else (0, .25, .60, .92, 1)
    for end in (-1, 1):
        for i in range(count):
            center = -width/2 + .006 + pitch*(i+.5)
            lean = rand(-.15, .15) * length
            reach = rand(.81, .97)
            threads = 8 if jute else 1
            for t in range(threads):
                first = len(verts)
                spread = (t - (threads - 1)/2) / threads
                drift = rand(-.10, .10)*length
                wave = rand(0, tau)
                strand = min(.992, reach + rand(-.055,.055)) * length
                radius = rand(.00181, .00238) if jute else rand(.00108, .00156)
                col = random.choice([0,1,1,2,2,3,3,4,4,5])
                for j,u in enumerate(phases):
                    knot = exp(-((u-.15)/.075)**2) if jute else 0
                    r = radius * (1 + .42*knot - .45*(u==1))
                    offset = spread*pitch*(.91 - .44*knot + .16*u)
                    x = center + offset + lean*u + drift*u*u + .6*radius*sin(wave + u*7)
                    x = max(-width/2+r, min(width/2-r, x))
                    y = cy + end*(body/2 - .0019*(1-u) + u*strand)
                    z = r + .00032 + max(0,thick*.53-radius)*(1-u)**4
                    z += knot*.0022 + radius*.45*(1 + sin(wave + u*10))
                    for a,b in ring:
                        verts.append((cx+x+r*a, y, z+r*b))
                    if j:
                        p = first + (j-1)*6
                        for a in range(6):
                            b = (a+1)%6
                            quad = (p+a, p+a+6, p+b+6, p+b)
                            faces.append(quad if end==1 else quad[::-1])
                            colors.append(col)
                cap = tuple(range(len(verts)-6, len(verts)))
                faces.append(cap[::-1] if end==1 else cap)
                colors.append(col)
    mesh = bpy.data.meshes.new('rug_fringe')
    mesh.from_pydata(verts, [], faces)
    for mat in palette:
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index', colors)
    mesh.polygons.foreach_set('use_smooth', [True]*len(faces))
    mesh.update()
    return room._link(bpy.data.objects.new('rug_fringe', mesh))
