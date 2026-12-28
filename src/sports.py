"""郸城一高北校区的运动场。坐标来自校门轴线校正后的卫星图，长度以米计。

球场围网独立于校界，绿化、车位和道路由场地模块负责。测量参照及估读依据见
《公寓与运动场》。场地标线为独立薄层几何，便于改色或单独隐藏。
"""
from dc import Geo, collection, mat, label, dupe
from math import pi, tau, sin, cos, asin, acos, sqrt, hypot, ceil
from mathutils import Vector
from north_parts import bevel_box, tube as _tube, ring
import north_fence
import random


X, Y = -53.5, 390.0
R, LANE = 36.5, 1.22
HALF = (200 - pi * (R + .3)) * .5
OUTER = R + 8 * LANE
EPDM, TRACK, GRASS, COURT = .028, .031, .046, .035
BLEACHER_X = -107.55


def _palette():
    for key, color, rough, metal, grain in [
        ('apron', 'BC5E4E', .83, 0, .56),
        ('track', 'AC483B', .86, 0, .54),
        ('fieldA', '568A40', .86, 0, .75),
        ('fieldB', '457538', .86, 0, .75),
        ('court', '387873', .79, 0, .44),
        ('key', 'C86D58', .78, 0, .43),
        ('apron2', 'C58572', .75, 0, .39),
        ('line', 'F8F5E6', .73, 0, .14),
        ('blue', '4CA3B4', .66, 0, 0),
        ('green', '42815A', .70, 0, .07),
        ('yellow', 'F4D682', .71, 0, 0),
        ('sand', 'D6B782', .93, 0, .91),
        ('sand2', 'CDA976', .92, 0, .57),
        ('pole', '1C6A40', .38, .22, .11),
        ('hoop', 'E45923', .37, .36, 0),
        ('net', 'DEDECF', .83, 0, 0),
        ('tt', '3A7898', .52, .02, .13),
        ('tt_legs', '913C35', .43, .38, 0),
        ('tt_net', 'A04D43', .62, .20, 0),
        ('membrane', 'F2EAD7', .63, 0, .20),
        ('truss', 'D8D3C3', .44, .18, .14),
        ('plinth', '405258', .57, .04, .29),
        ('tier', 'DED8C8', .73, 0, .44),
        ('tread', 'AC4733', .74, 0, .33),
        ('riser', '934032', .71, 0, .30),
        ('grate', '595C54', .58, .31, .12),
        ('rubber', '404442', .84, 0, .13),
        ('stone', '4B6064', .53, .03, .38),
        ('mortar', 'A4AAA5', .84, .01, .23),
        ('welt', 'DAD1BD', .50, 0, .19),
        ('seatjoint', 'A29D90', .68, .02, .12),
    ]:
        mat('sp_' + key, color, rough, metal, grain)
    m = mat('sp_board', 'ABCCC0', .17, .12)
    # 透明篮板保留实体边框与反光。
    nt = m.node_tree
    out = next(node for node in nt.nodes if node.type == 'OUTPUT_MATERIAL')
    bsdf = next(node for node in nt.nodes if node.type == 'BSDF_PRINCIPLED')
    if not any(node.type == 'MIX_SHADER' for node in nt.nodes):
        clear = nt.nodes.new('ShaderNodeBsdfTransparent')
        clear.location = (120, 330)
        mix = nt.nodes.new('ShaderNodeMixShader')
        mix.location = (440, 100)
        out.location = (680, 100)
        mix.inputs[0].default_value = .19
        nt.links.new(clear.outputs[0], mix.inputs[1])
        nt.links.new(bsdf.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])


def _patch(g, m, pts, z):
    """Single-sided paint or bond layer facing upwards."""
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) < 0:
        pts = pts[::-1]
    g.face(m, [(x, y, z) for x, y in pts])


def _rect(g, m, x, y, w, d, z):
    l, r, b, t = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    g.face(m, [(l, b, z), (r, b, z), (r, t, z), (l, t, z)])


def _stroke(g, m, p, q, w, z):
    x, y = p
    u, v = q
    fac = w * .5 / hypot(u - x, v - y)
    a, b = (v - y) * fac, (x - u) * fac
    g.face(m, [(x + a, y + b, z), (u + a, v + b, z),
               (u - a, v - b, z), (x - a, y - b, z)])


def _disk(g, m, x, y, r, z, n=40):
    g.face(m, [(x + r * cos(tau * i / n), y + r * sin(tau * i / n), z)
               for i in range(n)])


def _arc(g, m, x, y, r, w, z, a=0, b=tau, n=64):
    """Flat, connected concentric strips with shared vertices at the seam."""
    loop = abs(b - a - tau) < 1e-8
    count = n if loop else n + 1
    verts, faces = [], []
    for i in range(count):
        t = a + (b - a) * i / n
        for rr in (r - w / 2, r + w / 2):
            verts.append((x + rr * cos(t), y + rr * sin(t), z))
    for i in range(n):
        j = (i + 1) % count
        faces.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
    g.mesh(m, verts, faces)


def _measured_pos(index, distance, radial, ahead=0.):
    """按该道测量线，从 400 m 起跑标记沿逆时针方向前进。"""
    inner = R + LANE * index
    rm = inner + (.2 if index else .3)
    r = inner + radial
    length = 4*HALF + tau*rm
    station = (length - 400. + distance) % length
    turn = pi*rm
    if station < turn:
        t = pi + station/rm
        return (X+r*cos(t)-ahead*sin(t), Y-HALF+r*sin(t)+ahead*cos(t))
    if station < turn + 2*HALF:
        return (X+r, Y-HALF+station-turn+ahead)
    if station < 2*turn + 2*HALF:
        t = (station-turn-2*HALF)/rm
        return (X+r*cos(t)-ahead*sin(t), Y+HALF+r*sin(t)+ahead*cos(t))
    return (X-r, Y-HALF+length-station-ahead)


def _stencil(mesh):
    """保留数字喷涂面，留出贯穿圆孔的窄模板桥。相同字形仅处理一次。"""
    if mesh.get('模板桥_mm'):
        return
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < .9], context='FACES')
    for pos in (-.007, .007):
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces],
                               plane_co=(pos,0,0), plane_no=(1.,0,0), dist=.000001)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) < .006999],
                     context='FACES')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mesh['模板桥_mm'] = 14


def _oval(g, m, r, w, z):
    for k in [-1, 1]:
        _rect(g, m, X + k * r, Y, w, 2 * HALF, z)
        a = 0 if k > 0 else pi
        _arc(g, m, X, Y + k * HALF, r, w, z, a, a + pi, 176)


def _ground(col):
    g = Geo()
    # 北侧弧边在教学区实景中与两片种植池相接，东南侧则为直边。
    rad = OUTER + .93
    low_a = asin((457.6 - Y - HALF) / rad)
    high_a = pi - asin((464.4 - Y - HALF) / rad)
    outline = [(-112, 299.6), (2.7, 299.6), (2.7, 457.6)]
    for i in range(73):
        a = low_a + (high_a - low_a) * i / 72
        outline.append((X + rad * cos(a), Y + HALF + rad * sin(a)))
    outline.extend([(-112, 464.4)])
    g.slab('sp_apron', outline, 0, EPDM)
    g.base('sp_apron2', -41, 284.3, 0, 120, 30.6, EPDM)
    g.base('sp_apron2', 10.85, 344.2, 0, 16.3, 89.2, EPDM)
    g.slab('sp_court', [(2.7, 388.8), (19, 388.8), (19, 480),
                        (-2.5, 480), (-2.5, 462), (2.7, 462)], 0, COURT)
    g.base('paver', -106.4, Y, EPDM, 11.2, 130, .013)
    g.finish('场地基层 · 塑胶缓冲区、球场间带与观众席前铺地', col, (X, Y, 0))


def _track(col):
    m = 'sp_line'
    z = TRACK + .001
    g = Geo()
    _oval(g, 'sp_track', R + 4 * LANE, 8 * LANE, TRACK)
    # 西侧 100 m、110 m 起跑区与终点缓冲段。
    _rect(g, 'sp_track', X - R - 4 * LANE, Y + 1.5, 8 * LANE, 139.0, TRACK - .0015)
    ob = g.finish('400 米田径场 · 八道聚氨酯跑道', col, (X, Y, 0))
    ob['内缘半径_m'] = R
    ob['直道_m'] = 2 * HALF
    ob['跑道宽_m'] = LANE
    ob['第一道测量线周长_m'] = 4 * HALF + tau * (R + .30)
    ob['道数'] = 8
    g = Geo()
    for i in range(9):
        r = R + i * LANE
        _oval(g, m, r, .05, z)
        x = X - r
        # 弯道内的直道延伸线画为虚线。弯道外一段为连续线。
        past = sqrt(max(0, OUTER * OUTER - r * r))
        for s, ymax in [(-1, 68.0), (1, 71.0)]:
            run = ymax - HALF
            end = min(past, run)
            d = .09
            while d < end - .05:
                mark = min(.42, end - d)
                _rect(g, m, x, Y + s * (HALF + d + mark / 2), .05, mark, z + .001)
                d += .86
            if run > end:
                _rect(g, m, x, Y + s * (HALF + (end + run) * .5),
                      .05, run - end, z + .001)
    finish = Y - HALF
    for pos in [finish, finish + 100, finish + 110]:
        _rect(g, m, X - R - 4 * LANE, pos, 8 * LANE + .05, .057, z + .002)
    for i in range(8):
        r = R + i*LANE
        def p(station, across, ahead=0.):
            return _measured_pos(i,station,across,ahead)
        # 内外道测量线不同。两百米、四百米前伸及接力区均沿弧长计算。
        if i:
            _stroke(g,m,p(0,0),p(0,LANE),.050,z+.002)
        _stroke(g,m,p(200,0),p(200,LANE),.050,z+.002)
        for leg in (100., 200., 300.):
            if leg != 200.:
                _stroke(g,m,p(leg,.09),p(leg,LANE-.09),.050,z+.002)
            for delta, direction in ((-20.,1.),(10.,-1.)):
                s = leg+delta
                _stroke(g,'sp_yellow',p(s,.03),p(s,1.13),.05,z+.003)
                _stroke(g,'sp_yellow',p(s,1.13),p(s,1.236,.106*direction),.05,z+.004)
        # 三项跨栏的栏位均贴着两侧分道线，长、短边分别为 100、50 mm。
        for j in range(10):
            for across in (.075, LANE-.075):
                for length, first, space, colkey in ((110,13.72,9.14,'sp_blue'),
                                                      (100,13.,8.5,'sp_yellow')):
                    yy = finish + length - first - j*space - .025
                    _rect(g,colkey,X-r-across,yy,.10,.05,z+.003)
                distance = 45. + 35*j + .025
                _stroke(g,'sp_green',p(distance,across-.05),p(distance,across+.05),.05,z+.005)
    ob = g.finish('白色分道线 · 弯道前伸、接力区与跨栏标识', col, (X, Y, 0))
    ob.visible_shadow = False
    for i in range(8):
        for y, name in [(finish + 111.0, '起跑'), (finish + 1.04, '终点')]:
            number = label(col, f'西直道 · {name} {i + 1}', str(i + 1),
                           X - R - (i + .5) * LANE, y, z + .002,
                           .40 if i == 0 else .57, 1.08, m, pi, .0012, 'bold', pi / 2)
            if i:
                _stencil(number.data)
            number.visible_shadow = False
    _track_drains(col)


def _track_drains(col):
    # 直道草坪外沿可见周期性白框排水口。避开边线、起跑线和弯道交点。
    g = Geo()
    for side in (-1,1):
        x = X + side * (R - .398)
        for i in range(21):
            y = Y + (i-10)*4.
            g.base('sp_grate',x,y,EPDM,.484,.239,.006)
            for k in (-1,1):
                g.box('paint',x,y+k*.116,EPDM+.008,.498,.021,.008)
                g.box('paint',x+k*.237,y,EPDM+.0085,.025,.211,.009)
            for j in range(-5,6):
                g.box('trim',x+j*.04,y,EPDM+.007,.017,.21,.008)
    g.finish('田径场 · 草坪两侧嵌入式排水箅',col,(X,Y,0))


def _jump(col):
    g = Geo()
    x, y = -29.0, 448.0
    board = -35.1
    start = board - 40.
    end = x - 4.10 - .118
    z = EPDM+.008
    _rect(g,'sp_track',(start+end)/2,y,end-start,2.78,z)
    for s in (-1,0,1):
        _rect(g,'sp_line',(start+end)/2,y+s*1.22,end-start,.05,z+.002)
    for off in (-.61,.61):
        # 木质板在白色边缘线之间。板后为深色卡槽和接缝。
        g.base('sp_rubber',board+.05,y+off,EPDM,.33,1.216,.012)
        g.base('paint',board,y+off,z+.004,.2,1.207,.004)
        g.base('sp_riser',board+.153,y+off,z+.004,.094,1.207,.004)
        for j in (-1,1):
            for k in (-1,1):
                g.cyl('metal',board+k*.071,y+off+j*.55,z+.0085,.006,.0019,8)
    # 双道共用砂池。嵌条与跑道面近齐平，在沙面外做接砂槽及条形盖板。
    for s in (-1,1):
        bevel_box(g,'cream',x,y+s*2.06,EPDM+.011,8.44,.12,.022,.004)
        bevel_box(g,'cream',x+s*4.16,y,EPDM+.011,.12,4.,.022,.004)
        g.base('sp_grate',x,y+s*2.264,EPDM,8.44,.28,.007)
        for j in range(140):
            g.base('cap',x+(j-69.5)*.0602,y+s*2.264,EPDM+.007,.052,.277,.01)
    ob = g.finish('北弯道 · 跳远双助跑道与沙坑',col,(x,y,0))
    ob['双道各宽_m'] = 1.22
    ob['助跑起点到起跳线_m'] = board+.10-start
    ob['起跳板到沙池_m'] = x - 4.1 - board - .10
    ob['说明'] = '据北弯道卫星影像浅色矩形和双线估读，用途待核'
    # 沙面用确定性的缓坡和耙痕，中心轻微起伏，边缘收回包边下。
    g = Geo()
    rng = random.Random(9917)
    nx, ny = 70, 48
    verts, faces = [], []
    for i in range(nx+1):
        u = i/nx
        for j in range(ny+1):
            v = j/ny
            a = 8.206*(u-.5)
            b = 4.006*(v-.5)
            blend = min(1.,u*12,(1-u)*12,v*10,(1-v)*10)
            t = (sin(3.7*a+.8*b)*.004 + sin(4.81*b-1.4*a)*.005
                 + cos(tau*(v*16+.09*sin(1.24*a)))*.0034 + rng.uniform(-.002,.002))
            verts.append((x+a,y+b,EPDM+.008+blend*(.008+t)))
            if i<nx and j<ny:
                k = i*(ny+1)+j
                faces.append((k,k+ny+1,k+ny+2,k+1))
    g.mesh('sp_sand',verts,faces,smooth=True)
    g.finish('北弯道 · 砂池细砂与整平耙痕',col,(x,y,0))


def _soccer(col):
    # 校正影像上端线约为 Y342、438，边线 X-87.5、-19.5。
    w, l, z, m = 34.0, 48.0, GRASS + .005, 'sp_line'
    g = Geo()
    # 25 幅齐平拼接的草皮共用缝边顶点，围边收至同一条底边。
    vs = [(X+s*35.5,Y-50+4*i,h) for i in range(26) for h in (EPDM,GRASS) for s in (-1,1)]
    faces, mats = [(0,1,3,2),(100,102,103,101)], ['sp_fieldB']*2
    for i in range(25):
        j = 4*i
        faces.extend([(j,j+4,j+5,j+1),(j+1,j+5,j+7,j+3),
                      (j,j+2,j+6,j+4),(j+2,j+3,j+7,j+6)])
        mats.extend(['sp_fieldB']*3+['sp_fieldA' if i%2 else 'sp_fieldB'])
    g.mesh('sp_fieldB',vs,faces)
    g.mi = [g.slot(key) for key in mats]
    ob = g.finish('足球场 · 交替铺向的 25 幅人造草皮', col, (X, Y, 0))
    ob['外框估读_m'] = '96 × 68'
    g = Geo()
    _arc(g, m, X, Y, 9.15, .110, z, n=112)
    _disk(g, m, X, Y, .15, z + .002, 20)
    _rect(g, m, X, Y, 2 * w, .110, z + .001)
    for s in [-1, 1]:
        _rect(g, m, X + s * w, Y, .110, 2 * l, z)
        _rect(g, m, X, Y + s * l, 2 * w, .110, z + .001)
        for depth, width in [(16.5, 40.32), (5.5, 18.32)]:
            _rect(g, m, X, Y + s * (l - depth), width + .110, .110, z + .001)
            for k in [-1, 1]:
                _rect(g, m, X + k * width * .5, Y + s * (l - depth * .5),
                      .110, depth - .11, z)
        a = -s * pi * .5
        alpha = acos(5.5 / 9.15)
        _arc(g, m, X, Y + s * (l - 11), 9.15, .110, z + .002,
             a - alpha, a + alpha, 42)
        _disk(g, m, X, Y + s * (l - 11), .145, z + .001, 20)
        for k in [-1, 1]:
            a = {(1, 1): pi, (1, -1): pi / 2, (-1, 1): -pi / 2, (-1, -1): 0}[(k, s)]
            _arc(g, m, X + k * w, Y + s * l, 1.0, .11, z + .002, a, a + pi / 2, 16)
            # 卫星图可见两侧短框，保留横场训练的地面白线。
            yy = Y + s * 22.15
            for sign in [-1, 1]:
                _rect(g, m, X + k * 34.8, yy + sign * 2.6, 1.45, .08, z + .001)
            _rect(g, m, X + k * 35.46, yy, .08, 5.2, z + .002)
    ob = g.finish('足球场 · 中圈、禁区、角球弧及训练线', col, (X, Y, 0))
    ob.visible_shadow = False
    _goal(col)


def _goal(col):
    y, h, span, z = Y + 48, 2.495, 3.715, GRASS
    g = Geo()
    # 门柱中心距取 7.43 m，管外径 110 mm，横梁下表面离草皮 2.44 m。
    for side in (-1,1):
        x = X + side*span
        g.rod('white',(x,y,z+.112),(x,y,z+h),.055,24)
        g.cyl('metal',x,y,z+.079,.074,.094,20)
        g.cyl('sp_rubber',x,y,z+.132,.067,.018,20)
        g.cyl('white',x,y,z+.016,.103,.032,20)
        g.rod('white',(x,y+.056,z+.035),(x,y+1.93,z+.035),.035,12)
        g.rod('white',(x,y,z+h),(x,y+1.09,z+2.36),.025,12)
        g.rod('white',(x,y+1.09,z+2.36),(x,y+1.93,z+.035),.026,12)
        g.rod('white',(x,y+.018,z+2.01),(x,y+.48,z+2.438),.022,10)
        for dz in (.20,1.94,2.385):
            g.cyl('white',x,y,z+dz,.059,.059,18)
            g.rod('metal',(x+side*.054,y,z+dz),(x+side*.067,y,z+dz),.011,6)
        for dy,dz,r in [(1.09,2.36,.036),(1.93,.035,.034)]:
            g.rod('white',(x-.038,y+dy,z+dz),(x+.038,y+dy,z+dz),r,12)
        # 场地锚板与两枚地脚，净场方向留空。
        for dy in (.20,1.87):
            bevel_box(g,'metal',x,y+dy,z+.008,.17,.121,.016,.003)
            for s in (-1,1):
                g.cyl('steel',x+s*.066,y+dy,z+.019,.010,.014,6)
    for d,dz,r in [(0,h,.055),(1.09,2.36,.021),(1.93,.035,.033)]:
        end = span + (.055 if not d else 0)
        g.rod('white',(X-end,y+d,z+dz),(X+end,y+d,z+dz),r,24)
    ob = g.finish('足球 · 北端铝合金球门 7.32 × 2.44 m',col,(X,y,0))
    ob['门柱净距_m'] = 2*(span-.055)
    ob['横梁下缘净高_m'] = h-.055
    copy = dupe(ob,'足球 · 南端铝合金球门 7.32 × 2.44 m',col,(0,-96,0))
    copy.rotation_euler.z = pi

    # 两个方向取同一张弛垂曲面的交点。横绳每五目一个节点，纵绳按插值贴合横绳。
    nx, roof_rows, back_rows = 60, 9, 20
    def grid(i,j):
        t = -1 + 2*i/nx
        w0 = -1 + 2*(i//5*5)/nx
        w1 = w0 + 10/nx
        f = 1 - (w0*w0 + (w1*w1-w0*w0)*(i%5)/5)
        if j<=roof_rows:
            u = j/roof_rows
            depth = 1.09*u
            dz = h-.135*u-.092*f*sin(pi*u)
        else:
            u = (j-roof_rows)/back_rows
            depth = 1.09+.84*u+.187*f*sin(pi*u)
            dz = 2.36-2.325*u
        return (X+t*span,y+depth,z+dz)
    g = Geo()
    last = roof_rows+back_rows
    for i in range(1,nx):
        _tube(g,'sp_net',[grid(i,j) for j in range(last+1)],.0033,4)
        if i%3==0:
            for j,rr in [(0,.056),(last,.034)]:
                ring(g,'sp_net',grid(i,j),(0,1,0),(0,0,1),rr,.0037,10,4)
    for j in range(1,last):
        if j!=roof_rows:
            _tube(g,'sp_net',[grid(i,j) for i in range(0,nx+1,5)],.0033,4)
    for i in (0,nx):
        x = X + (span if i else -span)
        for j in range(roof_rows+1,last):
            pt = grid(i,j)
            g.rod('sp_net',(x,y+.024,pt[2]),pt,.0033,4)
            if j%3==0:
                ring(g,'sp_net',(x,y,pt[2]),(1,0,0),(0,1,0),.056,.0037,10,4)
        for j in range(1,16):
            d = j*1.93/16
            top = h-.135*d/1.09 if d<=1.09 else 2.36-2.325*(d-1.09)/.84
            g.rod('sp_net',(x,y+d,z+.035),(x,y+d,z+top),.0033,4)
    ob = g.finish('足球 · 北端球网与侧网',col,(X,y,0))
    copy = dupe(ob,'足球 · 南端球网与侧网',col,(0,-96,0))
    copy.rotation_euler.z = pi


def _basketball_floor(col, x, y):
    g = Geo()
    g.base('sp_court', x, y, EPDM, 15.10, 28.10, COURT - EPDM)
    z = COURT + .004
    line = 'sp_line'
    _disk(g, 'sp_key', x, y, 1.775, z - .002, 80)
    _arc(g, line, x, y, 1.775, .05, z + .001, n=80)
    _rect(g, line, x, y, 15, .05, z + .002)
    for sign in [-1, 1]:
        _rect(g, line, x + sign * 7.525, y, .05, 28.10, z)
        _rect(g, line, x, y + sign * 14.025, 15, .05, z)
        free_throw = y + sign * 8.225
        ring = y + sign * 12.425
        _rect(g, 'sp_key', x, y + sign * 11.1, 4.90, 5.80, z - .002)
        _rect(g, line, x, free_throw, 4.9, .050, z + .001)
        a = pi if sign > 0 else 0.
        _arc(g, line, x, free_throw, 1.775, .05, z + .002, a, a + pi, 40)
        for i in range(8):
            start = a + pi + pi * (i + .19) / 8
            _arc(g, line, x, free_throw, 1.775, .05, z + .002, start, start + .23, 5)
        _arc(g, line, x, ring, 1.275, .05, z + .001, a, a + pi, 32)
        start = acos(6.575 / 6.725)
        _arc(g, line, x, ring, 6.725, .05, z + .001, a + start, a + pi - start, 84)
        short = 1.575 + 6.725 * sin(start)
        for side in [-1, 1]:
            _rect(g, line, x + side * 2.425, y + sign * 11.1, .05, 5.8, z)
            for offset in [1.75, 2.60, 3.00, 3.85, 4.70]:
                _rect(g, line, x + side * 2.51, y + sign * (14 - offset),
                      .12, .05 if offset != 2.60 else .32, z + .001)
            _rect(g, line, x + side * 6.575, y + sign * (14 - short / 2), .05, short, z)
            _rect(g, line, x + side * 1.275, ring + sign * .1875, .05, .375, z)
    ob = g.finish('篮球 · 南列 01 ｜ 28 × 15 m', col, (x, y, 0))
    ob.visible_shadow = False
    return ob


def _basketball_hoop(col, x, y):
    """实拍绿色方钢独柱架。北端以端线中点为枢轴，南端共用网格旋转 180°。"""
    g = Geo()
    py = y+.61
    by = y-1.20
    rim_y = y-1.576
    ring_z = COURT+3.05-.010
    green = 'sp_pole'
    bevel_box(g,'steel',x,py,EPDM+.015,.39,.406,.03,.005)
    bevel_box(g,green,x,py,EPDM+1.966,.223,.232,3.874,.008)
    bevel_box(g,green,x,py,EPDM+.156,.267,.267,.25,.006)
    bevel_box(g,green,x,py,EPDM+.291,.249,.253,.024,.003)
    for s in (-1,1):
        for k in (-1,1):
            xx,yy = x+s*.151, py+k*.156
            g.cyl('metal',xx,yy,EPDM+.033,.022,.008,12)
            g.cyl('steel',xx,yy,EPDM+.048,.016,.025,6)
            g.cyl('metal',xx,yy,EPDM+.061,.009,.012,10)
        # 底座加劲斜板和主梁加强撑。
        for k in (-1,1):
            profile = [(x+.132*s,EPDM+.03),(x+.181*s,EPDM+.03),(x+.132*s,EPDM+.169)]
            _extrude_steps(g,green,profile if s>0 else profile[::-1],
                           py+.078*k-.008,py+.078*k+.008)
    bevel_box(g,green,x,(py+by+.033)/2,COURT+3.024,.172,py-by-.033,.134,.006)
    bevel_box(g,green,x,py,COURT+3.908,.69,.175,.098,.005)
    bevel_box(g,green,x,by+.054,COURT+3.01,.39,.08,.226,.004)
    for s in (-1,1):
        _tube(g,green,[(x+.24*s,py,COURT+3.906),
                       (x+.39*s,py-.45,COURT+3.815),
                       (x+.68*s,by+.438,COURT+3.827),
                       (x+.86*s,by+.046,COURT+3.91)],.029,9)
        g.rod(green,(x+.1*s,py-.112,COURT+3.875),
              (x+.059*s,by+.39,COURT+3.046),.026,9)
        g.rod(green,(x+.859*s,by+.046,COURT+3.90),
              (x,by+.416,COURT+3.029),.023,9)
        g.rod(green,(x+.85*s,by+.051,COURT+2.943),
              (x+.064*s,by+.32,COURT+3.008),.021,8)
        for dh in (2.94,3.89):
            bevel_box(g,green,x+.858*s,by+.054,COURT+dh,.083,.073,.078,.004)
            g.rod('metal',(x+.858*s,by+.085,COURT+dh),
                  (x+.858*s,by+.102,COURT+dh),.013,6)
    # 前表面距端线 1.20 m。外框 1.80 × 1.05 m，白边及瞄准框线宽均为 50 mm。
    g.box('sp_board',x,by+.006,COURT+3.425,1.8,.012,1.05)
    for s in (-1,1):
        bevel_box(g,green,x+.878*s,by+.034,COURT+3.425,.044,.043,1.05,.003)
        bevel_box(g,green,x,by+.037,COURT+3.425+s*.503,1.712,.049,.044,.003)
        g.box('paint',x+.875*s,by-.0015,COURT+3.425,.05,.003,1.05)
        g.box('paint',x,by-.0015,COURT+3.425+s*.5,1.70,.003,.05)
        g.box('paint',x+.27*s,by-.0015,COURT+3.225,.05,.003,.45)
        g.box('paint',x,by-.0015,COURT+3.225+s*.2,.49,.003,.05)
    bevel_box(g,'sp_hoop',x,by-.086,ring_z-.029,.155,.151,.055,.005)
    bevel_box(g,'sp_hoop',x,by-.025,ring_z-.081,.22,.034,.181,.004)
    for s in (-1,1):
        for dz in (-.015,-.148):
            g.rod('metal',(x+s*.084,by-.038,ring_z+dz),
                  (x+s*.084,by-.052,ring_z+dz),.009,6)
        g.rod('sp_hoop',(x+s*.046,by-.037,ring_z-.126),
              (x+s*.109,by-.17,ring_z-.003),.009,8)
    ring(g,'sp_hoop',(x,rim_y,ring_z),(1,0,0),(0,1,0),.235,.010,48,8)
    for k in range(12):
        a = tau*k/12
        # 挂耳退到篮圈内缘之外，以免进入直径 450 mm 的净空。
        ring(g,'sp_hoop',(x+.2375*cos(a),rim_y+.2375*sin(a),ring_z-.011),
             (cos(a),sin(a),0),(0,0,1),.009,.0025,8,5)
        for sign in (-1,1):
            path = []
            for j,r in enumerate((.2375,.179,.140,.122,.127,.130)):
                a = tau/12*(k+sign*j*.5)
                path.append((x+r*cos(a),rim_y+r*sin(a),ring_z-.021-j*.080))
            _tube(g,'sp_net',path,.00275,n=5)
    ob = g.finish('篮架 · 南列 01 北端',col,(x,y,0))
    ob['篮圈顶缘相对场地_m'] = 3.05
    ob['篮圈内径_m'] = .45
    ob['篮板含边框_m'] = '1.80 × 1.05'
    return ob


def _basketball(courts, apparatus):
    sites = [(-88 + 16.5 * i, 284, f'南列 {i + 1:02d}') for i in range(7)]
    sites.extend((11, 314 + 30 * i, f'东列 {i + 1:02d}') for i in range(3))
    x0, y0, _ = sites[0]
    court = _basketball_floor(courts, x0, y0)
    hoop = _basketball_hoop(apparatus, x0, y0 + 14)
    for i, (x, y, title) in enumerate(sites):
        if i:
            dupe(court, '篮球 · ' + title + ' ｜ 28 × 15 m', courts, (x - x0, y - y0, 0))
            dupe(hoop, '篮架 · ' + title + ' 北端', apparatus, (x - x0, y - y0, 0))
        copy = dupe(hoop, '篮架 · ' + title + ' 南端', apparatus, (x - x0, y - y0 - 28, 0))
        copy.rotation_euler.z = pi


def _table():
    """蓝色整台、两副交叉拱管。原点在脚板中心，顶面距铺地 760 mm。"""
    g = Geo()
    red = 'sp_tt_legs'
    bevel_box(g,'sp_tt',0,0,.734,2.74,1.525,.052,.005)
    g.box('white',0,0,.761,2.70,.003,.002)
    bevel_box(g,'sp_tt_net',0,0,.8325,.017,1.83,.145,.003)
    g.box('paint',0,0,.90875,.023,1.83,.0075)
    for s in (-1,1):
        g.box('white',s*1.36,0,.761,.02,1.525,.002)
        g.box('white',0,s*.7525,.761,2.70,.020,.002)
        bevel_box(g,red,s*.41,0,.67,.074,1.32,.08,.005)
        bevel_box(g,red,0,s*.555,.682,2.43,.064,.052,.004)
        bevel_box(g,red,0,s*.895,.804,.045,.042,.225,.004)
        bevel_box(g,red,0,s*.797,.689,.132,.244,.032,.004)
        for k in (-1,1):
            for dz in (.798,.874):
                g.rod('metal',(k*.019,s*.896,dz),(k*.028,s*.896,dz),.007,6)
            g.cyl('metal',k*.047,s*.704,.67,.009,.019,8)
        for edge in (-1,1):
            v = edge*(.55+.023*s)
            pts = [(s*(.41+.82*cos(pi*i/20)),v,.021+.644*sin(pi*i/20))
                   for i in range(21)]
            _tube(g,red,pts,.021,8)
            for u in (1.23,-.41):
                bevel_box(g,'steel',s*u,v,.012,.114,.097,.024,.003)
                for h in (-1,1):
                    g.cyl('metal',s*u+h*.042,v,.027,.009,.012,6)
                g.cyl(red,s*u,v,.036,.025,.026,10)
            # 管托扣在弧形支架顶和横梁之间。
            g.box('metal',.41*s,v,.636,.051,.052,.021)
    return g


def _table_tennis(col):
    # 19 级影像中桌面及其阴影可分辨，行列有错位，位置和台数按图估读。
    # 元组为 X、Y、是否南北向。北端和西南角没有硬套等距阵列。
    groups = {
        '东北 1': [(-.5, 472.3, 1), (3.6, 475.6, 0), (15.2, 475.6, 0),
                 (2.9, 471.6, 1), (7.6, 470.3, 0), (13.1, 470, 1), (16.6, 470.1, 1),
                 (5.8, 466.3, 0), (16.6, 464.1, 1), (13.5, 463, 1),
                 (4.0, 461.7, 1), (9.1, 462.0, 0)],
        '东北 2': [(4.35, 455.2, 1), (8.3, 455.5, 1), (12.3, 455.5, 1), (16.4, 455.3, 1),
                 (11.8, 450.4, 0), (16.9, 447.9, 1), (4.3, 447.5, 1), (8.1, 447.1, 1),
                 (11.5, 442.4, 0), (16.9, 440, 1), (4.25, 439.5, 1), (7.8, 438.0, 1)],
        '东北 3': [(12.4, 436.0, 0), (17.0, 434.3, 1), (4.1, 431.5, 1),
                 (9.7, 430.9, 0), (9.45, 425.1, 1), (4.25, 424.8, 1),
                 (13.3, 424.7, 1), (16.7, 424.6, 1), (17.0, 418, 1),
                 (4.05, 417.8, 1), (7.0, 417.6, 1), (11.9, 416.4, 0)],
        '东北 4': [(17.1, 411.2, 1), (4.5, 410.3, 1), (9.5, 408.9, 1),
                 (13.2, 408.8, 1), (17.0, 404.0, 1), (13.45, 403.1, 1),
                 (4.7, 403.0, 1), (9.3, 402.3, 1), (14.1, 397.0, 0),
                 (8.5, 395.7, 1), (4.35, 395.2, 1), (13.5, 393.1, 0)],
        '西南 1': [(-108.2, 324.0, 0), (-108.8, 321.1, 0), (-108.2, 318.0, 0),
                 (-108.7, 314.7, 0), (-109.0, 311.6, 0), (-101.4, 322.0, 0),
                 (-101.45, 316.6, 0), (-102.4, 310.1, 0), (-101.5, 306.2, 0),
                 (-103.8, 302.3, 0)],
        '西南 2': [(-97.7, 295.6, 0), (-97.4, 290.0, 0), (-97.5, 285.6, 0),
                 (-97.0, 281.8, 0), (-97.1, 278.0, 0), (-97.6, 274.8, 0)]
    }
    master = None
    for name, sites in groups.items():
        for j, (x, y, cross) in enumerate(sites):
            title = '露天乒乓球台 · ' + name if j==0 else f'乒乓 · {name}  第{j+1:02d}台'
            if master is None:
                master = ob = _table().finish(title,col)
            else:
                ob = dupe(master,title,col)
            ob.location = (x,y,COURT if x>-20 else EPDM)
            ob.rotation_euler.z = pi/2 if cross else 0.
            ob['球台尺寸_m'] = '2.74 × 1.525 × 0.76'
            if not j:
                ob['数量_估读'] = len(sites)
            elif '数量_估读' in ob:
                del ob['数量_估读']


def _rail(g, p, q, height=.98, step=1.45, bars=1, metal='metal', skip_ends=()):
    a, b = Vector(p), Vector(q)
    n = max(1, ceil((b - a).length / step))
    head = Vector((0, 0, height))
    for i in range(n + 1):
        if (i == 0 and 0 in skip_ends) or (i == n and 1 in skip_ends):
            continue
        pt = a.lerp(b, i / n)
        g.rod(metal,tuple(pt+Vector((0,0,.041))),tuple(pt+head),.024,10)
        g.cyl('trim',pt.x,pt.y,pt.z+.012,.048,.024,10)
        g.cyl(metal,pt.x,pt.y,pt.z+.041,.028,.036,10)
    for k in range(bars):
        delta = head * (1 - k * .29)
        g.rod(metal,tuple(a+delta),tuple(b+delta),.032 if k==0 else .019,12)


def _extrude_steps(g, material, profile, low, high):
    """Extrude a CCW XZ profile across the seating bay along Y."""
    n = len(profile)
    v = [(x, y, z) for y in (low, high) for x, z in profile]
    f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    f.extend([(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    g.mesh(material, v, f)


def _stand_wing(col):
    # 原照片为白色混凝土阶梯、红色上下通道和深色勒脚，并未固定安装单椅。
    xc, y0, y1 = BLEACHER_X, Y + 15.4, Y + 62.8
    yc = .5 * (y0 + y1)
    front, back, floor = xc + 3.75, xc - 3.75, .041
    first, depth, edge = .54, .765, .87
    rise, count = .345, 7
    top = first + rise * count
    g, rails = Geo(), Geo()
    g.base('sp_plinth', xc, yc, floor, 7.50, y1 - y0, .40)
    steps = [(y0 + .24, y0 + 1.84), (yc - .82, yc + .82), (y1 - 1.84, y1 - .24)]
    sections = [(steps[0][1], steps[1][0]), (steps[1][1], steps[2][0])]
    for is_aisle, segments in [(False, sections), (True, steps)]:
        n = count * (2 if is_aisle else 1)
        run = depth * count / n
        riser = rise * count / n
        profile = [(front, floor + .40), (front, first), (front - edge, first)]
        for i in range(n):
            x, z = front - edge - i * run, first + (i + 1) * riser
            profile.extend([(x, z), (x - run, z)])
        profile.extend([(back, top), (back, floor + .40)])
        for a, b in segments:
            _extrude_steps(g, 'sp_tread' if is_aisle else 'sp_tier', profile, a, b)
            if is_aisle:
                for i in range(3):
                    h = (first - floor) * (i + 1) / 3
                    g.base('sp_riser', front + .30 * (2.5 - i), (a + b) / 2,
                           floor, .30, b - a, h)
                    bevel_box(g,'cream',front+.30*(3-i)-.04,(a+b)/2,
                              floor+h+.003,.065,b-a-.062,.009,.002)
                for i in range(n):
                    x = front - edge - i * run
                    bevel_box(g,'cream',x-.038,(a+b)/2,first+(i+1)*riser+.003,
                              .057,b-a-.070,.009,.002)
            elif b - a > 2:
                _rail(rails, (front - .05, a, first), (front - .05, b, first), height=.90)
                # 浅色预制座阶压边、滴水缝和分段伸缩缝。
                for j in range(n):
                    xx, zz = front-edge-j*run,first+(j+1)*riser
                    bevel_box(g,'ivory',xx-.025,(a+b)/2,zz-.014,
                              .066,b-a-.020,.037,.005)
                    g.box('sp_seatjoint',xx+.002,(a+b)/2,zz-.058,.006,b-a-.034,.010)
                    for h in range(1,7):
                        yy = a+(b-a)*h/7
                        _rect(g,'sp_seatjoint',xx-run*.5-.035,yy,run-.087,.009,zz+.0018)
                        g.box('sp_seatjoint',xx+.001,yy,zz-riser/2-.033,.004,.009,riser-.079)
    # 实景看台两端为有斜压顶的实墙，扶手随之放坡。
    a = front-edge+.18
    b = a-count*depth
    z0,z1 = first+.235, top+.235
    side_profile = [(front,floor+.40),(front,z0),(a,z0),(b,z1),
                    (back,z1),(back,floor+.40)]
    _rail(rails,(back+.09,y0+.258,top),(back+.09,y1-.258,top),height=1.08,bars=3)
    for y in (y0+.12,y1-.12):
        _extrude_steps(g,'sp_tier',side_profile,y-.12,y+.12)
        _extrude_steps(g,'ivory',[(front+.009,z0),(front+.009,z0+.052),(a,z0+.052),
                                  (b,z1+.052),(back-.009,z1+.052),(back-.009,z1),
                                  (b,z1),(a,z0)],y-.14,y+.14)
        _rail(rails,(a,y,z0+.046),(b,y,z1+.046),height=.80,bars=2)
        _rail(rails,(b,y,z1+.046),(back+.09,y,z1+.046),height=.80,bars=2,skip_ends=(0,))
        _rail(rails,(a,y,z0+.046),(front-.07,y,z0+.046),height=.80,bars=2,skip_ends=(0,))
        g.rod('metal',(back+.09,y,z1+.846),(back+.09,y+(.138 if y<yc else -.138),
              top+1.08),.032,12)
    ob = g.finish('西看台 · 北翼阶梯与红色踏步', col, (xc, yc, 0))
    dupe(ob, '西看台 · 南翼阶梯与红色踏步', col, (0, -2 * (yc - Y), 0))
    ob = rails.finish('西看台 · 北翼不锈钢栏杆', col, (xc, yc, 0))
    dupe(ob, '西看台 · 南翼不锈钢栏杆', col, (0, -2 * (yc - Y), 0))
    # 两翼灯柱均朝东，灯头与挡板参照全景照。
    g = Geo()
    xp, yp = back + .68, y1 - 4.3
    g.cyl('metal', xp, yp, top + .13, .145, .26, 12)
    g.rod('white', (xp, yp, top + .18), (xp, yp, top + 4.86), .089, 12, .062)
    bevel_box(g,'alum',xp,yp,top+4.18,.167,.50,1.50,.014)
    bevel_box(g,'steel',xp,yp,top+4.90,.21,1.11,.10,.008)
    for h in (.24,3.56,4.74):
        g.cyl('metal',xp,yp,top+h,.105,.061,12)
    for s in [-1, 1]:
        yy = yp+s*.29
        bevel_box(g,'steel',xp+.02,yy,top+5.19,.24,.46,.45,.021)
        bevel_box(g,'metal',xp+.144,yy,top+5.19,.018,.425,.391,.007)
        g.box('light',xp+.156,yy,top+5.19,.012,.405,.368)
        for j in range(-4,5):
            g.box('steel',xp-.111,yy+j*.043,top+5.19,.034,.011,.357)
        for k in (-1,1):
            g.box('metal',xp,yy+k*.238,top+5.057,.101,.025,.274)
            g.rod('trim',(xp,yy+k*.24,top+5.16),(xp,yy+k*.264,top+5.16),.024,6)
        _tube(g,'sp_rubber',[(xp-.100,yy,top+5.087),(xp-.157,yy,top+5.038),
                              (xp-.168,yy,top+4.89),(xp-.107,yp+s*.067,top+4.82),
                              (xp-.077,yp+s*.067,top+4.71)],.012,7)
    ob = g.finish('看台照明 · 北端双灯', col, (xp, yp, 0))
    dupe(ob, '看台照明 · 南端双灯', col, (0, -2 * (yp - Y), 0))


def _rostrum(col):
    xc, front, back, half, floor, top = -107.55, -103.65, -111.45, 15.4, .041, 1.57
    g, rails = Geo(), Geo()
    # 照片中为六皮错缝青灰面砖。背衬退入，缝中露出浅灰色砂浆。
    g.base('sp_mortar',xc-.014,Y,floor,front-back-.028,half*2,top-floor-.09)
    g.base('sp_tier',xc,Y,top-.09,front-back,half*2,.09)
    pitch = 2*half/54
    row_h = (top-floor-.09)/6
    rng = random.Random(3661)
    for i in range(6):
        for j in range(54+i%2):
            a = max(-half,-half+(j-.5*(i%2))*pitch)
            b = min(half,-half+(j+1-.5*(i%2))*pitch)
            if abs(abs((a+b)*.5)-13.)<.9:
                continue
            material = 'sp_stone' if rng.random()<.16 else 'sp_plinth'
            bevel_box(g,material,front-.007,Y+(a+b)/2,
                      floor+(i+.5)*row_h,.042,b-a-.008,row_h-.008,.0022)
    # 磨石台面周圈压边和分缝，后墙留两个实际门洞。
    g.box('sp_plinth',front+.009,Y,top-.064,.03,2*half-.025,.026)
    for k in range(-7,8):
        _rect(g,'sp_seatjoint',xc,Y+k*1.89,front-back-.06,.011,top+.0015)
    for x0 in (-105.28,-107.07,-108.86):
        _rect(g,'sp_seatjoint',x0,Y,.011,2*half-.066,top+.002)
    # 红色踏步直接通到主席台，两侧留通道，墙面为活动背景布的白色基层。
    for s in [-1, 1]:
        yc = Y + s * 13.00
        stair_width = 2.34
        count = 9
        for i in range(count):
            rise = (top - floor) * (i + 1) / count
            x = front + (count - i - .5) * .30
            bevel_box(g,'sp_riser',x,yc,floor+rise/2,.30,stair_width,rise,.004)
            bevel_box(g,'sp_tread',x+.003,yc,floor+rise-.009,.305,stair_width+.002,.024,.003)
            g.box('cream',x+.105,yc,floor+rise+.005,.048,stair_width-.10,.004)
            g.box('sp_rubber',x+.063,yc,floor+rise+.005,.011,stair_width-.10,.004)
        for k in [-1, 1]:
            y = yc + k * (stair_width / 2 - .04)
            _rail(rails, (front + 2.55, y, floor + .15), (front + .15, y, top),
                  height=.95, step=1.25, bars=2)
        _rail(rails, (front, Y + s * 14.17, top), (front, Y + s * 15.30, top),
              height=.95, bars=3)
        _rail(rails, (front, Y + s * 15.3, top), (-109.76, Y + s * 15.3, top),
              height=.95, bars=2, skip_ends=(0, 1))
        _rail(rails, (back + .08, Y + s * 15.3, top), (-110.61, Y + s * 15.3, top),
              height=.95, bars=2, skip_ends=(0, 1))
        g.base('ivory', -110.5, Y + s * 13.52, top, .23, 3.76, 3.42)
        g.base('ivory', -110.5, Y + s * 11.00, top + 2.38, .23, 1.28, 1.04)
        for k in [-1, 1]:
            g.base('alum', -110.5, Y + s * 11 + k * .614, top, .26, .052, 2.34)
        g.base('alum', -110.5, Y + s * 11, top + 2.34, .26, 1.28, .04)
        g.base('stone',-110.5,Y+s*11,top,.381,1.166,.038)
        for k in (-1,1):
            g.base('trim',-110.366,Y+s*11+k*.627,top+.007,.035,.087,2.403)
        g.base('trim',-110.361,Y+s*11,top+2.41,.044,1.341,.05)
        g.base('grey',-110.3575,Y+s*13.52,top,.055,3.676,.141)
    g.base('ivory', -110.5, Y, top, .23, 20.72, 3.42)
    g.base('cap', -110.5, Y, top + 3.42, .29, 30.8, .08)
    g.base('grey',-110.3575,Y,top,.055,20.64,.141)
    g.base('sp_welt',-110.365,Y,top+3.338,.04,30.744,.082)
    _rail(rails, (front - .06, Y - 11.82, top), (front - .06, Y + 11.82, top),
          height=.95, bars=3)
    _rail(rails, (back + .08, Y - 15.30, top), (back + .08, Y + 15.30, top),
          height=.95, bars=2)
    g.finish('主席台 · 青灰饰面、对开踏步与白色背景墙', col, (xc, Y, 0))
    rails.finish('主席台 · 细管栏杆与扶手', col, (xc, Y, 0))


def _canopy(col):
    """Five stretched membrane bays over a cantilevered triangulated tube frame."""
    y0, bay, x0, extent = Y - 15.4, 6.16, -111.83, 8.74
    m, g, detail = 'sp_truss', Geo(), Geo()

    def chord(t):
        return 6.32 + 1.18*t + .074*sin(t*pi)

    def pt(j, t, u, dz=0):
        crest = sin(pi*u)
        # 前沿两角为拉点，跨中向里收，膜面在两道弧肋上顶起，前檐向下弛垂。
        x = x0 + t * extent + (.13 - .56 * t) * crest
        z = chord(t) + (.48*sin(pi*t)-.046*(1-t)-.32*t**4)*crest + dz
        return x, y0 + bay * (j + u), z

    for j in range(6):
        y = y0 + j * bay
        # 前后上弦与下弦以 Warren 式腹杆连接。
        for k in [-1, 1]:
            _tube(g, m, [(x0 + i * extent / 10, y + k * .129, chord(i / 10) - .063)
                         for i in range(11)], .054, 8)
        lo = lambda t: (x0 + t * extent, y, chord(t) - .72 - .19 * (1 - t))
        _tube(g, m, [lo(i / 10) for i in range(11)], .058, 8)
        for i in range(8):
            t1 = i / 8
            t2 = (i + 1) / 8
            for s in [-1, 1]:
                for t in [t1, t2]:
                    g.rod(m, lo((t1 + t2) / 2), (x0 + extent * t, y + s * .129, chord(t) - .063),
                          .025, 7)
        for t in [0, 1]:
            for k in [-1, 1]:
                g.rod(m, lo(t), (x0 + extent * t, y + k * .129, chord(t) - .063), .035, 8)
        # 后排支点、柱脚与悬挑斜撑。
        xp = -109.86
        yp = y + (.36 if j==0 else -.36 if j==5 else 0)
        bevel_box(g,'grey',xp,yp,1.645,.61,.47,.15,.009)
        bevel_box(g,m,xp,yp,1.741,.52,.413,.046,.004)
        for u in (-1,1):
            for v in (-1,1):
                g.cyl('metal',xp+u*.207,yp+v*.158,1.78,.022,.045,6)
        g.rod(m,(xp,yp,1.753),(xp,yp,6.458),.152,16,.115)
        for dz,r in [(1.82,.16),(4.645,.145),(6.4,.147)]:
            g.cyl(m,xp,yp,dz,r,.089,14)
        g.rod(m,(xp,yp,4.28),lo(.49),.079,10)
        g.rod(m,(xp,yp,4.64),lo(.02),.073,10)
        g.rod(m,(xp,yp,6.413),(xp,y,chord(.225)-.129),.092,10)
        for s in [-1, 1]:
            if 0 <= j + s <= 5:
                g.rod(m, (xp, yp, 4.71), (xp, y + s * 1.18, chord(.225) - .12),
                      .058, 8)
        # 悬挑端的双耳连接板及横穿销。
        for s in (-1,1):
            bevel_box(g,m,x0+extent-.056,y+s*.067,chord(1)-.058,.174,.029,.178,.009)
        g.rod('metal',(x0+extent-.026,y-.123,chord(1)-.067),
              (x0+extent-.026,y+.123,chord(1)-.067),.023,10)
    for t in [.02, .225]:
        x, z = x0 + t * extent, chord(t)
        g.rod(m, (x, y0, z - .15), (x, y0 + bay * 5, z - .15), .052, 8)
        if t < .1:
            g.rod(m, (x, y0, z - .90), (x, y0 + bay * 5, z - .90), .054, 8)
            for i in range(25):
                y = y0 + i * bay / 5
                for v in [0, 1]:
                    g.rod(m, (x, y + bay / 10, z - .90), (x, y + v * bay / 5, z - .15),
                          .027, 7)
    g.finish('主席台 · 悬挑钢管桁架与柱脚', col, (BLEACHER_X, Y, 0))
    membrane = Geo()
    nx, ny = 22, 24
    verts = [pt(min(4,k//ny),i/nx,(k-4*ny)/ny if k==5*ny else (k%ny)/ny)
             for i in range(nx+1) for k in range(ny*5+1)]
    rows = ny*5+1
    faces = [(v,v+rows,v+rows+1,v+1) for i in range(nx)
             for v in range(i*rows,(i+1)*rows-1)]
    membrane.mesh('sp_membrane',verts,faces,smooth=True)
    for j in range(5):
        for t in [0, .255, .625, 1]:
            r = .031 if t in [0, 1] else .042
            _tube(detail,m,[pt(j,t,i/ny,-r-.015) for i in range(ny+1)],r,n=8)
        for k in range(1,4):
            _tube(detail,'sp_welt',[pt(j,i/nx,k/4,-.009) for i in range(nx+1)],.008,6)
        for t in (.255,.625):
            for k in (-1,1):
                anchor = pt(j,t,.5+k*.37,-.056)
                root = (x0+extent*(t+.09),y0+bay*(j+(k>0)),
                        chord(t+.09)-.72-.19*(1-t-.09))
                detail.rod(m,anchor,root,.022,8)
                detail.rod('metal',tuple(Vector(anchor).lerp(Vector(root),.034)),
                           tuple(Vector(anchor).lerp(Vector(root),.16)),.029,8)
        # 檐口拉索与边跨压条，常设形态不带临时典礼横幅。
        for side in [0, 1]:
            detail.rod(m,pt(j,1,side,-.702),pt(j,.625,.5,-.065),.016,7)
        _tube(detail, m, [pt(j, i / nx, 0, .004) for i in range(nx + 1)], .032, 8)
    _tube(detail, m, [pt(4, i / nx, 1, .004) for i in range(nx + 1)], .032, 8)
    detail.finish('主席台 · 弧形撑杆、檐口与拉索', col, (BLEACHER_X, Y, 0))
    roof = membrane.finish('主席台 · 五跨米白色张拉膜雨棚', col, (BLEACHER_X, Y, 0))
    skin = roof.modifiers.new('膜面构造厚度', 'SOLIDIFY')
    skin.thickness = .007
    skin.offset = -1
    roof['跨数'] = 5
    roof['跨距估读_m'] = bay


def build():
    _palette()
    root = collection('06 · 田径场与球场')
    run = collection('06.1 · 八道跑道与跳远区', root)
    field = collection('06.2 · 足球场', root)
    court = collection('06.3 · 篮球场', root)
    hoops = collection('06.4 · 篮球架', root)
    tt = collection('06.5 · 乒乓球区', root)
    gallery = collection('06.6 · 西看台与主席台', root)
    _ground(run)
    _track(run)
    _jump(run)
    _soccer(field)
    _basketball(court, hoops)
    _table_tennis(tt)
    north_fence.build(run)
    _stand_wing(gallery)
    _rostrum(gallery)
    _canopy(gallery)
    return root
