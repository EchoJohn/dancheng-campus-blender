"""一中场边实拍构件。东西钢网、六根运动场灯、北侧器械与平台、西侧草带和浅棚。"""
from math import pi, sin
from dc import Geo, dupe
from north_parts import bevel_box, tube
from south_base import group
from south_rear_ground import Y, X, NORTH, SOUTH, WEST, EAST, Z
from south_rear_lib import (POST, ZINC, FRAME, RACK, DIRT, WINTER, TARP,
                            TYRE, repeat)
from sports import _rect

TOP = 3.98
WALL_X = -108.55
EAST_OPENINGS = ((-325.30,4.2),(-291.37,4.0),(-247.25,3.4),(-200.50,4.8))


def _diamond(w):
    """每跨钢线直接截到框内。两组倾斜方向分开一根丝径，避免交点穿透。"""
    g = Geo()
    bottom = .116
    for z in (bottom, TOP):
        bevel_box(g, POST, w/2,0,z, w-.089,.048,.052,.003)
    for s in (-1,1):
        x = .072 if s < 0 else w-.072
        bevel_box(g,POST,x,0,(bottom+TOP)/2,.029,.031,TOP-bottom-.05,.003)
        for z in (.276,1.452,2.571,3.831):
            g.box(POST,x+s*.011,0,z,.063,.037,.068)
            for k in (-1,1):
                g.rod(FRAME,(x,k*.017,z),(x,k*.024,z),.008,6)
    xa,xb,za,zb = .084,w-.084,bottom+.024,TOP-.024
    nx, nz = round((xb-xa)/.086), 43
    dx, dz = (xb-xa)/nx,(zb-za)/nz
    for s in (-1,1):
        for j in range(-nx,nz):
            left, right = max(0.,-j-.5),min(nx,nz-j-.5)
            def p(q):
                return (xa+dx*q,.00185*s,za+dz*(j+.5+q) if s>0 else zb-dz*(j+.5+q))
            g.rod(ZINC,p(left),p(right),.0018,5)
    return g


def _pillar(g,x,y):
    bevel_box(g,POST,x,y,2.031,.092,.092,3.966,.004)
    bevel_box(g,POST,x,y,4.024,.103,.103,.026,.003)
    bevel_box(g,POST,x,y,.029,.157,.157,.043,.004)
    for i in (-1,1):
        for j in (-1,1):
            g.cyl(FRAME,x+.061*i,y+.061*j,.058,.009,.017,6)


def _fence(parent):
    for side,x,spans in (
          ('西',WEST,[(SOUTH+.13,NORTH-.09)]),
          ('东',EAST,[(a,b) for a,b in zip(
              [SOUTH+.13] + [y+w/2 for y,w in EAST_OPENINGS],
              [y-w/2 for y,w in EAST_OPENINGS] + [NORTH-.09])])):
        col = group(parent,'一中'+side+'边钢网',x,Y)
        g = Geo()
        n = 0
        for a,b in spans:
            count = round((b-a)/2.92)
            w = (b-a)/count
            proto = None
            for j in range(count+1):
                y = a+w*j
                _pillar(g,x,y)
                if j==count:
                    continue
                n += 1
                name = f'一中 · 场边菱网 {side}{n:02d}'
                if proto is None:
                    proto = o = _diamond(w).finish(name,col)
                    o.data['网丝直径_mm'] = 3.6
                else:
                    o = dupe(proto,name,col)
                o.location = (x,y,0.)
                o.rotation_euler.z = pi/2
        g.finish('一中 · '+side+'边网柱与柱脚',col,(x,Y,0))
    # 西边网柱内侧成列的白色竖盒，保持图像中的窄长比例，不附加标牌。
    col = group(parent,'西网竖面附件',WEST,Y)
    g = Geo()
    n = round((NORTH-.09-SOUTH-.13)/2.92)
    for i in range(n-6,0,-7):
        y = SOUTH+.13 + (NORTH-.09-SOUTH-.13)*i/n
        bevel_box(g,'wall',WEST+.122,y,3.551,.145,.215,.795,.011)
        bevel_box(g,'white',WEST+.137,y,3.948,.225,.261,.042,.006)
        for z in (3.24,3.79):
            g.box('steel',WEST+.056,y,z,.101,.127,.023)
        for j in range(12):
            g.box('grey',WEST+.196,y,3.281+j*.043,.004,.139,.009)
    g.finish('西网 · 成排竖盒',col,(WEST,Y,0))


def _lamp(heads=4):
    """三角形平托、侧面上扬的独立扁灯板，顶部有细短杆。"""
    g = Geo()
    bevel_box(g,'concrete',0,0,.079,.522,.545,.158,.018)
    bevel_box(g,'steel',0,0,.179,.401,.401,.052,.007)
    for a in (-1,1):
        for b in (-1,1):
            g.cyl(FRAME,.166*a,.166*b,.215,.018,.043,6)
    g.cyl(FRAME,0,0,.421,.157,.448,14,.136)
    g.cyl(FRAME,0,0,7.884,.133,14.675,14,.066)
    for z,r in ((.646,.143),(6.48,.116),(12.49,.094),(15.164,.091)):
        g.cyl(FRAME,0,0,z,r,.076,16)
    # 检修口与穿线保护弯
    bevel_box(g,'steel',-.118,0,1.158,.029,.108,.366,.009)
    bevel_box(g,FRAME,-.134,0,1.158,.011,.098,.344,.005)
    for z in (.999,1.317):
        g.rod('steel',(-.147,0,z),(-.136,0,z),.006,6)
    g.rod('steel',(0,0,15.19),(0,0,16.31),.021,8,.012)
    light_span = 1.134 if heads==4 else 1.550
    g.box(FRAME,.642,0,15.146,.079,2*light_span,.093)
    for s in (-1,1):
        g.rod(FRAME,(-.616,0,15.144),(.632,(light_span-.024)*s,15.144),.04,8)
        g.rod(FRAME,(0,0,15.377),(.633,(light_span-.024)*s,15.173),.032,8)
        g.rod(FRAME,(0,0,15.144),(.634,.542*s,15.144),.041,8)
    g.rod(FRAME,(-.615,0,15.144),(.645,0,15.144),.047,10)
    for j in range(heads):
        y = (j-(heads-1)*.5)*(.635 if heads==4 else .567)
        g.rod('steel',(.61,y,15.15),(.923,y,15.25),.035,8)
        # 压铸外壳，条形散热肋，向下为灯面。
        v = [(.815,y-.169,15.187),(1.502,y-.169,15.407),
             (1.502,y+.169,15.407),(.815,y+.169,15.187)]
        g.mesh(FRAME,v+[(x,y,z+.066) for x,y,z in v],
               [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,i+4) for i in range(4)])
        g.face('light',[(.863,y+.141,15.20),(1.467,y+.141,15.394),
                        (1.467,y-.141,15.394),(.863,y-.141,15.20)])
        for t in (-1,0,1):
            g.rod(FRAME,(.878,y+.084*t,15.275),(1.48,y+.084*t,15.466),.011,6)
    return g


def _lights(parent):
    col = group(parent,'南院运动场高灯',X,Y)
    o = repeat(_lamp(),'南院 · 运动场高杆灯',col,[
        (-88.46,-244.06,Z,0.),(8.89,-244.05,Z,pi)])
    o.data['灯架标高_m'] = 15.146
    o = repeat(_lamp(6),'南院 · 端部六头灯',col,[
        (-86.95,-157.22,Z,-.19*pi),(7.72,-156.52,Z,-.795*pi),
        (-87.29,-323.34,Z,.16*pi),(8.63,-323.36,Z,.84*pi)])
    o.data['灯架标高_m'] = 15.146


def _bars():
    g = Geo()
    for s in (-1,1):
        for k in (-1,1):
            x,y = s*.292,k*1.01
            g.cyl(POST,x,y,.581,.039,1.156,12)
            g.cyl(FRAME,x,y,1.226,.026,.204,10)
            g.cyl(TYRE,x,y,.042,.071,.076,14)
            g.cyl('steel',x,y,1.165,.049,.031,12)
            g.rod(FRAME,(x,y,1.323),(x,y,1.373),.036,10)
        g.rod(FRAME,(s*.292,-1.526,1.369),(s*.292,1.526,1.369),.027,12)
    return g


def _rungs():
    g = Geo()
    for s in (-1,1):
        g.cyl('steel',s*.562,0,.022,.106,.041,14)
        g.cyl(POST,s*.562,0,1.184,.047,2.328,12)
        g.cyl(FRAME,s*.562,0,2.35,.053,.034,12)
        for k in (-1,1):
            g.cyl('metal',s*.562,k*.077,.049,.013,.021,6)
    for j in range(8):
        h = .335+.276*j
        g.rod(POST,(-.533,0,h),(.533,0,h),.017,10)
    return g


def _singles():
    g = Geo()
    for j in range(4):
        y = (j-1.5)*1.75
        z = 1.939+min(j,2)*.232
        g.cyl('steel',0,y,.024,.102,.048,14)
        g.cyl(POST,0,y,z/2+.018,.044,z,12)
        g.cyl(FRAME,0,y,z+.019,.05,.024,12)
        if j!=3:
            g.rod(FRAME,(0,y,z-.067),(0,y+1.75,z-.067),.015,12)
    return g


def _platform(col):
    g = Geo()
    x0, w, y0, d = -86.43,15.46,-161.17,4.04
    cx,cy = x0+w*.5,y0+d*.5
    # 现场平台下部透空，前排疏支承和侧面停放的两叠密排腿架都能看清。
    for j in range(11):
        x = x0+.067+(w-.134)*j/10
        for k in (0,1,2):
            y = cy+(k-1)*(d/2-.109)
            g.box(FRAME,x,y,.361,.071,.071,.707)
            g.box('steel',x,y,.032,.196,.174,.048)
        g.box('steel',x,cy,.661,.095,d-.024,.118)
        g.cyl(FRAME,x,y0+d-.109,1.276,.024,.956,10)
    for k in range(3):
        g.box(FRAME,cx,cy+(k-1)*(d/2-.109),.693,w,.104,.118)
        g.box('steel',cx,cy+(k-1)*(d/2-.109),.224,w-.124,.036,.031)
    for j in range(10):
        bevel_box(g,'concrete',x0+w*(j+.5)/10,cy,.783,w/10-.013,d,.07,.006)
    for z in (.918,1.738):
        g.rod(FRAME,(x0+.036,y0+d-.109,z),(x0+w-.036,y0+d-.109,z),.023,10)
    for k in range(105):
        x = x0+.145+(w-.29)*k/104
        g.cyl(FRAME,x,y0+d-.109,1.328,.009,.819,7)
    for x in (x0+.061,x0+w-.067):
        for j in range(2):
            start = y0+.136+j*2.579
            for k in range(1,8):
                g.box(FRAME,x,start+.164*k,.349,.054,.036,.665)
            for k in range(2):
                g.box(FRAME,x,start+.666,1.076+.486*k,.038,1.294,.035)
            for k in range(10):
                g.cyl(FRAME,x,start+.087+.132*k,1.309,.009,.505,7)
            for y in (start+.036,start+1.296):
                g.cyl(FRAME,x,y,1.18,.019,.764,8)
    for j in range(4):
        bevel_box(g,'stone',x0+w+.15+j*.306,cy,.411-.082*j,
                  .306,1.564,.808-.164*j,.006)
    g.finish('北弯西角 · 架空活动平台与后栏',col,(cx,cy,0))


def _bin():
    g = Geo()
    g.cyl(RACK,0,0,.36,.223,.696,12,.255)
    g.cyl('steel',0,0,.71,.267,.051,12)
    g.cyl('black',0,0,.738,.223,.019,12)
    g.cyl(RACK,0,0,.784,.278,.086,12,.245)
    g.box('black',.247,0,.781,.022,.196,.055)
    return g


def _exercise(parent):
    col = group(parent,'北弯器械和平台',X,-159.)
    _platform(col)
    repeat(_rungs(),'北弯 · 肋木',col,[(x,-159.48,Z,0.) for x in (-9.52,-2.57,4.38)])
    repeat(_bars(),'北弯 · 双杠',col,[(x,-164.09,Z,0.) for x in (.23,3.14,5.82)])
    repeat(_singles(),'北弯 · 分级单杠',col,[(7.71,-162.8,Z,0.)])
    repeat(_bin(),'一中场边 · 绿桶',col,
           [(x,y,Z,a) for x,y,a in [(-61.56,-155.42,-pi/2),(-87.46,-231.45,0),
              (8.76,-183.98,pi),(8.8,-286.26,pi),(5.61,-157.04,-pi/2)]])
    # 除了北弯内侧的桌阵，照片上红色余地两张球桌呈红色网片。
    from sports import _table
    from south_rear_lib import TL, TT
    g = _table()
    g.materials = {dict(sp_tt=TT,sp_tt_legs=TL,sp_tt_net='brick').get(k,k):i
                   for k,i in g.materials.items()}
    repeat(g,'北弯余地 · 红网球桌',col,[(-12.08,-161.0,Z,0.),(-5.05,-161.1,Z,0.)])


def _shade(parent):
    # 正射西侧可辨长浅橙面。上缘、支承形式无正视证据，单列为可关闭构件。
    x, y, length = -87.72,-243.94,16.55
    col = group(parent,'一中西侧浅棚（估）',x,y)
    g = Geo()
    for j in range(5):
        v = y+length*(j/4-.5)
        bevel_box(g,FRAME,x,v,2.348,.136,.127,4.643,.008)
        bevel_box(g,'steel',x,v,.043,.312,.312,.07,.007)
        for s in (-1,1):
            for t in (-1,1):
                g.cyl('metal',x+s*.117,v+t*.117,.087,.012,.026,6)
        g.rod(FRAME,(x,v,4.133),(x+3.252,v,4.437),.042,8)
        g.rod(FRAME,(x,v,4.663),(x+3.277,v,4.441),.039,8)
        g.rod(FRAME,(x,v,3.30),(x+1.442,v,4.276),.042,8)
        for k in range(1,8):
            a = k/8
            b = (k+1)/8
            z = 4.133+a*.304 if k%2 else 4.663-a*.222
            zz = 4.663-b*.222 if k%2 else 4.133+b*.304
            g.rod(FRAME,(x+3.255*a,v,z),(x+3.255*b,v,zz),.018,6)
    for u,z in ((x-.028,4.711),(x+3.285,4.489)):
        g.box(FRAME,u,y,z,.071,length+.217,.092)
    g.finish('浅棚 · 靠网单边钢桁架',col,(x,y,0))
    for j in range(4):
        # 两边轻微起拱，窄折边在前沿下垂。
        def p(i,k):
            u = i/12
            v = k/4
            return (x-.055+3.455*u,y+length*((j+v)*.25-.50),
                    4.772-.226*u+.178*sin(pi*u)+.075*sin(pi*v))
        verts = [p(i,k) for i in range(13) for k in range(5)]
        faces = [(i*5+k,i*5+k+5,i*5+k+6,i*5+k+1) for i in range(12) for k in range(4)]
        g.mesh(TARP,verts,faces,smooth=True)
        for k in range(4):
            a,b = p(12,k),p(12,k+1)
            g.face(TARP,[a,(*a[:2],a[2]-.168),(*b[:2],b[2]-.168),b])
        tube(g,'cream',[p(i,0) for i in range(13)],.009,6)
    tube(g,'cream',[p(i,4) for i in range(13)],.009,6)
    o = g.finish('浅棚 · 四段暖色覆面',col,(x,y,0))
    o['读图限制'] = '俯视浅橙长条可见。高度、分段和用途按可拆轻棚推测。'


def _west(parent):
    col = group(parent,'西侧狭长草带', (WEST+WALL_X)/2, Y)
    split = -204.27
    g = Geo()
    for mat,a,b in ((WINTER,SOUTH,split),(DIRT,split,NORTH)):
        _rect(g,mat,(WEST+WALL_X)/2,(a+b)/2,WEST-WALL_X,b-a,Z)
    g.finish('运动场西 · 草地和北段素土',col,((WEST+WALL_X)/2,Y,0))
    # 两道低地埂隔开硬地与草面，按照片保留一段枯黄边。
    for x,w in ((WEST-.491,.815),(WALL_X+.264,.456)):
        _rect(g,DIRT,x,(SOUTH+split)/2,w,split-SOUTH,Z+.001)
    bevel_box(g,'stone',WEST-.079,(NORTH+SOUTH)*.5,.059,.141,NORTH-SOUTH,.114,.008)
    for x in (-107.6,-103.18,-89.04):
        g.box(DIRT,x,(NORTH+split)/2,.034,.127,NORTH-split-.128,.057)
    g.box(DIRT,-98.139,split+.27,.112,18.75,.493,.215)
    g.finish('运动场西 · 地埂与侧边',col,((WEST+WALL_X)/2,Y,0))
    _shade(parent)


def perimeter(parent):
    _west(parent)
    _fence(parent)
    _lights(parent)
    _exercise(parent)
