"""公寓与球场的金属件。均生成普通网格，倒角和管线转折无需运行期修改器。"""
from math import cos, sin, tau
from mathutils import Vector


def bevel_box(g, material, x, y, z, w, d, h, radius=.006):
    """小圆角机壳与杆件，六个主面、平倒棱和八个收角，尺寸含倒角。"""
    if min(w, d, h) <= 2 * radius:
        raise ValueError((material, '倒角过大', w, d, h, radius))
    verts, indices = [], {}
    for u in (-1, 1):
        for v in (-1, 1):
            for t in (-1, 1):
                for axis in range(3):
                    indices[u,v,t,axis] = len(verts)
                    verts.append((x + u * (w/2 - (axis != 0) * radius),
                                  y + v * (d/2 - (axis != 1) * radius),
                                  z + t * (h/2 - (axis != 2) * radius)))
    faces = []
    for axis in range(3):
        b, c = (axis + 1) % 3, (axis + 2) % 3
        def idx(m, n, o, k):
            signs = [0, 0, 0]
            signs[axis], signs[b], signs[c] = m, n, o
            return indices[(*signs, k)]
        for a in (-1, 1):
            faces.append(tuple(idx(a,s,t,axis) for s,t in
                               ((-1,-a), (1,-a), (1,a), (-1,a))))
            for j in (-1, 1):
                k = a * j
                faces.append((idx(a,j,-k,axis), idx(a,j,-k,b),
                              idx(a,j,k,b), idx(a,j,k,axis)))
    for u in (-1, 1):
        for v in (-1, 1):
            for t in (-1, 1):
                order = (0,1,2) if u*v*t>0 else (0,2,1)
                faces.append(tuple(indices[u,v,t,k] for k in order))
    g.mesh(material, verts, faces)


def tube(g, m, points, r, n=7, closed=False):
    """管线连续放样，相邻段共用截面。首尾端面保持平直。"""
    p = [Vector(q) for q in points]
    count = len(p)
    verts, faces = [], []
    u = None
    for i, v in enumerate(p):
        if i == 0 and not closed:
            tangent = p[1] - p[0]
        elif i == count-1 and not closed:
            tangent = p[-1] - p[-2]
        else:
            tangent = (p[(i+1) % count] - v).normalized() + (v - p[i-1]).normalized()
        tangent.normalize()
        if u is None:
            u = Vector((0,0,1)) if abs(tangent.z) < .83 else Vector((1,0,0))
        u = (u - tangent * tangent.dot(u)).normalized()
        b = tangent.cross(u)
        verts.extend(tuple(v + r * (cos(tau*j/n) * u + sin(tau*j/n) * b))
                     for j in range(n))
        if i < count-1 or closed:
            l, h = i*n, ((i+1) % count)*n
            for j in range(n):
                k = (j+1) % n
                faces.append((l+j, l+k, h+k, h+j))
    first = len(g.f)
    sides = len(faces)
    if not closed:
        faces.extend([tuple(reversed(range(n))),tuple(range(n*(count-1), n*count))])
    g.mesh(m, verts, faces)
    if n >= 5:
        g.sm.extend(range(first, first + sides))


def ring(g, m, center, u, v, radius, wire, segments=24, n=6):
    c, u, v = map(Vector, (center, u, v))
    pts = [c + radius * (cos(tau*i/segments) * u + sin(tau*i/segments) * v)
           for i in range(segments)]
    tube(g, m, pts, wire, n, True)
