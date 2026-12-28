# SPDX-License-Identifier: GPL-3.0-only
"""Write an overview and a detailed colored glTF, plus a binary STL for GitHub."""
from collections import defaultdict
from pathlib import Path
import gzip
import hashlib
import json
import struct
import sys

import numpy as np

CREDIT = ('Dancheng Campus | EchoJohn and contributors | CC BY-NC-SA 4.0 | '
          'https://creativecommons.org/licenses/by-nc-sa/4.0/ | '
          'https://github.com/EchoJohn/dancheng-campus-blender')
ROOT = Path(__file__).resolve().parents[2]
GEO = ROOT / 'docs/model'


def relief(folder):
    # Millimetre-thin paint is invisible in an untextured STL. Represent a few
    # court boundaries with a shallow bevel. These are marks on the display
    # model, and do not move the actual web or Blender playing surfaces.
    pieces = []

    def ridge(xy, width=.36, height=.25, ground=.026):
        xy = np.array(xy, dtype=float)
        edges = np.roll(xy, -1, axis=0)-xy
        normal = np.c_[edges[:, 1], -edges[:, 0]]
        normal /= np.linalg.norm(normal, axis=1, keepdims=True)
        side = (normal+np.roll(normal, 1, axis=0)) * .5
        side /= np.maximum(.5, np.sum(side*side, axis=1, keepdims=True))
        sections = [np.column_stack([xy+side*delta, np.full(len(xy), ground+z)])
                    for delta, z in [(-width, -.07), (0., height), (width, -.07)]]
        for outer, inner in zip(sections, sections[1:] + sections[:1]):
            a, b = outer, np.roll(outer, -1, axis=0)
            c, d = np.roll(inner, -1, axis=0), inner
            pieces.extend((np.stack([a, d, b], axis=1), np.stack([b, d, c], axis=1)))

    def rect(x, y, dx, dy, width=.23, height=.20):
        a, b = dx*.5, dy*.5
        ridge([(x-a, y-b), (x+a, y-b), (x+a, y+b), (x-a, y+b)], width, height)

    for x, a, b, r in [(-53.5, 432.194695, 347.805305, 36.5),
                        (-39.26, -204.40, -204.4-(200-np.pi*37.95), 37.65)]:
        for radius in [r, r+4*1.22, r+8*1.22]:
            ring = [(x+radius*np.cos(t), cy+radius*np.sin(t))
                    for cy, begin in [(a, 0), (b, np.pi)]
                    for t in np.linspace(begin, begin+np.pi, 49)]
            ridge(ring, .44, .38)
    rect(-53.5, 390, 68, 96, .36, .30)
    ridge([(-53.5+9.15*np.cos(t), 390+9.15*np.sin(t))
           for t in np.linspace(0, 2*np.pi, 32, endpoint=False)], .31, .28)
    for x, y, z, dx, dy in np.load(folder/'courts.npy'):
        rect(x, y, dx, dy, .32, .32)
    rect(-.58, -21.47, 221.5, 16.96, .35, .24)
    return np.vstack(pieces).astype('f')


def write_stl(folder):
    tri = np.vstack([np.load(folder/'native.npy'), relief(folder)])
    # Suppress coincident facets, including ones with the opposite winding.
    vertices, ids = np.unique(tri.reshape(-1, 3), axis=0, return_inverse=True)
    _, unique = np.unique(np.sort(ids.reshape(-1, 3), axis=1), axis=0, return_index=True)
    tri = tri[np.sort(unique)]
    a, b, c = tri.transpose(1, 0, 2)
    n = np.cross(b-a, c-a)
    d = np.linalg.norm(n, axis=1)
    ok = d > .0000002
    val = np.zeros(ok.sum(), dtype=[('n', '<3f4'), ('v', '<(3,3)f4'), ('attr', '<u2')])
    val['n'] = n[ok] / d[ok, None]
    val['v'] = tri[ok]
    assert np.isfinite(val['v']).all() and val.dtype.itemsize == 50
    path = GEO/'campus.stl'
    header = b'Dancheng Campus | EchoJohn and contributors | CC BY-NC-SA 4.0 | metres'
    with path.open('wb') as f:
        f.write(header.ljust(80, b' '))
        f.write(struct.pack('<I', len(val)))
        f.write(val.tobytes())
    assert path.stat().st_size == 84+len(val)*50 < 9_900_000
    print('STL', len(val), 'triangles', path.stat().st_size, 'bytes')


def chunks(model, lite):
    v, f = model['v'], model['f']
    rgb, kinds = model['rgb'], model['surface']
    pieces = defaultdict(list)
    i = j = 0
    for n, m, area, plant in model['batches']:
        p, q = v[i:i+n], f[j:j+m]-i
        colors, flags = rgb[i:i+n], kinds[i:i+n]
        i += n
        j += m
        if lite and not plant and area:
            a, b, c = p[q].transpose(1, 0, 2)
            cross = np.cross(b-a, c-a)
            shape = np.linalg.norm(cross, axis=1)*.5
            material = flags[q[:, 0]]
            keep = ((shape > .92) | ((material == 10) & (shape > .004)) |
                    ((material == 5) & (shape > .026)) |
                    ((material == 2) & (shape > .44)) |
                    ((shape > .55) & (np.abs(cross[:, 2]) > shape*1.93)))
            flat = (np.abs(cross[:, 2]) > shape*1.97)
            keep |= (flat & (a[:, 2] > -.20) & (a[:, 2] < .27) & (shape > .05))
            keep |= (material == 6) & (shape > .007)
            if not keep.any():
                continue
            ids, indices = np.unique(q[keep].ravel(), return_inverse=True)
            p, q = p[ids], indices.reshape(-1, 3)
            colors, flags = colors[ids], flags[ids]
        pos = p.mean(axis=0)
        key = (int(area), int(plant), int(pos[1]//85), int(pos[0]//95))
        pieces[key].append((p, q, colors, flags))
    assert i == len(v) and j == len(f)
    for key, rows in sorted(pieces.items()):
        # Pack nearby objects together for inexpensive frustum culling.
        tiles = []
        total = 0
        for p, q, c, f in sorted(rows, key=lambda row: -len(row[0])):
            if total + len(p) > 64000:
                yield key, tiles
                tiles = []
                total = 0
            tiles.append((p, q+total, c, f))
            total += len(p)
        if tiles:
            yield key, tiles


def make_glb(model, lite, name):
    gltf = dict(asset=dict(version='2.0', generator='Dancheng Campus / tools/preview', copyright=CREDIT),
                extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'],
                scene=0, scenes=[dict(name='Dancheng', nodes=[])], nodes=[], meshes=[],
                materials=[dict(name='Campus colors', doubleSided=True,
                                pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.86))],
                accessors=[], bufferViews=[], buffers=[])
    binary = bytearray()
    total = vertices = 0

    def view(data, target, stride=None):
        part = dict(buffer=0, byteLength=len(data), byteOffset=len(binary), target=target)
        binary.extend(data)
        binary.extend(b'\0' * (-len(binary) % 4))
        if stride:
            part['byteStride'] = stride
        gltf['bufferViews'].append(part)
        return len(gltf['bufferViews'])-1

    def attr(view_id, kind, ctype, n, **kw):
        gltf['accessors'].append(dict(bufferView=view_id, componentType=ctype, count=n, type=kind, **kw))
        return len(gltf['accessors'])-1

    for key, items in chunks(model, lite):
        pos, faces, colors, material = (np.concatenate(a) for a in zip(*items))
        # Z-up in Blender, Y-up in glTF. All node offsets and scales are metres.
        pos = pos[:, [0, 2, 1]].copy()
        pos[:, 2] *= -1
        lo, hi = pos.min(axis=0), pos.max(axis=0)
        scale = np.exp2(np.ceil(np.log2(np.maximum(hi-lo, 1.) / 65532.)))
        origin = np.floor(lo / scale)*scale
        grid = np.rint((pos-origin) / scale)
        assert grid.max() <= 65535 and grid.min() >= 0 and len(grid) < 65535
        grid = grid.astype('<u2')
        # Remove any triangles flattened by the integer grid.
        a, b, c = grid[faces].astype(np.float64).transpose(1, 0, 2)
        valid = np.any(np.cross(b-a, c-a) != 0, axis=1)
        if not valid.all():
            ids, inv = np.unique(faces[valid].ravel(), return_inverse=True)
            grid, colors, material = grid[ids], colors[ids], material[ids]
            faces = inv.reshape(-1, 3)
        if not len(faces):
            continue
        batches = len(gltf['nodes'])
        label = ['Base', 'North', 'South', 'Road'][key[0]] + (' plants ' if key[1] else ' ') + str(batches)
        vertices += len(grid)
        total += len(faces)
        # glTF uses linear vertex colors. Its standard viewer simply ignores the
        # spare byte after the three color components. Our viewer reads it as a
        # surface family, e.g. 1 = foliage, 2 = glazing, 5 = sports surface.
        linear = colors.astype(np.float32)/255.
        linear = np.where(linear < .04045, linear/12.92, ((linear+.055)/1.055)**2.4)
        rgb = np.column_stack((np.rint(255*linear).astype('u1'), material))
        points = np.column_stack((grid, np.zeros(len(grid), '<u2')))
        vbo = view(points.tobytes(), 34962, 8)
        cbo = view(rgb.tobytes(), 34962, 4)
        ebo = view(faces.astype('<u2').tobytes(), 34963)
        p = attr(vbo, 'VEC3', 5123, len(grid), min=grid.min(axis=0).tolist(), max=grid.max(axis=0).tolist())
        col = attr(cbo, 'VEC3', 5121, len(grid), normalized=True)
        idx = attr(ebo, 'SCALAR', 5123, faces.size)
        geom = dict(attributes={'POSITION': p, 'COLOR_0': col}, indices=idx, material=0)
        gltf['meshes'].append(dict(name=label, primitives=[geom]))
        gltf['nodes'].append(dict(name=label, mesh=batches, translation=origin.tolist(),
                                  scale=scale.tolist(), extras=dict(area=key[0], plants=bool(key[1]))))
        gltf['scenes'][0]['nodes'].append(batches)
    gltf['buffers'] = [dict(byteLength=len(binary))]
    text = json.dumps(gltf, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
    text += b' ' * (-len(text) % 4)
    raw = struct.pack('<4sIII4s', b'glTF', 2, 28+len(text)+len(binary), len(text), b'JSON') + text
    raw += struct.pack('<I4s', len(binary), b'BIN\0') + binary
    compressed = gzip.compress(raw, compresslevel=7, mtime=0)
    path = GEO/(name+'.glb.gz')
    path.write_bytes(compressed)
    print(name, len(gltf['meshes']), 'meshes', vertices, 'vertices', total, 'triangles',
          len(raw), 'decoded', len(compressed), 'compressed', flush=True)
    return dict(file=path.name, bytes=len(compressed), triangles=total,
                sha256=hashlib.sha256(compressed).hexdigest())


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    GEO.mkdir(parents=True, exist_ok=True)
    write_stl(folder)
    with np.load(folder/'model.npz') as m:
        loaded = {k: m[k] for k in m.files}
    records = {n: make_glb(loaded, n == 'overview', n) for n in ('overview', 'detail')}
    (GEO/'manifest.json').write_text(json.dumps(records, indent=2)+'\n', 'utf-8', newline='\n')
