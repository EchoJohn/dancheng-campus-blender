"""南院周围街坊。外轮廓取自两季影像，作为环境参照，省略邻院内部设计。
公共街路、人行道和行道树另建。所有坐标为米，南院门前向南为 -Y。
"""
from math import atan2, cos, hypot, pi, sin, tau
from random import Random
from dc import Geo, collection, mat, tree
import context_city as ctx

GRADE = -.123
PLOTS = ((-405., -157., -378., -30.),
         (139., 402., -378., -30.),
         (-400., -152., -492., -408.),
         (-118., 116., -492., -408.),
         (131.4, 400., -492., -408.))
LANE = '外围 · 暖棕慢行道'
MARGIN = '外围 · 砂岩镶边'
SQUARE = '外围 · 浅色集散地'
DRIVE = '外围 · 深灰硬地'
SAND = '外围 · 枯草内场'
TURF = '外围 · 绿地内场'
COURT = '外围 · 旧蓝球场'
TILES = '外围 · 灰橙瓦面'
PLOT = '外围 · 农地浅绿'
EARTH = '外围 · 休耕土色'
ORCHARD = '外围 · 深色林下地'


def _palette():
    for k,color in ((LANE,'A47763'), (MARGIN,'D4C5A7'), (SQUARE,'CAC5B0'),
                    (DRIVE,'787A78'), (SAND,'AA9267'), (TURF,'4C745B'),
                    (COURT,'547F80'), (TILES,'AE805E'), (PLOT,'718057'),
                    (EARTH,'877961'), (ORCHARD,'485F40')):
        mat(k,color,.785,0.,.46)


def _rect(g,m,x0,x1,y0,y1,z,h=.036):
    g.box(m,(x0+x1)/2,(y0+y1)/2,z-h/2,x1-x0,y1-y0,h)


def _ground(c):
    names = ('西侧','东侧','西南','正南','东南')
    for name,box,m in zip(names,PLOTS,(ctx.PARK,ctx.PARK,ctx.PARK,PLOT,ctx.CONCRETE)):
        g = Geo()
        _rect(g,m,*box,GRADE,.2)
        x0,x1,y0,y1 = box
        ob = g.finish('南院近邻 · '+name+'底板',c,((x0+x1)/2,(y0+y1)/2,GRADE))
        ob['地坪标高_m'] = GRADE
        ob['说明'] = '西、东街坊和南侧三段，路口以外接续城市道路。'


def _spline(points,passes=2):
    """Chaikin 开曲线。保留通往市政步道的端点。"""
    p = list(points)
    for _ in range(passes):
        mid = [(x*(1-t)+u*t,y*(1-t)+v*t)
               for (x,y),(u,v) in zip(p,p[1:]) for t in (.237,.763)]
        p = [p[0]] + mid + [p[-1]]
    return p


def _banded(g,rows,materials,bottom,side):
    """相邻色带共用边和顶点，只封外圈。纵向切线叉乘横向切线朝上。"""
    n = len(rows[0])
    points = [p for row in rows for p in row]
    k = len(points)
    faces = []
    colors = []
    for i in range(len(rows)-1):
        for j,m in enumerate(materials):
            a = i*n+j
            b,t,u = a+1,a+n,a+n+1
            faces.extend(((a+k,t+k,u+k,b+k),(a,b,u,t)))
            colors.extend((m,side))
            if j==0:
                faces.append((a,t,t+k,a+k))
                colors.append(side)
            if j==n-2:
                faces.append((b,b+k,u+k,u))
                colors.append(side)
            if i==0:
                faces.append((a,a+k,b+k,b))
                colors.append(side)
            if i==len(rows)-2:
                faces.append((t,u,u+k,t+k))
                colors.append(side)
    start = len(g.mi)
    g.mesh(side,[(x,y,bottom) for x,y,z in points]+points,faces)
    g.mi[start:] = [g.slot(m) for m in colors]


def _ribbon(g,points,strips,z):
    """按实测道宽生成横断面。带间顶点相接，无重叠的白色描边面。"""
    verts = []
    for i,(x,y) in enumerate(points):
        a,b = points[max(i-1,0)]
        u,v = points[min(i+1,len(points)-1)]
        nx,ny = b-v,u-a
        d = hypot(nx,ny)
        verts.append([(x+nx*w/d,y+ny*w/d,z) for w,m in strips])
    _banded(g,verts,[m for _,m in strips[1:]],GRADE-.008,ctx.CURB)


def _ellipse(g,m,x,y,rx,ry,z,a=0.,h=.047,steps=32):
    points = [(x+rx*cos(t)*cos(a)-ry*sin(t)*sin(a),
               y+rx*cos(t)*sin(a)+ry*sin(t)*cos(a))
              for k in range(steps) for t in (tau*k/steps,)]
    g.slab(m,points,z-h,h)


def _distance(x,y,chain):
    best = float('inf')
    for (a,b),(u,v) in zip(chain,chain[1:]):
        dx,dy = u-a,v-b
        t = min(1.,max(0.,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy)))
        best = min(best,hypot(x-a-t*dx,y-b-t*dy))
    return best


def _scatter(rng,x0,x1,y0,y1,step):
    for j in range(int((y1-y0)/step)):
        for i in range(int((x1-x0)/step)):
            yield (x0+(i+rng.uniform(.12,.94))*step,
                   y0+(j+rng.uniform(.10,.90))*step)


PARK_AXIS = [(-181.5,-30.),(-181.5,-41.),(-182.2,-58.6),(-186.9,-76.3),
             (-194.25,-94.8),(-194.81,-106.8),(-191.48,-120.7),(-188.25,-137.3),
             (-188.43,-154.2),(-188.9,-168.1),(-186.45,-179.6),(-180.7,-191.13),
             (-174.44,-202.12),(-175.3,-213.29),(-181.67,-225.9),(-188.29,-239.7),
             (-190.26,-250.71),(-190.34,-260.11),(-186.16,-274.34),
             (-180.35,-289.45),(-175.86,-301.7),(-176.09,-315.5),
             (-178.91,-330.1),(-183.79,-343.51),(-184.48,-352.3),
             (-181.37,-367.1),(-177.54,-375.9),(-177.54,-378.)]

SPURS = (
    [(-183.,-30.16),(-184.,-41.),(-196.47,-59.9),(-197.74,-67.43),(-193.32,-76.),(-186.,-80.28)],
    [(-201.,-92.),(-196.17,-87.4),(-189.4,-84.91)],
    [(-201.1,-166.6),(-195.8,-171.3),(-189.7,-170.69)],
    [(-188.45,-171.78),(-196.73,-187.16),(-197.53,-195.69),(-189.29,-213.12),
     (-188.08,-224.99),(-195.22,-237.1),(-197.94,-251.4),(-193.85,-261.56),(-188.31,-266.49)],
    [(-185.45,-183.76),(-179.85,-182.35),(-173.54,-177.48),(-172.44,-168.93)],
    [(-188.78,-220.55),(-182.67,-216.32),(-175.92,-215.53)],
    [(-180.29,-288.46),(-191.36,-294.),(-197.48,-304.91),(-198.08,-318.09),
     (-192.56,-332.95),(-184.19,-341.89)],
    [(-176.82,-315.37),(-184.72,-317.33)],
    [(-168.31,-31.),(-164.68,-54.13),(-167.04,-76.73),(-167.35,-105.06),
     (-163.91,-126.94),(-173.7,-138.77)],
    [(-165.64,-128.7),(-161.21,-132.12),(-157.055,-132.12)],
    [(-167.83,-202.41),(-166.98,-222.88),(-169.47,-240.62),(-167.83,-267.27),
     (-166.91,-275.99),(-171.94,-287.44),(-175.26,-295.)],
    [(-173.29,-265.91),(-166.88,-267.),(-157.055,-267.)],
    [(-183.31,-343.75),(-174.06,-343.14),(-167.85,-339.36),(-164.36,-337.33)]
)


def _parking(c):
    g = Geo()
    _rect(g,DRIVE,-182.27,-164.08,-169.97,-138.6,-.069,.061)
    # 车道衔接公园东路开口。内端与停车场齐平，外端与人行道缓坡齐平。
    apron = [(-164.08,-145.81),(-157.048,-145.81),(-157.048,-138.56),(-164.08,-138.612)]
    g.mesh(DRIVE,[(x,y,-.132) for x,y in apron] +
           [(x,y,z) for (x,y),z in zip(apron,(-.069,.003,.003,-.069))],
           [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    # 影像中能辨两边的白线和居中的窄行车带，车辆未建。
    for x,n,s in ((-179.05,10,1),(-167.2,8,-1)):
        for i in range(n+1):
            y = -169.08 + i*2.748
            g.box('paint',x,y,-.065,5.408,.086,.009)
            if i<n:
                g.box('paint',x-s*2.65,y+1.374,-.066, .074,2.649,.009)
                for k in (-1,1):
                    g.box('city_lod_2',x-s*1.957,y+1.372+k*.712,.001,.174,.555,.145)
        g.box(ctx.CURB,x-s*2.9,-169.2+1.374*n,.007,.203,2.75*n,.156)
    g.finish('西侧公园 · 小停车场与出入口',c,(-173.,-154.,GRADE))


def _crossing(c):
    # 俯视图中步道两侧有成组立柱和横向短影。保留轮廓，高度、材料估读。
    g = Geo()
    for j in range(7):
        t = -267.-j*3.45
        x = -188.82+.37*(-267.-t)
        a = atan2(.37,1.)
        u,v = cos(a),sin(a)
        for k in (-1,1):
            p,q = x+3.281*u*k,t+3.281*v*k
            g.box(ctx.CURB,p,q,.149,.752,.723,.54,a)
            g.box(ctx.WALL,p,q,2.131,.415,.43,3.61,a)
            g.box(ctx.TRIM,p,q,3.843,.643,.568,.164,a)
        g.box(MARGIN,x,t,3.973,7.704,.369,.25,a)
        for k in (-1,1):
            g.box(ctx.TRIM,x-k*.228*v,t+k*.228*u,4.139,7.864,.115,.128,a)
    o = g.finish('西侧公园 · 跨道格架（估）',c,(-185.,-277.,GRADE))
    o['形态限制'] = '参考正射重复短影，支承与高度为简化示意。'


def _park(c):
    g = Geo()
    r = Random(35641)
    axis = _spline(PARK_AXIS)
    spurs = [_spline(p) for p in SPURS]
    # 主路深浅双色边缝，第二条路在西侧绕过两座长岛。
    for j,line in enumerate(spurs):
        ctx.path(g,line,2.35 if j not in (3,6,8) else 2.87,
                 ctx.WALK,-.113+(j%3)*.0041)
    _ribbon(g,axis,[(-2.89,None),(-2.72,MARGIN),(-2.29,LANE),(-2.207,MARGIN),
                    (2.207,LANE),(2.29,MARGIN),(2.72,LANE),(2.89,MARGIN)],-.057)
    # 北广场嵌于曲线东侧。用草岛的轴向和尖端校准主路弯心。
    plaza = [(-188.81,-87.51),(-178.44,-91.14),(-172.06,-101.14),(-171.15,-113.1),
             (-173.36,-125.39),(-181.58,-133.46),(-188.42,-136.81),(-192.84,-116.69),
             (-194.62,-102.12)]
    for _ in range(3):
        plaza = [(x*(1-t)+u*t,y*(1-t)+v*t)
                 for (x,y),(u,v) in zip(plaza,plaza[1:]+plaza[:1]) for t in (.222,.778)]
    g.slab(SQUARE,plaza,-.132,.065)
    for x,y,a in ((-180.22,-105.74,.562),(-180.13,-119.12,.107)):
        _ellipse(g,ctx.CURB,x,y,2.967,5.169,.104,a,.226)
        _ellipse(g,ORCHARD,x,y,2.693,4.861,.137,a,.038)
        for i in (-1,1):
            ctx.lowtree(c,x-i*2.23*sin(a),y+i*2.23*cos(a),4.61+r.random()*1.03,.137)
    g.slab(SQUARE,[(-190.18,-261.35),(-171.88,-260.95),(-165.53,-264.57),
                   (-169.42,-280.74),(-184.29,-280.1)],-.125,.054)
    g.slab(ctx.CURB,[(-174.8,-260.8),(-169.09,-261.61),(-169.41,-263.4),
                     (-174.93,-262.49)],-.134,.472)
    _rect(g,ctx.CURB,-190.12,-184.75,-320.64,-311.12,-.019,.109)
    _rect(g,SQUARE,-189.84,-185.08,-320.36,-311.4,-.012,.033)
    g.finish('西侧公园 · 曲线主路、支路与叶形广场',c,(-180.,-204.,GRADE))
    _parking(c)
    _crossing(c)
    detailed = 0
    for x,y in sorted(_scatter(r,-200.96,-157.26,-377.,-30.4,4.59), reverse=True):
        if -137.1<y<-87.5 and -194.4<x<-169.8: continue
        if -171.5<y<-137.2 and x>-183.25: continue
        if -282.<y<-259.36 and -193.<x<-165.: continue
        if -321.32<y<-310.58 and -191.<x<-181.62:continue
        if _distance(x,y,axis)<4.29:continue
        if any(_distance(x,y,p)<2.05 for p in spurs):continue
        h = r.uniform(4.18,10.24)
        if x>-164.5 and detailed<16:
            tree(c,x,y,h,r.choice(('round','broad','poplar')),GRADE)
            detailed += 1
        elif x < -161.74:
            ctx.lowtree(c,x,y,h,GRADE)
        if x<-164.5 and r.random()<.217:
            ctx.lowtree(c,x+r.uniform(-1.83,1.61),y+r.uniform(-1.36,1.48),r.uniform(1.45,2.98),GRADE)


def _west(c):
    """园西住宅的院间空隙、东西楼列和居中步道。层数为背景估值。"""
    homes = [(-389.1,-56.23,28.66,14.4,10), (-334.86,-56.64,44.3,14.46,10),
             (-242.38,-56.4,64.56,14.44,11)]
    for y in (-99.81,-151.6,-204.11,-255.53):
        homes.extend(((-350.03,y,71.87,14.37,9),(-249.62,y-.09,72.56,14.37,9)))
    homes.extend(((-353.4,-297.37,65.64,14.14,6),(-245.99,-297.4,63.07,14.14,6)))
    for y in (-330.58,-358.77):
        homes.extend(((-363.51,y,49.92,14.56,4),(-235.31,y-.16,49.92,14.56,4)))
    for i,(x,y,w,d,h) in enumerate(homes):
        # 两列统一保留飘窗和压顶，以共享网格控制文件大小。
        ob = ctx.slab_block(c,x,y,w,d,h,1)
        ob.name = '公园西侧 · 住宅轮廓 %02d' % (i+1)
    ctx.slab_block(c,-304.51,-336.65,46.35,21.39,3,2).name = '公园西侧 · 南庭低楼'
    g = Geo()
    _rect(g,ctx.CURB,-317.95,-290.9,-353.45,-347.31,6.43,6.57)
    _rect(g,ctx.ROOF,-318.13,-290.74,-353.61,-347.12,6.59,.194)
    _rect(g,ctx.CONCRETE,-404.94,-202.18,-377.95,-371.69,-.091)
    _rect(g,ctx.CONCRETE,-404.94,-202.15,-40.94,-35.61,-.091)
    _rect(g,ctx.CONCRETE,-400.79,-394.56,-373.,-68.4,-.097)
    _rect(g,ctx.CONCRETE,-210.02,-203.41,-373.,-36.,-.097)
    _rect(g,ctx.CURB,-202.41,-201.75,-377.71,-30.24,1.28,1.43)
    _rect(g,ctx.ROOF,-202.47,-201.69,-377.76,-30.2,1.343,.084)
    ys = (-77.25,-128.94,-180.72,-231.86,-277.08,-312.97)
    for y in ys:
        _rect(g,ctx.CONCRETE,-397.18,-206.75,y-2.31,y+2.31,-.087,.045)
        for x in (-372.18,-331.17,-267.25,-227.67):
            _rect(g,SQUARE,x-1.344,x+1.344,y-5.89,y+6.35,-.081,.049)
    for x0,x1 in ((-395.,-330.81),(-278.27,-206.26)):
        _rect(g,ctx.CONCRETE,x0,x1,-346.36,-341.38,-.087,.045)
    _rect(g,SQUARE,-304.87,-300.35,-318.5,-30.05,-.075,.061)
    _rect(g,LANE,-303.94,-301.23,-318.5,-61.52,-.071,.0041)
    for y,w,d in ((-55.41,12.,17.61),(-99.39,9.37,12.8),(-151.93,11.22,10.45),
                  (-188.1,8.54,9.14),(-231.41,21.54,14.21),(-277.46,13.25,6.42),
                  (-310.82,26.88,7.77)):
        g.box(SQUARE,-302.54,y,-.097,w,d,.063)
        if abs(y+231.41) < 1.:
            g.box(MARGIN,-302.54,y,-.059,w*.65,d*.916,.017)
        elif y<-61.:
            g.box(ctx.WALK,-302.54,y,-.065,w*.67,d*.734,.011)
    _rect(g,SQUARE,-311.34,-297.31,-377.91,-353.15,-.074,.06)
    _rect(g,MARGIN,-308.82,-299.9,-377.81,-353.04,-.066,.034)
    g.finish('公园西侧 · 宅间道路与南庭',c,(-301.,-222.,GRADE))
    r = Random(3578)
    for x,y in _scatter(r,-394.,-211.,-370.09,-33.21,6.03):
        if any(abs(u-x)<w*.5+2.63 and abs(v-y)<d*.5+3.21 for u,v,w,d,_ in homes):continue
        if y< -307.76 and -330.78<x<-278.46:continue
        if abs(x+302.54)<(12.69 if abs(y+231.41)<8.54 else 6.5):continue
        if abs(y+343.83)<4.42 or y>-42.7 or any(abs(y-a)<3.14 for a in ys): continue
        if any(abs(x-a)<2.13 for a in (-372.18,-331.17,-267.25,-227.67)):continue
        ctx.lowtree(c,x,y,r.uniform(4.12,9.25),GRADE)
    ctx.planting(c,-211.41,-366.3,-211.41,-44.2,7.34,5.7,variation=.314,z=GRADE)
    ctx.planting(c,-392.43,-364.,-392.43,-66.77,7.14,6.2,variation=.405,z=GRADE)
    for a,b in ((-388.,-334.),(-274.,-213.)):
        ctx.planting(c,a,-369.76,b,-369.76,6.7,6.52,variation=.547,z=GRADE)


def _rounded(x0,x1,y0,y1,r):
    # 相切圆角，非椭圆标准场。
    return [(x+r*cos(t),y+r*sin(t))
            for i,(x,y) in enumerate(((x1-r,y1-r),(x0+r,y1-r),
                                      (x0+r,y0+r),(x1-r,y0+r)))
            for j in range(9) for t in ((i+j/8.)*pi/2,)]


def _east_blocks(c):
    # 沿路的长楼、三道短楼与独立小院。只作屋脊和窗口色带的参照。
    blocks = [(155.24,-121.46,140.78,16.04,7,pi/2.),
              (246.85,-57.11,165.69,14.41,7,0.),
              (194.91,-161.19,57.42,13.15,6,0.),
              (204.62,-188.15,75.06,12.03,4,0.),
              (280.43,-95.45,74.74,14.09,5,0.),
              (280.43,-130.58,74.74,14.09,6,0.),
              (280.43,-163.26,74.74,14.09,6,0.)]
    for i,(x,y,w,d,h,a) in enumerate(blocks):
        ob = ctx.slab_block(c,x,y,w,d,h,2,a)
        ob.name = '东侧相邻院落 · 长楼轮廓 %02d' % (i+1)
    g = Geo()
    _rect(g,ctx.CONCRETE,143.38,329.88,-195.04,-43.85,-.106)
    _rect(g,ctx.CURB,146.81,330.85,-49.52,-39.77,-.099)
    _rect(g,ctx.WALK,141.09,145.75,-192.56,-40.08,-.094)
    _rect(g,DRIVE,233.31,239.42,-180.55,-64.88,-.089)
    _rect(g,SQUARE,164.81,234.87,-175.46,-65.87,-.082,.051)
    _rect(g,SQUARE,321.64,327.63,-181.83,-65.01,-.081)
    _rect(g,COURT,180.65,221.81,-79.06,-66.83,-.072)
    _rect(g,TURF,167.46,228.76,-152.01,-117.08,-.068)
    _rect(g,ORCHARD,168.82,228.79,-89.71,-78.46,-.061)
    _rect(g,ORCHARD,167.11,224.29,-179.13,-171.8,-.084,.044)
    _rect(g,ORCHARD,225.09,232.26,-151.15,-76.42,-.059)
    # 影像中外圈较浅、内侧黄褐。没有能支持道数和体育划线的清晰依据。
    g.slab(SQUARE,_rounded(165.65,224.57,-123.72,-90.12,9.18),-.092,.038)
    g.slab(SAND,_rounded(171.1,220.33,-119.62,-94.02,6.21),-.068,.021)
    for y in (-83.02,-114.77,-148.14):
        _rect(g,ORCHARD,242.11,318.38,y-3.37,y+3.37,-.09,.047)
        ctx.planting(c,243.43,y,316.82,y,7.27,6.83,variation=.505,z=-.09)
    for y in (-84.5,-175.46):
        ctx.planting(c,168.31,y,223.64,y,5.81,6.85,variation=1.29,z=-.065 if y>-100 else -.084)
    ctx.planting(c,228.97,-151.,228.97,-76.7,5.42,7.3,variation=1.05,z=-.059)
    ctx.planting(c,240.77,-172.04,240.77,-69.55,6.04,5.4,variation=.556,z=-.106)
    for a,b in ((-192.,-113.),(-90.,-47.)):
        ctx.planting(c,142.69,a,142.69,b,7.5,6.95,real=True,variation=.547,z=GRADE)
    for a,b in ((142.09,227.57),(245.78,327.4)):
        ctx.planting(c,a,-35.27,b,-35.27,5.92,6.45,variation=1.057,z=GRADE)
    # 西侧长楼中段能辨出一段浅色顶板；小院南边是一道低的灰蓝顶。
    _rect(g,ctx.CURB,146.49,164.12,-108.59,-96.17,26.943,.657)
    _rect(g,ctx.WALL,146.23,164.41,-108.77,-95.87,27.04,.112)
    _rect(g,ctx.TRIM,245.51,316.19,-194.08,-182.17,4.14,4.27)
    _rect(g,ctx.BLUE,244.97,316.76,-194.37,-181.77,4.31,.182)
    for i in range(23):
        g.box(ctx.TRIM,246.51+3.128*i,-188.12,4.345,.123,12.48,.094)
    # 斜交低层院落保留分段屋面，深处不配门牌。
    dx = .091
    a = -atan2(dx,1.)
    for j in range(8):
        y = -60.12 - j*16.61
        x = 344.79+(y+60.12)*dx
        z = (6.58,7.1,5.84,8.97)[j%4]
        g.base(ctx.WALL,x,y,-.136,13.88,15.83,z+.125,a)
        for u in (-1.,1.):
            p,q = x-3.87*sin(a)*u,y+3.87*cos(a)*u
            m = TILES if u>0 else (ctx.ROOF,ctx.BLUE,ctx.CURB)[j%3]
            g.box(m,p,q,z+u*.034,14.32,7.95,.29,a)
            for h in (2.143,5.012):
                g.box(ctx.WIN,p-6.94*cos(a),q-6.94*sin(a),h,.172,6.54,1.25,a)
    ctx.path(g,[(341.74,-200.94),(358.06,-30.41)],3.24,ctx.WALK,-.101)
    g.finish('东侧相邻院落 · 圆角内场、短屋和树池',c,(243.,-121.,GRADE))


def _fields(g,x_bottom,x_top,y0,y1,materials,z=-.104):
    rows = [[(x,y1,z) for x in x_top],[(x,y0,z) for x in x_bottom]]
    _banded(g,rows,materials,z-.039,EARTH)


def _sheds(g,x,y,w,d,m,a=0.,h=2.69):
    # 田地里的小块浅顶，用简单双坡。楼高与坡高仅意向。
    g.base('city_lod_1',x,y,-.134,w-.46,d-.51,h+.126,a)
    def point(t,u,v):
        return (x+t*cos(a)-u*sin(a),y+u*cos(a)+t*sin(a),h+v)
    verts = [point(k*w/2.,v*d/2.,z) for k in (-1.,1.)
             for v,z in ((-1.,-.103),(1.,-.103),(1.,.123),(0.,.713),(-1.,.123))]
    faces = [(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]
    g.mesh(m,verts,faces+[(0,4,3,2,1),(5,6,7,8,9)])


def _east_land(c):
    g = Geo()
    r = Random(778119)
    _fields(g,[139.041,161.,174.,220.18,228.,231.,267.,283.,297.8,323.,347.59,359.,389.85],
            [139.041,172.,189.,238.16,248.,250.7,288.,303.,315.55,342.3,366.,376.,389.85],
            -361.86,-198.73,
            [ORCHARD,'city_mat',ORCHARD,'city_earth',EARTH,ORCHARD,PLOT,'city_mat',ORCHARD,
             'city_f1',EARTH,ORCHARD])
    _fields(g,[139.056,186.,227.,291.,331.,379.,389.85],[139.056,186.,227.,291.,331.,379.,389.85],
            -376.42,-361.92,['city_mat',ORCHARD,'city_mat',ORCHARD,'city_mat',ORCHARD])
    _fields(g,[344.42,355.6,365.04,371.07,381.42,389.85],
            [360.55,368.12,377.64,378.91,385.98,389.85],
            -198.12,-30.45,[ORCHARD,EARTH,'city_earth',PLOT,ORCHARD])
    _fields(g,[296.31,307.43,320.19,328.37,340.93,354.78,361.62],
            [304.57,315.89,329.61,337.88,348.68,363.55,371.36],
            -302.71,-225.42,[EARTH,ORCHARD,EARTH,ORCHARD,'city_f1',PLOT],-.092)
    _rect(g,ctx.CONCRETE,390.23,396.71,-377.96,-30.053,-.073,.056)
    _rect(g,ctx.WALK,390.61,391.15,-377.91,-30.05,-.062)
    _rect(g,ctx.WALK,395.53,396.03,-377.91,-30.05,-.062)
    _rect(g,'city_earth',139.15,390.42,-200.27,-196.15,-.075,.052)
    path = _spline([(246.45,-196.9),(245.61,-214.04),(241.45,-248.05),(238.29,-278.93),
                    (233.58,-306.21),(229.98,-352.49),(231.61,-360.62)])
    ctx.path(g,path,3.1,EARTH,-.088)
    field = [(139.44,-351.99),(153.,-320.55),(168.73,-315.91),(163.14,-330.04),
             (199.78,-349.35),(229.15,-349.06),(225.5,-361.55),(158.19,-360.25)]
    g.slab(EARTH,field,-.124,.041)
    _sheds(g,200.62,-215.53,9.41,26.51,ctx.CURB,-.097)
    _sheds(g,253.75,-218.07,7.48,11.73,ctx.BLUE,-.071)
    _sheds(g,368.52,-221.11,9.22,12.19,ctx.TRIM,-.181)
    g.finish('东南树带 · 斜向田垄与浅色矮顶',c,(270.,-282.,GRADE))
    for x in (387.02,399.07):
        ctx.planting(c,x,-371.38,x,-35.69,6.59,8.42,variation=.72,z=GRADE)
    ctx.planting(c,147.,-368.27,388.12,-368.27,6.14,9.12,variation=1.14,z=-.104)
    for x,y in _scatter(r,345.,384.57,-194.42,-30.85,6.93):
        u = x-(y+201.)*.096
        if u<344.7 or u>355.03 and r.random()<.78:continue
        ctx.lowtree(c,x,y,r.uniform(4.51,8.83),-.104)
    # 东门正对面优先用真实树冠。其余按离道路的距离分配。
    candidates = []
    for x,y in _scatter(r,141.58,387.34,-360.96,-201.,6.46):
        if _distance(x,y,path)<3.21:continue
        if any(abs(x-u)<w and abs(y-v)<d for u,v,w,d in
               ((200.62,-215.53,7.63,15.49),(253.75,-218.07,5.93,8.28),(368.52,-221.11,7.02,8.79))):continue
        u = x+(y+300.)*-.108
        if -303.<y<-224. and (296.12<u<307.71 or 319.3<u<329.28 or 354.07<u<363.13):continue
        if -352.7<y<-302. and 282.<u<355.98 and r.random()<.52:continue
        if x<234.9 and y<-335.41 and r.random()<.63: continue
        if u<155.18 and -346.<y<-310.64:continue
        h = r.uniform(5.3,12.74)
        candidates.append((x,y,h))
    def rank(item):
        x,y,h = item
        return (0 if x<166.1 and y>-231. else 1, x, y)
    for j,(x,y,h) in enumerate(sorted(candidates,key=rank)):
        if j<32:
            tree(c,x,y,h,r.choice(('poplar','broad','round')),-.104)
        elif x>=147.26:
            # 东门可能正对林地，近处以带枝叶的树冠遮挡较粗的背景轮廓。
            if x<218. and y>-265.:
                h = min(h,5.38 + .027*(x-145.) + r.random()*.87)
            ctx.lowtree(c,x,y,h,-.104)


def _south_garden(c):
    g = Geo()
    r = Random(91453)
    _fields(g,[-399.931,-349.,-282.,-261.,-253.,-241.,-219.,-152.048],
            [-399.931,-356.,-298.,-275.,-254.,-237.,-218.,-152.048],-491.962,-409.6,
            [PLOT,'city_earth',ORCHARD,PLOT,EARTH,'city_f1',ORCHARD])
    # 西南弯道和串联圆形小岛，延伸至本段地块边界。
    road = _spline([(-399.88,-440.),(-389.,-440.21),(-376.81,-433.77),
                    (-369.87,-434.64),(-361.68,-447.06),(-345.46,-456.79),
                    (-323.83,-454.08),(-314.82,-456.67),(-306.04,-469.06),
                    (-307.67,-485.61),(-311.04,-489.29)])
    ctx.path(g,road,6.02,ctx.WALK,-.094)
    for j,(x,y,rx) in enumerate(((-388.17,-444.87,8.76),(-325.44,-457.33,3.07),
                                 (-317.18,-459.22,3.27),(-311.04,-463.91,3.81),
                                 (-306.77,-471.61,4.12),(-307.03,-482.07,4.84))):
        _ellipse(g,LANE,x,y,rx+2.95,rx+3.12,-.077+j*.0065,h=.091)
        _ellipse(g,MARGIN,x,y,rx+.36,rx+.42,.075,h=.161)
        _ellipse(g,'city_f2' if j else 'city_mat',x,y,rx,rx,.112)
        if j:
            ctx.lowtree(c,x,y,r.uniform(3.25,7.62),.112)
    _sheds(g,-272.93,-428.45,11.34,10.11,ctx.MUTED,.081)
    _sheds(g,-352.66,-445.44,11.67,6.21,ctx.MUTED,-.413)
    _sheds(g,-325.99,-487.68,12.42,6.01,ctx.ROOF,.158)
    ctx.path(g,[(-275.6,-408.039),(-275.6,-419.71),(-250.22,-419.71),(-250.22,-491.)],
             2.98,ctx.WALK,-.101)
    g.finish('公园南街外 · 林道与圆形铺地',c,(-279.,-449.,GRADE))
    for x,y in _scatter(r,-398.41,-219.72,-491.,-409.93,5.83):
        if _distance(x,y,road)<6.22 or hypot(x+388.17,y+445.)<11.81:continue
        if x<-300. and y<-456.15 and r.random()<.61:continue
        if any(abs(x-u)<8.01 and abs(y-v)<7.17 for u,v in
               ((-273.,-428.),(-353.,-445.),(-326.,-488.))):continue
        if -254.66<x<-240.:continue
        ctx.lowtree(c,x,y,r.uniform(4.59,10.97),-.104)
    for j in range(12):
        x = -217.71+j*5.47
        ctx.planting(c,x,-489.79,x,-411.61,6.1,7.49,variation=.826,z=-.104)


def _south_middle(c):
    g = Geo()
    r = Random(75210)
    _rect(g,ctx.CONCRETE,-104.75,-3.38,-491.87,-408.16,-.108)
    _rect(g,ctx.WALK,-108.5,-104.,-491.71,-419.26,-.087,.041)
    _rect(g,SAND,-48.06,-6.78,-436.76,-412.04,-.097)
    _rect(g,TURF,-101.62,-59.68,-436.91,-412.14,-.095)
    _rect(g,TURF,-83.35,-30.07,-491.53,-478.25,-.095)
    _rect(g,ctx.WALK,-107.56,-26.25,-477.81,-473.89,-.079,.046)
    _rect(g,SQUARE,-59.66,-48.13,-440.94,-408.04,-.074,.06)
    _rect(g,ctx.WALL,-72.41,-38.61,-470.91,-466.49,11.45,11.61)
    _rect(g,ctx.ROOF,-72.78,-38.33,-471.26,-466.41,11.71,.32)
    _rect(g,ctx.WALL,-64.89,-45.28,-451.14,-443.27,15.37,15.51)
    _rect(g,ctx.ROOF,-65.21,-44.95,-451.32,-443.19,15.61,.28)
    ctx.slab_block(c,-62.01,-458.7,80.96,15.73,3,2).name='南面浅顶 · 横楼'
    ctx.slab_block(c,-12.32,-470.01,42.36,16.33,3,2,pi/2.).name='南面浅顶 · 东翼'
    # 中段空地仅保留两季可辨的斜向土路。
    _fields(g,[.77,31.56,71.1,103.27],[.77,15.22,74.66,103.27],
            -491.947,-410.1,[EARTH,'city_earth',PLOT])
    ctx.path(g,_spline([(104.88,-410.45),(94.04,-426.13),(80.11,-437.21),
                        (64.05,-462.38),(51.73,-491.28)]),2.34,ctx.WALK,-.099)
    g.finish('南面浅顶 · 小场与空地',c,(0.,-449.,GRADE))
    for x in (-113.47,-1.59,107.74):
        ctx.planting(c,x,-490.,x,-411.,6.62,7.12,variation=1.18,z=GRADE)
    for x,y in _scatter(r,2.57,61.22,-491.,-423.02,7.65):
        if y> -453.74 and r.random()<.818 or x>50.3 and y<-466.37:continue
        ctx.lowtree(c,x,y,r.uniform(2.07,6.13),-.104)


def _south_east(c):
    g = Geo()
    _rect(g,ctx.ROOF,140.16,181.18,-476.26,-427.03,8.91,9.05)
    _rect(g,'city_mat',140.51,180.81,-475.89,-427.46,9.13,.241)
    for x in (140.56,180.84):
        g.box(ctx.TRIM,x,-451.64,8.86,.74,49.29,.919)
        for j in range(9):
            g.box(ctx.CURB,x,-430.5-j*5.241,4.321,.968,.82,8.87)
    for y in (-427.19,-476.17):
        for z in (2.094,6.2):
            g.box(ctx.WIN,160.57,y,z,39.29,.454,1.889)
        g.box(ctx.TRIM,160.75,y,8.971,41.82,.815,.851)
    for x0,x1,y0,y1 in ((135.67,185.07,-424.11,-413.27),(215.33,245.85,-450.3,-432.2),
                         (263.46,292.01,-451.2,-433.36),(335.5,358.25,-443.2,-427.13),
                         (381.38,392.27,-491.86,-408.56),(323.81,357.48,-491.93,-470.5)):
        _rect(g,PLOT,x0,x1,y0,y1,-.097)
    _rect(g,SQUARE,188.12,204.69,-491.937,-408.054,-.087,.053)
    _rect(g,SQUARE,203.21,355.11,-482.88,-462.77,-.079,.056)
    _rect(g,ctx.WALK,390.68,396.75,-491.937,-408.054,-.091,.049)
    blocks = ((254.71,-425.06,93.45,10.89,4,0.),(227.94,-461.57,37.58,9.43,5,0.),
              (284.26,-461.57,37.58,9.43,5,0.),(351.94,-420.39,51.67,11.78,4,0.),
              (347.51,-457.04,29.46,12.13,4,0.),(313.32,-430.66,22.39,8.37,3,0.),
              (211.4,-443.81,24.17,7.27,3,pi/2.),(253.62,-444.11,24.93,18.41,4,pi/2.),
              (297.57,-444.11,24.93,8.08,4,pi/2.),(368.54,-459.65,63.94,11.71,4,pi/2.))
    for i,(x,y,w,d,h,a) in enumerate(blocks):
        ctx.slab_block(c,x,y,w,d,h,2,a).name='东南天际 · 庭院轮廓 %02d' % (i+1)
    g.box(ctx.CURB,316.55,-455.53,4.126,28.01,6.21,8.513)
    g.box(ctx.ROOF,316.58,-455.54,8.466,28.31,6.57,.232)
    # 临近模型边缘，仅保留弧形运动场可见的北段。
    arc = [(224.03,-491.95),(280.97,-491.95)]
    arc += [(252.5+28.47*cos(t),-491.95+9.91*sin(t)) for i in range(1,36) for t in (i*pi/36.,)]
    g.slab(LANE,arc,-.128,.052)
    _ellipse(g,ctx.WALK,310.11,-481.12,12.96,10.62,-.062,h=.066)
    _ellipse(g,MARGIN,310.11,-481.12,9.52,8.67,-.049,h=.046)
    _ellipse(g,'city_f1',310.11,-481.12,4.34,4.16,.17,h=.228)
    ctx.lowtree(c,310.11,-481.12,5.57,.17)
    for x0,x1 in ((208.78,249.13),(262.47,302.13)):
        for j in range(4):
            u = x0+(x1-x0)*(j+.5)*.25
            _ellipse(g,ORCHARD,u,-471.61,1.83,2.37,-.031,h=.052)
            ctx.lowtree(c,u,-471.61,5.53,-.031)
    for x in (136.46,184.41,386.09):
        ctx.planting(c,x,-490.,x,-409.75,6.29,7.05,variation=.811,z=GRADE)
    g.finish('东南天际 · 深色大屋面与院前场地',c,(259.,-449.,GRADE))


def build(c):
    saved = ctx.R.getstate()
    ctx.R.seed(782030)
    try:
        _palette()
        _ground(c)
        _south_east(collection('南院近邻 · 东南远景',c))
        _south_garden(collection('南院近邻 · 西南林地',c))
        _south_middle(collection('南院近邻 · 南方空地',c))
        _east_land(collection('南院近邻 · 东南树带',c))
        _east_blocks(collection('南院近邻 · 东侧院落',c))
        _west(collection('南院近邻 · 公园以西住宅',c))
        _park(collection('南院近邻 · 公园东路西侧绿地',c))
    finally:
        ctx.R.setstate(saved)
