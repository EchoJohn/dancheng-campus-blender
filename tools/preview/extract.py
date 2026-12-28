# SPDX-License-Identifier: GPL-3.0-only
"""Read the active, saved campus scene, preserving mesh instances and slot overrides.
Run in Blender with automatic scripts disabled. Never saves the .blend file.
"""
import json
from pathlib import Path
import sys

import bpy
import numpy as np

dest = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
dest.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
bpy.context.view_layer.update()


def read(items, attr, dtype, components):
    a = np.empty(len(items) * components, dtype=dtype)
    items.foreach_get(attr, a)
    return a.reshape(-1, components) if components > 1 else a


def rgb(material):
    def encode(x):
        x = max(0, min(x, 1))
        return round(255 * (x * 12.92 if x <= 0.0031308 else 1.055*x**(1/2.4) - .055))
    return [encode(x) for x in material.diffuse_color[:3]]


materials = sorted(bpy.data.materials, key=lambda m: m.name)
colors = [[m.name, rgb(m), m.get('PBR', '')] for m in materials]
ids = {m: i for i, m in enumerate(materials)}
meshes = {}
objects = []
for ob in sorted(scene.objects, key=lambda o: o.name):
    # The city outside the model base is a separate collection instance.
    if ob.type != 'MESH' or ob.hide_render or ob.name.startswith('无缝背景'):
        continue
    root = ob
    while root.parent:
        root = root.parent
    area = ('street' if root.name == '定位 · 校园路' else
            'north' if root.name.startswith('定位 · 一高') else
            'south' if root.name.startswith('定位 · 一中') else 'base')
    mesh = ob.data
    if mesh.name not in meshes:
        idx = len(meshes)
        meshes[mesh.name] = idx
        vertices = read(mesh.vertices, 'co', np.float32, 3)
        mesh.calc_loop_triangles()
        triangles = read(mesh.loop_triangles, 'vertices', np.int32, 3)
        face_ids = read(mesh.loop_triangles, 'polygon_index', np.int32, 1)
        slots = read(mesh.polygons, 'material_index', np.int32, 1)[face_ids]
        np.savez(dest / f'{idx:04d}.npz', v=vertices, f=triangles, s=slots.astype(np.uint16))
    objects.append(dict(name=ob.name, mesh=meshes[mesh.name], area=area,
                        anchor=ob.parent.name if ob.parent else '',
                        slots=[ids[s.material] for s in ob.material_slots],
                        matrix=[list(row) for row in ob.matrix_world][:3]))
assert len(objects) > 9000 and {o['area'] for o in objects} == {'north', 'south', 'street', 'base'}
manifest = dict(meshes=list(meshes), objects=objects, colors=colors)
(dest/'scene.json').write_text(json.dumps(manifest, ensure_ascii=False), encoding='utf-8')
print(f'{len(objects)} campus objects, {len(meshes)} unique meshes, {len(colors)} material colors.')
