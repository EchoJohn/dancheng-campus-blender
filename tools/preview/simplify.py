# SPDX-License-Identifier: GPL-3.0-only
"""Reduce the two schools for interactive display. Input is the cache from extract.py."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import re
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull

TREES = re.compile(r'^(悬铃木|杨树|香樟|松柏|红叶李|一中修剪|球灌|修剪绿篱)')
FINE = re.compile(r'^(沿阶草|金菊盆栽|盲道 · 导向砖|树池 · 四片铸铁护箅)|攀援枝叶|跳远沙粒|六根细线|下束线缆')
TRACK = re.compile('田径场|跑道|足球场|排球|篮球 · |分道线|八道分隔|场地线|行车分道标线|斑马线|人行横道')
SMALL = re.compile('车辆|共享交通工具|门岗|门房|篮架|篮球架|球网|乒乓球台|台阶|亭 · |亭  /  |校名|状元桥|国旗')
SIGN = re.compile('校名金字|校名鎏金字|题字|楼名|校徽')
LINE = re.compile('热熔标线|白色标线|场地白漆|运动场.*线|球场.*线|场区.*线')
GLASS = re.compile('玻璃|天光|wg_|dc_glass|门窗 · (蓝灰|背阴|反光|蓝)|窗玻|蓝玻')
RAIN = re.compile('防水层|屋面|屋顶')
BRICK = re.compile('砖墙|墙砖|红砖|面砖|瓷砖')
WATER = re.compile('池水|^水面|苑·water')
BARK = re.compile('LEAF|嫩枝|树皮|树干白漆|tree_ring')
LOD_STL = 170_000


def groups(v, f):
    """Connected components preserve the window, slab and cornice solids independently."""
    e = coo_matrix((np.ones(len(f)*2, np.uint8), (f[:, :2].ravel(), f[:, 1:].ravel())),
                   shape=(len(v), len(v)))
    n, comp = connected_components(e, directed=False)
    lo = np.full((n, 3), np.inf, np.float32)
    hi = -lo
    np.maximum.at(hi, comp, v)
    np.minimum.at(lo, comp, v)
    face = comp[f[:, 0]]
    dims = np.sort((hi-lo)[face], axis=1)
    a, b, c = v[f].transpose(1, 0, 2)
    normals = np.cross(b-a, c-a)
    area = np.linalg.norm(normals, axis=1) * .5
    largest = np.zeros(n, np.float32)
    np.maximum.at(largest, face, area)
    return area, largest[face], dims, np.bincount(face)[face], normals, face


def surface(name, pbr):
    # Used by the online shader. The GLB itself also carries ordinary COLOR_0.
    if re.search('旗红|旗黄|旗帜|国旗', name):
        return 11
    if WATER.search(name):
        return 6
    if GLASS.search(name):
        return 2
    if BARK.search(name):
        return 1
    if RAIN.search(name):
        return 3
    if BRICK.search(name):
        return 8
    if LINE.search(name):
        return 10
    return {'asphalt': 4, 'track': 5, 'grass': 7, 'turf': 7, 'cutgrass': 7,
            'paver': 9, 'concrete': 9, 'granite': 9, 'washed': 9}.get(pbr, 0)


def hull(points, k):
    """Pick directional extrema of the actual crown, preserving its spread and tilt."""
    i = np.arange(k, dtype=np.float32) + .5
    z = 1 - 2*i/k
    angle = i * 2.39996323
    r = np.sqrt(1 - z*z)
    directions = np.array([r*np.cos(angle), r*np.sin(angle), z])
    center = (points.max(axis=0) + points.min(axis=0))*.5
    norm = (points-center) / np.maximum(np.ptp(points, axis=0), .001)
    ids = np.unique((norm @ directions).argmax(axis=0))
    v = points[ids]
    result = ConvexHull(v)
    f = result.simplices.copy()
    a, b, c = v[f].transpose(1, 0, 2)
    invert = (np.cross(b-a, c-a)*result.equations[:, :3]).sum(axis=1) < 0
    f[invert] = f[invert, ::-1]
    return v, f


def canopy(v, f, slots, mats, names, name, palette):
    leaf = np.array(['LEAF' in names[x] for x in mats])
    ids = np.unique(f[leaf[slots]])
    points = v[ids]
    hedge = name.startswith('修剪绿篱')
    short = name.startswith('球灌')
    cypress = name.startswith('松柏')
    k = 16 if hedge else 24 if short else 52
    a, b = hull(points, k)
    choose = np.flatnonzero(leaf)
    # Keep the characteristic leaf palette and darken the underside of a crown.
    zs = a[b][:, :, 2].mean(1)
    height = (zs - zs.min()) / max(.0001, np.ptp(zs))
    rng = np.random.default_rng(len(v) * 31 + len(f))
    order = sorted(choose, key=lambda j: float(palette[mats[j]] @ np.array([.21, .72, .07])))
    indices = np.clip((height*.55 + .23 + rng.uniform(-.19, .19, len(b))) * len(order),
                      0, len(order)-1).astype(np.int32)
    colors = np.asarray(order)[indices]
    # Lowest vertices in the source define the centre of the stem.
    if not hedge and not short:
        z0 = v[:, 2].min()
        xy = v[v[:, 2] <= z0+.07, :2].mean(axis=0)
        z1 = max(a[:, 2].min()+np.ptp(a[:, 2])*.36, z0+.3)
        radius = np.clip(np.ptp(v[:, 2])*.017, .07, .28)
        angles = np.arange(6)*np.pi/3
        ring = np.stack([np.cos(angles), np.sin(angles)], axis=1)
        trunk = np.vstack([np.c_[xy+ring*radius, np.full(6, z0)],
                           np.c_[xy+ring*radius*.55, np.full(6, z1)]]).astype('f')
        faces = []
        for j in range(6):
            nxt = (j+1) % 6
            faces.extend([(j, nxt, nxt+6), (j, nxt+6, j+6)])
        bark = next((j for j, idx in enumerate(mats) if '树皮' in names[idx]), 0)
        b = np.vstack([b, np.array(faces)+len(a)])
        a = np.vstack([a, trunk])
        colors = np.r_[colors, np.full(len(faces), bark)]
    if hedge or short:
        return a, b, colors, None
    # The small native Github STL has a separate, coarser set of crowns.
    va, fa = hull(points, 10 if not cypress else 9)
    # A low-poly stem ties each crown to its measured base even in the white model.
    stem = trunk[[0, 2, 4, 6, 8, 10]]
    stf = np.array([(0,2,1), (3,4,5), (0,1,4), (4,3,0),
                    (1,2,5), (5,4,1), (2,0,3), (3,5,2)])
    return a, b, colors, (np.vstack([va, stem]), np.vstack([fa, stf+len(va)]))


def reduce_mesh(name, v, f, s, mats, names):
    area, peak, dims, count, normals, comp = groups(v, f)
    thin, middle, length = dims.T
    # Broad panels, cladding, glazing, roofs and visible structural edges.
    keep = ((area >= .089) | ((area >= .021) & (peak >= .245)) |
            ((thin > .10) & (peak > .33) & (count <= 32)) |
            ((length >= 4.0) & (area >= .027) & (peak > .052)))
    is_sign = np.array([bool(SIGN.search(names[j])) for j in mats])[s]
    is_line = np.array([bool(LINE.search(names[j])) for j in mats])[s]
    keep |= (is_line & (area > .0009)) | (is_sign & (area > .00008))
    # The track markings and the curved base of the track use narrow sectors.
    if TRACK.search(name) and not re.search('排水|箅|砂池|围网|栏杆', name):
        keep |= (area > .008) | ((area > .0004) & (np.abs(normals[:, 2]) > area))
    if re.search('曲面旗幅|旗面与|旗杆与|锥形旗杆|桥下贯通的水面', name):
        keep[:] = True
    if re.search('广场面层|路沿|人行横道|北门西翼.*泊位|石砌绿地边界|停车位', name):
        keep |= (area > .007) & (normals[:, 2] > area*1.92)
    if '叠铺波形瓦' in name:
        keep |= (area > .005) & (normals[:, 2] > area*.36)
    if '移动箱式篮球架' in name or '篮架 · ' in name:
        keep |= (area > .007)
    if SMALL.search(name):
        keep |= (area > .017) | ((peak > .09) & (count < 30) & (area > .003))
    if re.search('外机|空调与立管|灯柱|太阳能路灯', name):
        keep |= area > .048
    if '展示台座' in name:
        keep[:] = True
    keep &= area > 1.e-7
    # For STL prefer full components of the major building masses over isolated faces.
    score = peak.copy()
    score[(thin > .16) & (length > 4)] *= 1.6
    score[(count > 120) & (area < .14)] *= .14
    score[(thin < .015) & (middle < .35)] *= .14
    if '展示台座' in name:
        score[:] = 10000
    if '跑道' in name or '篮球 · ' in name or '足球场' in name:
        score[area > .16] = np.maximum(score[area > .16], 8.)
    score[area < 1.e-7] = 0
    return keep, score


def compact(v, f, slot):
    # A vertex may appear in distinct material slots along an edge.
    code = f.astype(np.int64)*65536 + slot[:, None]
    unique, inv = np.unique(code.ravel(), return_inverse=True)
    return v[unique//65536], inv.reshape(-1, 3).astype('i'), unique % 65536


def transform(v, matrix):
    return (v @ matrix[:, :3].T + matrix[:, 3]).astype('f')


def main(folder):
    scene = json.loads((folder/'scene.json').read_text('utf-8'))
    groups_by_mesh = defaultdict(list)
    for ob in scene['objects']:
        groups_by_mesh[ob['mesh']].append(ob)
    names = [m[0] for m in scene['colors']]
    # Order leaf slots by actual luminance rather than their material suffix.
    palette = np.array([m[1] for m in scene['colors']], dtype=np.uint8)
    kind = np.array([surface(m[0], m[2]) for m in scene['colors']], dtype=np.uint8)
    items = []
    native = []
    courts = []
    totals = Counter()
    rng = np.random.default_rng(321)
    for i, name in enumerate(scene['meshes']):
        if FINE.search(name):
            continue
        objects = groups_by_mesh[i]
        mats = objects[0]['slots']
        with np.load(folder/f'{i:04d}.npz') as data:
            v, f, slots = data['v'], data['f'], data['s']
        foliage = bool(TREES.search(name))
        if foliage:
            v, f, slots, coarse = canopy(v, f, slots, mats, names, name, palette)
            if coarse:
                stv, stf = coarse
                importance = np.full(len(stf), 50., dtype='f')
            else:
                importance = None
        else:
            keep, score = reduce_mesh(name, v, f, slots, mats, names)
            eligible = score > .45
            importance = score[eligible]
            stv, stf = v, f[eligible]
            slots, f = slots[keep], f[keep]
        if len(f):
            vv, ff, ms = compact(v, f, slots)
        for ob in objects:
            matrix = np.array(ob['matrix'], dtype='f')
            negative = np.linalg.det(matrix[:, :3]) < 0
            if len(f):
                world = transform(vv, matrix)
                indices = np.asarray(ob['slots'])[ms]
                colors = palette[indices]
                if foliage:
                    colors = np.clip(colors*rng.uniform(.895, 1.075), 0, 255).astype(np.uint8)
                flags = kind[indices]
                items.append((world, ff[:, ::-1] if negative else ff, colors, flags, ob['area'], foliage))
                totals[('plants' if foliage else ob['area'])] += len(ff)
            if '篮球 · ' in name or '排球 · 18' in name:
                points = transform(stv, matrix)
                low, high = points.min(axis=0), points.max(axis=0)
                if max(high[:2]-low[:2]) > 8.:
                    courts.append([*((low+high)*.5), *(high-low)[:2]])
            if importance is not None and len(importance):
                p = transform(stv, matrix)
                if foliage and np.ptp(p[:, 2]) < 2.3:
                    continue
                tri = p[stf[:, ::-1] if negative else stf]
                native.append((tri, importance))
    x = np.concatenate([p[0] for p in native])
    weights = np.concatenate([p[1] for p in native])
    threshold = np.partition(weights, -LOD_STL)[-LOD_STL] if len(weights) > LOD_STL else .45
    tri = x[weights > threshold]
    print('Native selection', len(tri), 'threshold', threshold)
    np.save(folder/'native.npy', tri)
    np.save(folder/'courts.npy', np.array(courts))
    print('Web selection', dict(totals), sum(totals.values()), 'triangles', len(items), 'objects')
    allv, allf, allcol, allkind, batches = [], [], [], [], []
    cursor = 0
    for v, f, rgb, flags, group, plant in items:
        allv.append(v)
        allf.append(f + cursor)
        allcol.append(rgb)
        allkind.append(flags)
        batches.append([len(v), len(f), ['base', 'north', 'south', 'street'].index(group), int(plant)])
        cursor += len(v)
    np.savez(folder/'model.npz', v=np.concatenate(allv), f=np.concatenate(allf),
             rgb=np.concatenate(allcol), surface=np.concatenate(allkind), batches=np.array(batches))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
