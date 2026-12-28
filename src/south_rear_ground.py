"""一中运动场。冬季正射读内场边界，4032 全图回算球场轴线、两侧分道与号码方向。"""
from math import acos, cos, hypot, pi, sin, sqrt, tau
from random import Random
from dc import Geo, label
from south_base import group
from sports import _arc, _disk, _patch, _rect, _stencil, _stroke
from south_rear_lib import TRACK, HARD, KEY, LINE, FAINT, GRATE, MARK, repeat

WEST, EAST, NORTH, SOUTH = -88., 9.30, -154.75, -334.
X, A = -39.26, -204.40
R, GREEN, LANE = 37.65, 37.08, 1.22
STRAIGHT = 200. - pi * (R + .30)
B, Y = A - STRAIGHT, A - .5 * STRAIGHT
Z = .008
VB = [(X + (i-2) * 13.8, -278.65) for i in range(5)]
BB = [(X + (i-1.5) * 17.81, y) for y in (-216.10, -250.24) for i in range(4)]
STEPS = 300


def _oval(r):
    return [(X + r*cos(u), center + r*sin(u))
            for center, start in ((A, 0.), (B, pi))
            for n in range(STEPS+1) for u in (start + pi*n/STEPS,)]


def _sheet(col):
    # 由同一圈顶点向场心铺绿地，向外形成红色环带和四个角。
    # 红段与绿段并排共边。没有跨越整个场地的隐藏红底。
    g = Geo()
    p = _oval(GREEN)
    # 与弯道投影对应的外缘顶点。四个外角落在四段小扇区的延长线上。
    bound = [(x, NORTH if i <= STEPS else SOUTH) for i, (x,y) in enumerate(p)]
    end = STEPS + 1
    for i, x in ((0, EAST), (STEPS, WEST), (end, WEST), (len(p)-1, EAST)):
        bound[i] = (x, bound[i][1])
    v = [(x,y,Z) for x,y in p + bound]
    length = len(p)
    g.mesh(HARD, v, [tuple(range(length))])
    g.f.extend((i, i+length, (i+1) % length + length, (i+1) % length)
               for i in range(length))
    g.mi.extend([g.slot(TRACK)] * length)
    o = g.finish('南院运动场 · 红褐跑道与灰绿硬地', col, (X,Y,0))
    o['第一道测量线_m'] = 2*STRAIGHT + tau*(R+.3)
    o['跑道内缘半径_m'] = R
    o['内场绿地半径_m'] = GREEN
    o['直道长度_m'] = STRAIGHT
    o['道宽_m'] = LANE
    o['道数'] = 8
    o['定位依据'] = '正射红绿边界拟合、南端实拍反求。数值为建模约束。'


def _wear(col):
    # 照片可见内场修补点。显著的几簇用扁平色块处理，颗粒和细微色差交给同尺度地面材质。
    g = Geo()
    rng = Random(43620)
    locs = [(-75.5,-284.1),(-75.4,-283.2),(-75.0,-281.9),(-75.8,-279.3),
            (-74.6,-290.6),(-73.4,-293.2),(-71.7,-300.9),(-70.9,-301.8),
            (-66.7,-293.2),(-64.4,-297.1),(-68.3,-289.),(-62.6,-293.9),
            (-59.6,-297.),(-37.5,-254.1),(-35.1,-253.),(-26.8,-252.9),
            (-21.,-254.),(-20.,-245.),(-10.8,-244.9),(-13.6,-245.6),
            (-6.3,-248.8),(-3.5,-241.),(-75.2,-271.6),(-75.3,-269.6)]
    occupied = []
    for x,y in locs:
        for i in range(5):
            a,b = (rng.uniform(.30,.71),rng.uniform(.19,.41)) if i==0 else (
                rng.uniform(.026,.082),rng.uniform(.021,.055))
            u = x if not i else x+rng.uniform(-.89,.89)
            v = y if not i else y+rng.uniform(-.52,.52)
            diam = 1.15*max(a,b)
            if hypot(u-X,max(B-v,v-A,0.)) > GREEN-diam:
                continue
            if any(hypot(u-c,v-d)<diam+e for c,d,e in occupied):
                continue
            occupied.append((u,v,diam))
            pts = [(u+a*r*cos(t),v+b*r*sin(t)) for k in range(18)
                   for t,r in [(tau*k/18, rng.uniform(.72,1.12))]]
            _patch(g, MARK, pts, Z+.0008)
    g.finish('内场 · 旧面补片与磨耗', col, (X,Y,0)).visible_shadow = False


def _ring(g,m,r,width,z):
    p, q = _oval(r-width/2), _oval(r+width/2)
    n = len(p)
    g.mesh(m, [(x,y,z) for x,y in p+q],
           [(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)])


def _track_lines(col):
    g = Geo()
    z = Z+.0028
    for i in range(9):
        r = R + i*LANE
        x = X-r
        # 西直道的延伸段为实线，落入延伸段的北端弯道用短虚线。
        _rect(g, FAINT, x, (B+A)/2, .05, STRAIGHT, z)
        _rect(g, FAINT, x, A+15.65, .05, 31.30, z)
        _rect(g, FAINT, X+r, Y, .05, STRAIGHT, z)
        _arc(g, FAINT, X, B, r, .05, z, pi, tau, STEPS)
        end = acos(R/r) if i else 0.
        _arc(g, FAINT, X, A, r, .05, z+.0008, 0., pi-end, STEPS)
        if i:
            delta = .025/r
            # 直弯相交处略抬线层，不出现共面重影。
            a = pi-end
            while a < pi - .075 - delta:
                _arc(g, FAINT, X, A, r, .05, z+.0008, a,
                     min(pi-.075, a+.51/r), 3)
                a += 1.04/r
    mid_x = X-R-4*LANE
    for y in (B-.42, B+.97, B+100., B+110.):
        _rect(g, FAINT, mid_x, y, 8*LANE+.05, .05, z+.0014)
    ob = g.finish('八道分隔 · 北端直跑延伸与虚实交接', col, (X,Y,0))
    ob.visible_shadow = False
    for i in range(8):
        o = label(col, f'一中西直道 · 第{i+1}道', str(i+1),
                  X-R-LANE*(i+.5), B+.025, z+.0008,
                  .37 if not i else .60, .72, FAINT, -pi/2, .0012, 'bold', pi/2)
        if i:
            _stencil(o.data)
        o.visible_shadow = False


def _gutters(col):
    g = Geo()
    r = (R+GREEN)/2
    _ring(g, GRATE, r, R-GREEN-.045, Z+.0012)
    for offset in (-.216,.216):
        _ring(g, 'seam', r+offset, .014, Z+.0019)
    # 盖板短槽切向布置。弯道按弧长闭合，首尾不留半个间距的毛边。
    for center, a, s in ((A, 0., -1), (B, pi, 1)):
        n = round(pi*r/.685)
        for i in range(n):
            angle = a + (i+.5)*pi/n
            x, y = X+r*cos(angle), center+r*sin(angle)
            _stroke(g,'black',(x-.138*sin(angle),y+.138*cos(angle)),
                    (x+.138*sin(angle),y-.138*cos(angle)),.055,Z+.0024)
        n = round(STRAIGHT/.685)
        for i in range(n):
            _rect(g,'black',X+s*r,B+(i+.5)*STRAIGHT/n,.055,.276,Z+.0024)
    g.finish('排水 · 环沟压边与逐块泄水槽',col,(X,Y,0)).visible_shadow = False


def _grid(col):
    # 冬季俯视图的浅色方格。可见间距约 4.56 × 5.96 m，未见车位号或车行箭头。
    g = Geo()
    r = GREEN-.23
    bottom = -202.04
    for j in range(-8,9):
        x = -38.69+4.56*j
        if abs(x-X) >= r:
            continue
        top = A+sqrt(r*r-(x-X)**2)
        if top > bottom:
            _rect(g,FAINT,x,(top+bottom)*.5,.053,top-bottom,Z+.00075)
    for j in range(5):
        y = -196.88+5.96*j
        span = sqrt(r*r-(y-A)**2)
        _rect(g,FAINT,X,y,2*span,.053,Z+.0014)
    ob = g.finish('弯道内 · 冬季影像浅色网格',col,(X,-185.,0.))
    ob.visible_shadow = False
    ob['读图限制'] = '仅保留正射可识别的网格，确切用途不明。'


def _basketball():
    g = Geo()
    z = .004
    _disk(g,KEY,0,0,1.775,z-.002,88)
    _arc(g,LINE,0,0,1.775,.05,z+.0008,n=88)
    _rect(g,LINE,0,0,15.40,.05,z+.0016)
    for sign in (-1,1):
        _rect(g,LINE,sign*7.525,0,.05,28.10,z)
        _rect(g,LINE,0,sign*14.025,15,.05,z)
        ring = sign*12.425
        a = pi if sign>0 else 0.
        _rect(g,KEY,0,sign*11.1,4.90,5.8,z-.002)
        _rect(g,LINE,0,sign*8.225,4.80,.05,z)
        _arc(g,LINE,0,sign*8.225,1.775,.05,z+.0008,a,a+pi,44)
        _arc(g,LINE,0,ring,1.275,.05,z,a,a+pi,40)
        start = acos(6.575/6.725)
        _arc(g,LINE,0,ring,6.725,.05,z,a+start,a+pi-start,96)
        short = 1.575 + 6.725*sin(start)
        for side in (-1,1):
            _rect(g,LINE,side*2.425,sign*11.1,.05,5.8,z)
            _rect(g,LINE,side*6.575,sign*(14-short/2),.05,short,z)
            _rect(g,LINE,side*1.275,ring+sign*.1875,.05,.375,z)
    return g


def _volleyball():
    g = Geo()
    z = .004
    _rect(g,KEY,0,0,9,18,z-.002)
    _rect(g,LINE,0,0,8.90,.05,z)
    for sign in (-1,1):
        _rect(g,LINE,sign*4.475,0,.05,18.,z)
        _rect(g,LINE,0,sign*8.975,8.90,.05,z)
        _rect(g,LINE,0,sign*2.975,8.90,.05,z)
        for side in (-1,1):
            _rect(g,LINE,side*4.475,sign*9.275,.05,.15,z)
    return g


def paint(parent):
    col = group(parent, '南院田径环道', X, Y)
    _sheet(col)
    _wear(col)
    _grid(col)
    _track_lines(col)
    _gutters(col)
    col = group(parent, '内场篮球排球线', X, -245.)
    for constructor,poses,name in (
          (_basketball,BB,'篮球 · 28 × 15 米'),
          (_volleyball,VB,'排球 · 18 × 9 米')):
        ob = repeat(constructor(),name,col,[(x,y,Z,0) for x,y in poses])
        for user in col.objects:
            if user.data == ob.data:
                user.visible_shadow = False
