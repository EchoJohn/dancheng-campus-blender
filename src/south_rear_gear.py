"""南院器材。篮架以底线中心为原点，局部 +Y 朝内场。排球架与网绳分开编辑。"""
from math import pi
from dc import Geo
from north_parts import bevel_box, ring, tube
from south_base import group
from south_rear_ground import X, BB, VB, Z
from south_rear_lib import (BOARD, RACK, RIM, MESH, BAND, VC, TYRE,
                            TT, TL, TN, FRAME, repeat)


def _press(g, material, x, w, profile):
    """折弯件的纵剖面按 X 方向拉伸。"""
    pts = list(profile)
    area = sum(a*d-b*c for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]))
    if area < 0:
        pts.reverse()
    n = len(pts)
    v = [(x+k*w/2,y,z) for k in (-1,1) for y,z in pts]
    f = [tuple(reversed(range(n))),tuple(range(n,2*n))]
    f += [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    g.mesh(material,v,f)


def _wheel(g,x,y,r,w):
    g.rod(TYRE, (x-w/2,y,r), (x+w/2,y,r), r, 16)
    g.rod('metal', (x-w*.61,y,r), (x+w*.61,y,r), r*.47, 10)
    for side in (-1,1):
        g.box('steel',x+side*w*.58,y,r*1.35,.008,r*.95,r*1.16)
        g.rod(FRAME,(x+side*w*.61,y,r),(x+side*w*.70,y,r),.007,6)


def _ballast(g):
    # 低车架、扁后配重、斜切前肩。两轴包胶小轮藏在离地 43 mm 的底架里。
    bevel_box(g,RACK,0,-1.155,.121,1.036,2.126,.156,.009)
    _press(g,RACK,0,1.05,[(-2.218,.193),(-1.365,.193),(-1.53,.364),(-2.19,.364)])
    _press(g,RACK,0,1.048,[(-.198,.197),(-.105,.197),(-.115,.352),
                           (-.238,.621),(-.30,.621),(-.29,.319)])
    # 上口收窄的折板护肩。
    for s in (-1,1):
        wing = [(.518*s,-.238,.168),(.518*s,-.238,.351),
                (.104*s,-.238,.621),(.104*s,-.238,.168)]
        if s > 0:
            wing.reverse()
        r = [(x,y+.135,z) for x,y,z in wing]
        g.mesh(RACK, wing+r, [(3,2,1,0),(4,5,6,7)]+
               [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
        for y in (-.46,-1.974):
            _wheel(g,s*.327,y,.058,.049)
        for y in (-.175,-2.122):
            g.cyl('steel',s*.458,y,.027,.027,.045,10)
            g.cyl(TYRE,s*.458,y,.006,.042,.012,12)
        for x in (.354,.464):
            g.cyl('metal',s*x,-.302,.204,.012,.014,6)


def _brace(g):
    # 后撑是实拍中的上窄下宽三角管架，接近配重的一截为细吊杆和花篮。
    for s in (-1,1):
        u,v,w = (.094*s,-.603,2.484),(.112*s,-.985,1.796),(.482*s,-1.41,.99)
        tube(g,RACK,[u,v,w],.018,7)
        g.rod(RACK,v,(.112*s,-1.41,.99),.017,7)
        a,b = (.482*s,-1.41,.99),(.467*s,-1.75,.375)
        g.rod('metal',(.480*s,-1.45,.919),(.468*s,-1.727,.416),.009,8)
        g.rod(RACK,a,(.479*s,-1.465,.891),.021,7)
        g.rod('steel',(.477*s,-1.484,.855),(.476*s,-1.566,.708),.014,6)
        g.rod(RACK,b,(.468*s,-1.71,.447),.019,8)
        g.cyl(RACK,.467*s,-1.75,.369,.034,.015,10)
    for w,y,z in ((.106,-.603,2.484),(.113,-.985,1.796),(.483,-1.41,.99)):
        g.rod(RACK,(-w,y,z),(w,y,z),.018,8)


def _board(g):
    bevel_box(g, BOARD,0,1.192,3.425,1.774,.016,1.024,.002)
    for s in (-1,1):
        x = .882*s
        bevel_box(g,RACK,x,1.177,3.425,.036,.048,1.050,.003)
        bevel_box(g,RACK,0,1.177,3.425+s*.508,1.726,.048,.034,.003)
        # 宽边白线与瞄准框贴在有机玻璃朝向球场的一侧。
        g.box('white',s*.852,1.2015,3.425,.05,.002,1.004)
        g.box('white',0,1.2015,3.425+s*.476,1.654,.002,.050)
        g.box('white',s*.270,1.2017,3.250,.050,.002,.45)
        g.box('white',0,1.2017,3.250+s*.20,.490,.002,.05)
        for z in (2.987,3.88):
            a = (.109*s,.298,3.125 if z>3.4 else 3.014)
            b = (.817*s,1.148,z)
            g.rod(RACK,a,b,.018,8)
            g.box(RACK,b[0],1.155,z,.086,.018,.095)
            g.rod('metal',(.095*s,.298,a[2]),(.135*s,.298,a[2]),.012,6)
            g.rod('metal',(b[0],1.137,z),(b[0],1.151,z),.010,6)
    # 顶缘 3.05 m。照片中的学校室外架篮圈下没有整副下挂网。
    bevel_box(g,'steel',0,1.218,3.035,.218,.026,.181,.004)
    bevel_box(g,RIM,0,1.284,3.028,.159,.16,.019,.004)
    ring(g,RIM,(0,1.575,3.040),(1,0,0),(0,1,0),.235,.010,48,8)
    for s in (-1,1):
        g.rod(RIM,(.087*s,1.228,2.989),(.161*s,1.402,3.037),.008,7)
        for z in (2.978,3.091):
            g.rod('metal',(.078*s,1.228,z),(.078*s,1.242,z),.009,6)


def _hoop():
    g = Geo()
    _ballast(g)
    _press(g,RACK,0,.225,[(-.364,.180),(-.132,.18),(-.112,2.843),(-.322,2.72)])
    _press(g,RACK,0,.201,[(-.636,2.442),(-.635,2.644),(.259,3.165),
                           (1.155,3.165),(1.155,3.008),(.306,2.998)])
    _brace(g)
    _board(g)
    return g


def _post():
    g = Geo()
    # 小车的长边朝向场外，内侧两止动脚与外侧一对脚轮。
    bevel_box(g, RACK, .275,0,.101,.774,.47,.109,.006)
    _press(g, VC, .340,.487,[(-.238,.150),(.238,.150),(.186,.26),(-.186,.26)])
    for s in (-1,1):
        g.rod(VC,(.535,s*.184,.26),(.019,s*.025,.641),.021,8)
        g.cyl(TYRE,.001,s*.176,.030,.029,.06,10)
        g.rod(TYRE,(.623,.165*s,.064),(.623,.212*s,.064),.064,14)
        g.rod('metal',(.623,.160*s,.064),(.623,.221*s,.064),.021,8)
    g.cyl(VC,0,0,.833,.041,1.37,16)
    g.cyl('metal',0,0,2.016,.031,1.057,16)
    for z in (.294,.64,1.36,1.495,2.43):
        g.cyl(FRAME,0,0,z,.047,.031,12)
    g.cyl('white',0,0,2.539,.036,.022,16)
    # 调高孔与张紧器
    for i in range(6):
        g.rod('black',(0,.028,1.574+.065*i),(0,.034,1.574+.065*i),.006,8)
    g.box(VC,.068,0,1.252,.076,.093,.119)
    g.rod(FRAME,(.078,-.095,1.26),(.078,.052,1.26),.016,10)
    g.rod(FRAME,(.078,-.094,1.26),(.125,-.094,1.169),.009,7)
    g.rod(TYRE,(.125,-.085,1.169),(.125,-.166,1.169),.014,10)
    g.rod(MESH,(.078,-.016,1.29),(.003,-.007,2.468),.004,6)
    return g


def _net(drop,slant):
    g = Geo()
    length = 4.80
    def point(x,d):
        t = x/length
        return (x,.013*(1-t*t)*(1+d),2.433+slant*t-drop*(1-t*t)-d)
    def tape(depth,height):
        v = [(x,y+offset,z) for i in range(25) for x,y,z in
             (point(-length+.4*i,depth),point(-length+.4*i,depth+height))
             for offset in (-.004,.004)]
        # 每截由上前、上后、下前、下后组成。
        f = [(0,1,3,2),(96,98,99,97)]
        for i in range(0,96,4):
            for a,b in ((0,1),(1,3),(3,2),(2,0)):
                f.append((i+b,i+a,i+a+4,i+b+4))
        g.mesh(BAND,v,f)
    tape(0,.07)
    tape(.95,.05)
    for i in range(1,10):
        tube(g,MESH,[point(-length+.4*j,.1*i) for j in range(25)],.0022,5)
    for i in range(97):
        x = (i-48)*.10
        g.rod(MESH,point(x,.061),point(x,.96),.0022,5)
    for s in (-1,1):
        g.rod(BAND,point(s*length,.03),point(s*length,.971),.011,8)
        g.rod(MESH,point(s*length,.03),(s*5.33,0,2.457),.004,6)
        g.rod(MESH,point(s*length,.97),(s*5.33,0,1.350),.003,6)
    return g


def courts(parent):
    baskets = group(parent,'南院十六副绿篮架',X,-233.17)
    o = repeat(_hoop(), '一中 · 移动箱式篮球架', baskets,
               [(x,y+sign*14,Z,pi if sign>0 else 0) for x,y in BB for sign in (1,-1)])
    o.data['篮圈顶面_m'] = 3.05
    vb = group(parent,'南院五组排球网',X,VB[0][1])
    repeat(_post(), '一中 · 排球网柱', vb,
           [(x+sign*5.33,y,Z+.002,pi if sign<0 else 0) for x,y in VB for sign in (-1,1)])
    for i,((x,y),drop) in enumerate(zip(VB,(.162,.196,.142,.096,.112)),1):
        o = _net(drop, .014*(-1)**i).finish(f'排球 · 网绳与白包带 {i}', vb)
        o.location = (x,y,Z+.002)


def table_tennis(parent):
    from sports import _table
    col = group(parent,'北弯乒乓球区',X,-188.9)
    # 冬季照片里已被多次移位，保留三列大致错位和边侧较密的摆放。
    pos = [(-65.02,-193.15),(-62.2,-185.1),(-59.25,-195.45),
           (-56.3,-181.6),(-58.2,-190.7),(-49.8,-190.4),
           (-49.0,-195.2),(-48.8,-180.3),(-49.65,-185.77),
           (-42.,-186.60),(-41.3,-180.8),(-41.4,-191.8),
           (-33.8,-187.1),(-32.9,-191.3),(-33.05,-180.45),
           (-25.2,-186.3),(-24.2,-191.1),(-26.,-181.3),
           (-19.8,-194.7),(-17.7,-188.5),(-17.3,-182.85)]
    g = _table()
    alias = {'sp_tt':TT, 'sp_tt_legs':TL, 'sp_tt_net':TN}
    g.materials = {alias.get(k,k):i for k,i in g.materials.items()}
    repeat(g,'南院乒乓球桌 · 双拱架',col,
           [(x,y,Z,(-1)**i*.012*(i%4)) for i,(x,y) in enumerate(pos)])
