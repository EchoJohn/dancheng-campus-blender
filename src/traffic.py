"""郸城一高校园街景交通工具。单个物件、共享网格、可独立改色。

park(col, x, y, a=0, kind='sedan', color='white') returns a Blender object.
Origin at ground level. +Y forward, positive a rotates towards the west.
"""
import bpy
from math import acos, cos, pi, sin, sqrt, tau
from mathutils import Vector
from dc import Geo, mat, MATS, bsdf


_names = {'sedan': '轿车', 'hatch': '两厢车', 'suv': '城市 SUV', 'bike': '城市自行车', 'ebike': '电动自行车'}
_colors = {'white': 'E6E5DF', 'grey': '676C71', 'black': '21252B',
           'blue': '345A80', 'red': 'A5342F', 'silver': 'A2ABB0'}
_mesh_names = {}
PAINT = 'tr_lac_white'
TYRE = 'tr_tyre'
TRIM = 'tr_trim'
GLASS = 'tr_glass'
ALLOY = 'tr_alloy'
CHROME = 'tr_chrome'
LED = 'tr_led'
TAIL = 'tr_tail'


def _palette():
    if PAINT in MATS:
        return
    for name, value in _colors.items():
        m = mat('tr_lac_' + name, value, .235, .44 if name != 'white' else .19)
        shader = bsdf(m)
        shader.inputs['Coat Weight'].default_value = .72
        shader.inputs['Coat Roughness'].default_value = .12
    for m, col, r, met in [
            (TYRE, '232325', .83, 0), (TRIM, '202327', .44, .10), (GLASS, '223848', .15, .33),
            (CHROME, 'D0D8D9', .215, .84), (ALLOY, 'A7AFB4', .30, .74),
            ('tr_disc', '41464A', .49, .7), ('tr_gasket', '121518', .7, 0),
            ('tr_lens', '697C85', .19, .51), (LED, 'E0EAEB', .17, .33),
            (TAIL, 'AD1E1E', .20, .39), ('tr_marker', 'ED8134', .2, .28),
            ('tr_plate', '315578', .43, .25), ('tr_seat', '352F2D', .69, .02),
            ('tr_chain', '565759', .45, .48), ('tr_mirror', '91A7B8', .14, .84)]:
        mat(m, col, r, met)
    for m in [GLASS, TAIL, 'tr_marker', 'tr_lens', LED]:
        b = bsdf(m)
        b.inputs['Coat Weight'].default_value = .72
        b.inputs['Coat Roughness'].default_value = .08


def _loft(g, m, sections, smooth=True):
    """Closed sections in the XZ plane, CCW as seen from the tail."""
    n = len(sections[0])
    nsec = len(sections)
    faces = []
    for j in range(nsec - 1):
        a, b = j * n, (j + 1) * n
        for i in range(n):
            h = (i + 1) % n
            faces.append((a + i, b + i, b + h, a + h))
    if smooth:
        g.sm.extend(range(len(g.f), len(g.f) + len(faces)))
    faces.extend([tuple(range(n)), tuple(reversed(range(n * (nsec - 1), n * nsec)))])
    g.mesh(m, [p for section in sections for p in section], faces)


def _grid(g, us, vs, fn, shader, reverse=False, smooth=True):
    """Parametric grid, with a material evaluated per face."""
    n = len(vs)
    start = len(g.v)
    g.v.extend(fn(u, v) for u in us for v in vs)
    for i, (a, b) in enumerate(zip(us, us[1:])):
        for j, (c, d) in enumerate(zip(vs, vs[1:])):
            v = start + i * n + j
            face = (v, v + n, v + n + 1, v + 1)
            if smooth:
                g.sm.append(len(g.f))
            g.f.append(face[::-1] if reverse else face)
            m = shader((a + b) * .5, (c + d) * .5) if callable(shader) else shader
            g.mi.append(g.slot(m))


def _lathe(g, m, x, y, z, profile, n=24):
    """Revolve tyre/rim cross sections around the X axle."""
    p = len(profile)
    verts = [(x + dx, y + r * cos(tau * i / n), z + r * sin(tau * i / n))
             for i in range(n) for dx, r in profile]
    faces = []
    for i in range(n):
        a, b = i * p, (i + 1) % n * p
        for j in range(p):
            k = (j + 1) % p
            faces.append((a + j, b + j, b + k, a + k))
    g.mesh(m, verts, faces, smooth=True)


def _tube(g, m, points, r, n=6):
    ps = [Vector(p) for p in points]
    up = None
    verts, faces = [], []
    for i, v in enumerate(ps):
        t = (ps[min(i + 1, len(ps) - 1)] - ps[max(0, i - 1)]).normalized()
        if up is None:
            up = Vector((0, 0, 1)) if abs(t.z) < .8 else Vector((1, 0, 0))
        up = (up - t * up.dot(t)).normalized()
        side = t.cross(up)
        verts.extend(tuple(v + r * (cos(tau * j / n) * up + sin(tau * j / n) * side))
                     for j in range(n))
        if i:
            a, b = (i - 1) * n, i * n
            for j in range(n):
                k = (j + 1) % n
                faces.append((a + j, a + k, b + k, b + j))
    g.sm.extend(range(len(g.f), len(g.f) + len(faces)))
    faces.extend([tuple(reversed(range(n))), tuple(range(len(verts) - n, len(verts)))])
    g.mesh(m, verts, faces)


def _mix(a, b, t):
    return a + (b - a) * t


def _fairing(g, material, stations, exponent=.65, steps=12):
    """Painted body panels and upholstery, formed through rounded sections."""
    def signed(t):
        return (-1 if t < 0 else 1) * abs(t)**exponent
    rings = [[(width*signed(cos(tau*i/steps)), y, z + height*signed(sin(tau*i/steps)))
              for i in range(steps)] for y, z, width, height in stations]
    _loft(g, material, rings)


def _interp(keys, y):
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= y <= b:
            return _mix(va, vb, (y - a) / (b - a))
    return keys[0][1] if y < keys[0][0] else keys[-1][1]


def _wheel(g, x, y, radius, half_width, spokes):
    """Tread, raised sidewall, turned rim, inset disc, spokes and centre cap."""
    s = 1 if x > 0 else -1
    r, w = radius, half_width
    _lathe(g, TYRE, x, y, r,
           [(-.89*w, .60*r), (-w, .78*r), (-.89*w, .936*r), (-.71*w, r),
            (.71*w, r), (.89*w, .936*r), (w, .78*r), (.89*w, .60*r)], 24)
    rim = x + s * w * .86
    _lathe(g, ALLOY, rim, y, r, [(-.012, .52*r), (-.012, .625*r),
                                  (.012, .625*r), (.012, .52*r)], 24)
    g.rod('tr_disc', (x - s*w*.89, y, r), (rim - s*.026, y, r), r*.606, 24)
    g.rod(ALLOY, (rim - s*.034, y, r), (rim + s*.016, y, r), r*.175, 12)
    g.rod(CHROME, (rim + s*.016, y, r), (rim + s*.020, y, r), r*.101, 12)
    for i in range(spokes):
        a = tau * i / spokes
        points = []
        for d, rad in [(-.255, .115), (-.108, .565), (.035, .575), (.34, .115)]:
            points.append((rim + s * (.004 if rad > .2 else .011),
                           y + rad*r*cos(a + d), r + rad*r*sin(a + d)))
        g.face(ALLOY, points if s == 1 else points[::-1])


class _Car:
    # 车身长半径、宽半径、总高、轴距、轮胎半径、轮胎半宽、
    # 离地间隙、后/前风挡下端位置、C/A 柱倾斜量、轮辐数。
    specs = {
        'sedan': (2.327, .905, 1.475, 2.76, .326, .108, .153, -1.625, 1.105, .798, .778, 7),
        'hatch': (2.087, .880, 1.510, 2.57, .306, .100, .158, -1.921, 1.061, .390, .776, 6),
        'suv': (2.312, .935, 1.690, 2.72, .356, .118, .198, -2.115, 1.220, .413, .755, 5),
    }
    shoulder = [(0., -.052), (.049, -.022), (.163, -.010), (.47, -.004),
                (.66, 0.), (.721, -.004), (.814, -.008), (.924, -.031), (1., -.093)]

    def __init__(self, kind):
        self.kind = kind
        self.g = Geo()
        (self.L, self.W, self.H, self.wb, self.r, self.half_tyre, self.floor,
         self.back, self.front, self.c, self.a, self.spokes) = self.specs[kind]
        self.suv = kind == 'suv'
        self.hatch = kind == 'hatch'
        self.axles = [-self.wb / 2, self.wb / 2]
        self.arch = self.r + (.055 if self.suv else .044)
        self.roll = .223 if self.suv else .249
        self.reach = .28 if self.suv else .344
        self.deck = [(-self.L, .90), (-self.L + .08, .964),
                     (-self.L + .36, .995), (-1.36, .99), (-.36, .938),
                     (.45, .91), (1.10, .886), (1.53, .856),
                     (self.L - .26, .815), (self.L - .08, .776), (self.L, .704)]
        if self.hatch:
            self.deck = [(y, z - .023 * (1 - y / self.L)) for y, z in self.deck]
        if self.suv:
            self.deck = [(y, z + .124) for y, z in self.deck]

    def width(self, y):
        d = max(0, (abs(y) - self.L + self.reach) / self.reach)
        return self.W - self.roll * (1 - sqrt(max(0, 1 - d * d)))

    def low(self, y):
        d = min(abs(y - axle) for axle in self.axles)
        if d < self.arch:
            return self.r + sqrt(max(0, self.arch*self.arch - d*d))
        return _mix(self.r, self.floor, min(1, (d - self.arch) / .027))

    def point(self, s, y, t, offset=.0):
        x = self.width(y) + _interp(self.shoulder, t) + offset
        return s * x, y, _mix(self.low(y), _interp(self.deck, y), t)

    def flank(self, s, y, z, offset=.0):
        t = (z - self.low(y)) / (_interp(self.deck, y) - self.low(y))
        return self.point(s, y, t, offset)

    def lower_body(self):
        g, L, W, r = self.g, self.L, self.W, self.r
        yy = {t for t, _ in self.deck}
        yy.update([self.back, self.front, -.6, 0, .66, -1, 1])
        for a in self.axles:
            yy.update([a + self.arch * sin(i * pi / 16) for i in range(-8, 9)])
            yy.update([a - self.arch - .027, a + self.arch + .027])
        for sign in [-1, 1]:
            yy.update(sign * (L - self.reach + self.reach * cos(i * pi / 14)) for i in range(8))
        ordered = []
        # 去除几乎重合的站位，保留轮拱、前后保险杠圆角及机盖折线。
        for v in sorted(yy):
            if not ordered or v - ordered[-1] > .001:
                ordered.append(v)
        stations = []
        for y in ordered:
            deck, w = _interp(self.deck, y), self.width(y)
            side = [self.point(1, y, t) for t, _ in self.shoulder]
            side += [(w - .20, y, deck + .021), (w * .45, y, deck + .035)]
            ring = side + [(0., y, deck + .042)] + [(-x, y, z) for x, y, z in side[::-1]]
            stations.append(ring)
        _loft(g, PAINT, stations)
        g.box(TRIM, 0., .0, self.floor + .160, 2 * (W - .275), 2 * L - .34, .35)
        for s in [-1, 1]:
            for axle in self.axles:
                # 外侧真实轮拱开口和轮罩，拱沿压一圈漆面或黑色 SUV 防擦条。
                for rim in [False, True]:
                    pts = []
                    for i in range(17):
                        t = pi * (-.5 + i / 16)
                        y, z = axle + self.arch * sin(t), r + self.arch * cos(t)
                        pts.append((s * (self.width(y) - (.019 if rim else .070)), y, z))
                    if rim:
                        _tube(g, TRIM if self.suv else PAINT, pts,
                              .026 if self.suv else .014, 6)
                    else:
                        def liner(v, off):
                            x_, y_, z_ = pts[int(v)]
                            return x_ - s * off, y_, z_ - .009
                        _grid(g, list(range(17)), [-.025, .204], liner, 'tr_gasket', reverse=(s > 0))
                _wheel(g, s * (W - self.half_tyre - .023), axle, r, self.half_tyre, self.spokes)
            sill_len = self.wb - 2 * self.arch - .10
            g.box(TRIM, s * (W - .044), 0, self.floor + .029, .077, sill_len, .069)
            g.box(ALLOY if self.suv else PAINT, s * (W - .008), 0, self.floor + .073,
                  .021, sill_len - .062, .034)
            # 车门接缝随腰线曲面变化，后门在轮眉上方折回。
            for edge in [.078 if self.kind == 'sedan' else .121, .485, .985]:
                high = _mix(self.back, self.front, edge)
                low = (-sill_len * .485 if edge < .15 else
                       (.485 * sill_len if edge > .8 else high))
                top = _interp(self.deck, high) - .024
                points = []
                for t in [0, .10, .20, .30, .40, .50, .60, .70, .76, .82, .88, .92,
                          .945, .96, .98, .992, 1]:
                    y = _mix(low, high, t**2.1)
                    z = max(self.low(y) + .017, _mix(self.floor + .081, top, t))
                    points.append(self.flank(s, y, z, .0020))
                _tube(g, 'tr_gasket', points, .0046, 4)
            for t in [.209 if self.kind == 'sedan' else .264, .554]:
                y = _mix(self.back, self.front, t)
                z = _interp(self.deck, y) - .151
                x = self.flank(s, y, z, .001)[0]
                g.ball(TRIM, x, y, z, .013, .091, .024, 10, 5)
                g.ball(CHROME, x + s*.011, y, z + .004, .014, .077, .014, 10, 4)
            # 翼子板通向机盖接缝，在大比例俯视中保留车头的弧面分区。
            path = []
            for i in range(12):
                y = _mix(self.front - .014, self.L - .129, i / 11)
                x = self.width(y) - .20
                path.append((s*x, y, _interp(self.deck, y) + .0215))
            _tube(g, 'tr_disc', path, .0038, 4)

    def greenhouse(self):
        g, W, H = self.g, self.W, self.H
        modes = {'sedan': (.112, .905), 'hatch': (.080, .934), 'suv': (.067, .927)}
        u0, u1 = modes[self.kind]
        rr = self.back
        ff = self.front
        def side(u, v, s=1):
            rear = rr + self.c * (.862 * v + .138 * v**4)
            front = ff - self.a * (.838 * v + .162 * v**4)
            y = _mix(rear, front, u)
            x = W - .086 - (.122 if self.suv else .154)*v**1.38 - .049 * (2*u - 1)**2
            base = _interp(self.deck, y) - .026
            z = _mix(base, H - .105 + .034 * sin(pi*u), v)
            return s*x, y, z

        def wind(t, v, e):
            x, y, z = side(1. if e > 0 else 0., v)
            return t*x, y + e * (.077 - .046*v) * (1 - t*t), z + (.041 + .03*v)*(1 - t*t)

        uvals = sorted({0., .035, u0, u0+.016, .24, .275, .30, .37, .46, .474, .50, .535,
                        .55, .565, .64, .72, .81, .872, u1-.018, u1, .976, 1.})
        vvals = [0., .059, .102, .138, .22, .48, .73, .84, .895, .946, .979, 1.]
        tvals = [-1, -.977, -.927, -.875, -.73, -.56, -.30, 0, .30, .56, .73, .875, .927, .977, 1]
        def side_material(u, v):
            if not (u0 < u < u1 and .10 < v < .945):
                return PAINT
            if v < .137:
                return ALLOY if not self.hatch else TRIM
            if u <= u0 + .016 or u >= u1 - .018 or .46 < u < .55 or v > .895:
                return 'tr_gasket'
            if (self.hatch or self.suv) and .275 < u < .30:
                return 'tr_gasket'
            if v > .84 and (u < .23 or u > .875):
                return TRIM
            return GLASS
        def wind_material(t, v):
            if v < .059 or v > .946 or abs(t) > .977:
                return PAINT
            if v < .14 or v > .895 or abs(t) > .927:
                return 'tr_gasket'
            return GLASS
        for sign in [-1, 1]:
            _grid(g, uvals, vvals, lambda u,v: side(u,v,sign), side_material, reverse=(sign < 0))
            _grid(g, tvals, vvals, lambda t,v: wind(t,v,sign), wind_material, reverse=(sign > 0))
            # 带镜壳、深色底座和镜片的左右视镜。
            x, y, z = side(.835, .188, sign)
            g.rod(TRIM, (x, y, z), (sign*(W+.022), y-.03, z+.032), .031, 8, .043)
            g.ball(PAINT, sign*(W+.062), y-.055, z+.066, .112, .081, .064, 12, 6)
            g.ball(TRIM, sign*(W+.063), y-.096, z+.063, .105, .049, .059, 12, 6)
            g.ball('tr_mirror', sign*(W+.064), y-.134, z+.066, .091, .017, .046, 12, 5)
        def roof(u, t):
            x, y, z = side(u, 1.)
            return t*x, y + .031 * (2*u - 1.) * (1 - t*t), z + .071 * (1 - t*t)
        def roof_mat(u,t):
            if not self.hatch and abs(t) < .73 and (.24 if self.suv else .475) < u < .81:
                return GLASS if abs(t) < .56 else 'tr_gasket'
            return PAINT
        _grid(g, uvals, tvals, roof, roof_mat, reverse=True)
        if self.kind != 'sedan':
            # 掀背车型后窗上方的小尾翼和高位制动灯。
            sy = rr + self.c - .038
            _fairing(g, PAINT, [(sy-.126,H-.093,.55,.014), (sy-.073,H-.076,.605,.027),
                                (sy+.028,H-.071,.605,.037), (sy+.078,H-.068,.53,.021)])
            g.box(TAIL, 0, sy-.121, H-.100, .445, .014, .019)
        if self.suv:
            for s in [-1, 1]:
                rail = []
                for u, dz in [(0.07, .0), (.105, .054), (.31, .066), (.64, .066), (.87, .054), (.90, .0)]:
                    x, y, z = roof(u, s*.832)
                    rail.append((x, y, z+dz))
                _tube(g, ALLOY, rail, .028, 8)
        # 雨刷在挡风玻璃下沿，掀背车型在尾窗另有一支。
        for e in ([1, -1] if self.kind != 'sedan' else [1]):
            for off in ([.02, -.81] if e == 1 else [-.41]):
                path = []
                for j in range(6):
                    x, y, z = wind(off + .75*j/5, .17 + .07*j/5, e)
                    path.append((x, y + e*(.002 if j == 0 else .007), z + (.001 if j == 0 else .006)))
                _tube(g, TRIM, path, .008, 5)

    def lights(self):
        g, L, W = self.g, self.L, self.W
        for e in [-1, 1]:
            fwd = e > 0
            for s in [-1, 1]:
                def lamp(t, v):
                    a = max(0., (t - .55) / .45) * (1.35 if fwd else 1.47)
                    inner = .298 if fwd else .385
                    if t > .55:
                        y = e * (L - self.reach + self.reach * cos(a))
                        x = self.width(y)
                    else:
                        y = e * L
                        x = _mix(inner, W - self.roll, t / .55)
                    lo = .546 if fwd else .528
                    base = lo + .118*t
                    frac = base + v * (_mix(.144, .219, sin(pi*t)) if fwd else .203 - .050*t)
                    stand = .008 if .001 < t < .999 and .001 < v < .999 else -.003
                    return (s * (x + _interp(self.shoulder, frac) + stand * sin(a)),
                            y + e * stand * cos(a), _mix(self.floor, _interp(self.deck, y), frac))

                def lens(t, v):
                    if t < .020 or t > .976 or v < .067 or v > .946:
                        return TRIM if fwd else TAIL
                    if t > .86:
                        return 'tr_marker' if fwd else TAIL
                    if fwd:
                        if v > .715 or v < .226 or .35 < t < .40:
                            return LED
                        return 'tr_lens'
                    if v < .35 and t < .58:
                        return LED
                    return TAIL
                _grid(g, [0, .02, .20, .35, .40, .55, .65, .76, .86, .93, .976, 1],
                      [0, .067, .226, .35, .715, .946, 1], lamp, lens, reverse=(s*e > 0))
                # 外角凹置雾灯和尾部反光片。
                x = s*(W - self.roll - .091)
                z = self.floor + .135
                g.box(TRIM, x, e*(L+.004), z, .18, .022, .096 if fwd else .047)
                g.box(LED if fwd else TAIL, x, e*(L+.016), z, .133, .009, .034)

            # 前格栅、下进气口及后保险杠。车牌只保留无编号底板。
            if fwd:
                grille_z = self.floor + (.22 if self.suv else .188)
                def grille(u, v):
                    half = (.404 + (.065 if self.suv else .033) * (1-v)) if v < .57 else .315
                    return u*half, L + .010, self.floor + .055 + v * (.414 if self.suv else .335)
                _grid(g, [-1., -.85, .85, 1.], [0., .08, .38, .57, .62, .942, 1.],
                      grille, lambda u, v: TRIM if v < .94 else CHROME, reverse=True)
                for d in [-.09, -.05, .090, .118]:
                    w = .78 if d < 0 else .604
                    g.box('tr_disc' if d < 0 else ALLOY, 0, L + .013, grille_z + d, w, .009, .013)
                if self.suv:
                    for i in range(-5, 6):
                        g.box('tr_disc', i*.051, L+.018, grille_z+.141, .013, .005, .126)
                z = grille_z + .011
            else:
                z = _interp(self.deck, -L) - (.36 if self.suv else .32)
                g.box(CHROME, 0, -L - .005, z+.108, .692, .014, .024)
                g.box(TRIM, 0, -L+.005, self.floor+.039, 1.223, .037, .089)
                for s in [-1, 1]:
                    g.rod('tr_disc', (s*.474, -L+.045, self.floor+.022),
                          (s*.474, -L-.021, self.floor+.022), .044, 10)
            g.box(TRIM, 0, e*(L+.018), z, .469, .016, .159)
            g.box('tr_plate', 0, e*(L+.028), z, .439, .008, .129)

    def make(self):
        self.lower_body()
        self.greenhouse()
        self.lights()
        return self.g


def _bike_wheel(g, y, r, electric, rear):
    w = .041 if electric else .020
    rd = r - 1.84 * w
    _lathe(g, TYRE, 0, y, r, [(-w*.78, rd), (-w, rd+.84*w), (-.61*w, r-.005),
                              (0, r), (.61*w, r-.005), (w, rd+.84*w), (w*.78, rd)], 24)
    _lathe(g, ALLOY, 0, y, r, [(-.016, rd-.017), (-.016, rd+.009),
                               (.016, rd+.009), (.016, rd-.017)], 24)
    hub = .112 if electric and rear else .047 if electric else .018
    g.rod('tr_disc' if electric else ALLOY, (-.058, y, r), (.058, y, r), hub, 14)
    g.rod(CHROME, (-.082, y, r), (.082, y, r), .011, 10)
    n = 8 if electric else 20
    for i in range(n):
        angle = tau*i/n
        s = 1 if i % 2 else -1
        g.rod(ALLOY, (.029*s, y+hub*.67*cos(angle+.24), r+hub*.67*sin(angle+.24)),
              (0, y+(rd-.009)*cos(angle), r+(rd-.009)*sin(angle)),
              .0125 if electric else .0028, 5)
    # 双曲率圆弧挡泥板与平行细撑。
    a, b = (.28, pi-.43) if rear else (.80, pi)
    def guard(u, t):
        radius = r + .016 + .012*(1-t*t)
        return (w*1.43*t, y+radius*cos(u), r+radius*sin(u))
    _grid(g, [_mix(a,b,i/14) for i in range(15)], [-1., -.66, 0., .66, 1.],
          guard, PAINT if electric else ALLOY)
    if not electric:
        for s in [-1, 1]:
            g.rod('tr_chain', (s*.047, y, r), guard(b - .125, s), .005, 5)


def _bike_basket(g, y, z, w=.32, d=.25):
    for t in [0., .46, 1.]:
        p, q = w * (.39 + .11*t), d * (.37 + .13*t)
        level = z + .214*t
        path = [(p,y-q,level), (p,y+q,level), (-p,y+q,level),
                (-p,y-q,level), (p,y-q,level)]
        g.line(TRIM, path, .007 if t != .46 else .004, 5)
    g.box(TRIM, 0, y, z, w*.82, d*.78, .011)
    for s in [-1, 1]:
        for j in range(7):
            t = j / 3 - 1
            g.rod(TRIM, (t*w*.39, y+s*d*.37, z), (t*w*.50, y+s*d*.5, z+.214), .0036, 4)
        for j in range(1, 5):
            t = j / 2.5 - 1
            g.rod(TRIM, (s*w*.39, y+t*d*.37, z), (s*w*.5, y+t*d*.5, z+.214), .0036, 4)


def _bike(electric):
    g = Geo()
    r = .234 if electric else .336
    yb = -.588 if electric else -.548
    yf = .598 if electric else .558
    for y in [yb, yf]:
        _bike_wheel(g, y, r, electric, y == yb)
    for s in [-1, 1]:
        g.rod(PAINT, (.063*s, yb, r), (.063*s, -.118, r+.015), .028 if electric else .016, 8)
        g.rod(ALLOY, (.061*s, yf, r), (.061*s, yf-.075, r+.305), .028 if electric else .016, 8)
        g.rod(PAINT, (.061*s, yf-.075, r+.28), (.045*s, yf-.135, .748),
              .036 if electric else .018, 8)
        if not electric:
            g.rod(PAINT, (.056*s, yb, r), (.019*s, -.257, .745), .0125, 7)
        g.rod(TRIM, (.064*s, yb, r), (.063*s, -.594, r+.406), .009, 6)
        g.rod(TRIM, (.064*s, yb, r), (.071*s, -.752, r+.406), .008, 6)
    # 后架与座垫。
    rack_z = r + .405
    if electric:
        g.box(TRIM, 0, yb-.012, rack_z+.013, .273, .398, .047)
        g.ball('tr_seat', 0, yb-.025, rack_z+.064, .145, .219, .069, 12, 6)
        for s in [-1, 1]:
            _tube(g, ALLOY, [(s*.114,-.652,.66), (s*.113,-.776,.725),
                             (s*.096,-.806,.828)], .012)
        g.ball(TRIM, 0, -.802, .834, .149, .028, .083, 12, 6)
    else:
        for x in [-.069, -.023, .023, .069]:
            g.rod('tr_disc', (x,-.79,rack_z), (x,-.322,rack_z), .006, 6)
        for y in [-.79, -.549, -.322]:
            g.rod('tr_disc', (-.069,y,rack_z), (.069,y,rack_z), .007, 6)
        g.rod('tr_disc', (0,-.335,rack_z),(0,-.263,.735),.014,6)
    g.box(TAIL, 0, -.797, rack_z-.018, .10 if electric else .064, .017, .049)

    # 踏板、低跨点车架、车撑及后驱轮。
    if electric:
        g.box(TRIM, 0, .052, .191, .307, .56, .081)
        g.box(PAINT, 0, .047, .157, .31, .58, .061)
        for i in range(6):
            g.box('tr_disc', 0, -.037+i*.047, .232, .259, .011, .006)
        _tube(g, PAINT, [(0,.232,.170), (0,.295,.213), (0,.338,.33),
                          (0,.377,.525), (0,.417,.726)], .063, 10)
        _tube(g, TRIM, [(0,-.143,.185), (0,-.235,.241), (0,-.25,.55),
                         (0,-.22,.685)], .073, 9)
        _fairing(g, PAINT, [(-.508,.515,.071,.064), (-.470,.495,.124,.102),
                            (-.368,.426,.152,.181), (-.311,.408,.153,.197),
                            (-.186,.411,.143,.201), (-.125,.417,.133,.199),
                            (-.093,.438,.117,.182), (-.080,.475,.102,.121)])
        for s in [-1,1]:
            _tube(g,TRIM,[(.121*s,-.482,.511),(.153*s,-.362,.456),
                          (.155*s,-.285,.439),(.147*s,-.182,.427),
                          (.128*s,-.103,.400)],.010,5)
        for s in [-1, 1]:
            g.rod(ALLOY, (s*.102,yb+.014,.237),(s*.102,yb+.134,.63),.019,8)
            g.rod(TRIM, (s*.102,yb+.074,.433),(s*.102,yb+.13,.604),.031,8)
        _fairing(g, 'tr_seat', [(-.43,.686,.078,.029), (-.387,.695,.135,.059),
                                (-.303,.694,.155,.073), (-.172,.682,.144,.067),
                                (-.050,.678,.115,.054), (.019,.675,.086,.041),
                                (.035,.676,.044,.019)], exponent=.8)
    else:
        _tube(g, PAINT, [(0,-.119,.311), (0,.045,.355), (0,.215,.457),
                         (0,.437,.706)], .024, 8)
        _tube(g, PAINT, [(0,-.175,.488), (0,.025,.502), (0,.222,.592),
                         (0,.412,.791)], .016, 8)
        g.rod(PAINT, (0,-.117,.304),(0,-.263,.77),.021,9)
        g.rod(ALLOY, (0,-.25,.746),(0,-.290,.892),.015,8)
        _fairing(g, 'tr_seat', [(-.419,.896,.045,.021),(-.386,.899,.086,.034),
                                (-.313,.898,.093,.036),(-.232,.898,.049,.028),
                                (-.136,.896,.037,.024),(-.105,.894,.023,.017)])
        g.rod('tr_disc',(-.083,-.116,.310),(.083,-.116,.310),.038,12)
        g.rod(ALLOY,(.057,-.116,.31),(.071,-.116,.31),.095,18)
        for s in [-1, 1]:
            g.rod('tr_chain',(.069,-.116,.31+s*.094),(.069,yb,r+s*.045),.006,6)
            g.rod(CHROME,(s*.076,-.116,.31),(s*.082,-.116+.13*s,.31+.094*s),.013,6)
            g.box(TRIM,s*.119,-.116+.13*s,.31+.094*s,.098,.063,.024)
    g.rod('tr_disc', (-.085,-.22,.268), (-.21,-.366,.013), .011, 6)
    g.box(TRIM,-.21,-.366,.007,.026,.041,.014)

    # 前叉、头管、车筐和车把。
    g.rod(PAINT, (-.061,yf-.13,.731), (.061,yf-.13,.731), .032, 9)
    g.rod(PAINT, (0,yf-.123,.69),(0,yf-.157,.858),.04 if electric else .026,9)
    g.rod(ALLOY, (0,yf-.149,.80),(0,yf-.20,1.006),.024 if electric else .019,8)
    for s in [-1, 1]:
        g.rod(TRIM, (s*.047,yf-.129,.751), (s*.072,yf+.122,.771), .008, 6)
        grip = .335 if electric else .312
        _tube(g, TRIM if electric else ALLOY, [(0,yf-.20,1.0),(s*.106,yf-.20,1.015),
                          (s*.196,yf-.242,1.052),(s*(grip-.017),yf-.274,1.060)], .014, 7)
        g.rod(TRIM, (s*.211,yf-.246,1.053),(s*grip,yf-.278,1.062),.021,8)
        g.rod(ALLOY,(s*.192,yf-.243,1.047),(s*.295,yf-.234,1.005),.007,6)
        _tube(g, TRIM, [(s*.178,yf-.24,1.048),(s*.136,yf-.175,.939),
                          (s*.049,yf-.17,.861)],.0045,5)
        if electric:
            _tube(g, ALLOY, [(s*.174,yf-.240,1.054),(s*.208,yf-.167,1.216),
                              (s*.238,yf-.151,1.222)],.008,6)
            g.ball(TRIM,s*.252,yf-.154,1.226,.060,.023,.044,10,5)
            g.ball('tr_mirror',s*.252,yf-.173,1.226,.052,.009,.036,10,5)
    _bike_basket(g, yf+.018, .77, .352 if electric else .306)
    if electric:
        g.ball(PAINT,0,yf-.158,1.025,.121,.084,.083,12,7)
        g.ball(LED,0,yf-.093,1.036,.088,.027,.049,10,6)
    else:
        g.rod(TRIM,(0,yf+.118,.808),(0,yf+.176,.808),.031,10)
        g.rod(LED,(0,yf+.176,.808),(0,yf+.184,.808),.026,10)
    return g


def park(col, x, y, a=0, kind='sedan', color='white'):
    """Create an editable linked vehicle. Each of the five styles needs only one mesh."""
    if kind not in _names or color not in _colors:
        raise ValueError(f'Unknown vehicle kind/color: {kind}, {color}')
    _palette()
    name = '街景 · ' + _names[kind] + ' · ' + color
    me = bpy.data.meshes.get(_mesh_names.get(kind, ''))
    if me is None:
        geo = _bike(kind == 'ebike') if kind in ['bike', 'ebike'] else _Car(kind).make()
        ob = geo.finish(name, col)
        me = ob.data
        me.name = '共享交通工具 · ' + _names[kind]
        _mesh_names[kind] = me.name
    else:
        ob = bpy.data.objects.new(name, me)
        col.objects.link(ob)
    slot = ob.material_slots[me.materials.find(PAINT)]
    slot.link = 'OBJECT'
    slot.material = MATS['tr_lac_' + color]
    ob.location = (x, y, 0.)
    ob.rotation_euler.z = a
    return ob
