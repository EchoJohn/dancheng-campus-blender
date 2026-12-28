"""Site furnishings visible at the southern frontage. All distances are metres.
Gate positions and pedestrian aisles use the campus system of coordinates.
"""
from dc import *
from craft import lathe, capbox, sweep
import random
import traffic
from construction import Wall

ROAD = -.155
DECK = -.018
RED='街角 · 铸铁红漆'
DARK='街角 · 橡胶底'
IVORY='街角 · 反光膜'
STEEL='街角 · 锌镀件'
LID='街角 · 球墨铸铁'
BLACK='街角 · 雨水口'
TILE='道 · 盲道'
GRIT='道 · 缘石'
ALERT='街角 · 褪色警示黄'
PALM='街角 · 校园路横幅红'

def palette():
    for key,color,r,m,g in [
        (RED,'AB2A23',.486,.146,.21),(DARK,'23272B',.73,0,.28),
        (IVORY,'EBE7DD',.314,.218,.07),(STEEL,'9D9D91',.364,.635,.11),
        (LID,'4F514C',.63,.39,.386),(BLACK,'1E201F',.84,.032,.423),
        (ALERT,'D2A547',.687,.022,.26),(PALM,'97383B',.51,.02,.11)]:
        mat(key,color,r,m,g)

def apron(c):
    # Slab meets the gate paving at the back, rolls off towards the roadway.
    # The opening is also removed from the raised kerb and the sidewalk slab.
    g=Geo()
    g.base(GRIT,0,-13.325,-.307,54.832,1.735,.093)
    n=74
    x1=-27.41; step=-2*x1/n
    for i in range(n):
        x=x1+step*i;gap=.00215
        p=[(-14.184,ROAD+.001),(-14.123,ROAD+.013),(-13.963,ROAD+.037),
           (-13.176,-.019),(-12.933,-.002),(-12.472,.0062),(-12.472,-.226),(-14.184,-.226)]
        k=len(p)
        v=[(u,y,z) for u in (x+gap,x+step-gap) for y,z in p]
        f=[tuple(range(k)),tuple(reversed(range(k,2*k)))]
        f.extend((j,j+k,(j+1)%k+k,(j+1)%k) for j in range(k))
        g.mesh('道 · 缘石',v,f)
    g.finish('车辆出入口 · 低接道路的缓坡侧石',c,(0,-13.3,0),.0018)

def tactile(c):
    # Linked 300 mm blocks with rounded ribs and punctuated end alerts.
    g=Geo()
    g.base(TILE,0,0,-.0023,.296,.36,.0068)
    for j in range(4):
        capbox(g,TILE,0,(j-1.5)*.086,.004,.256,.029,.006,.012,n=3)
    normal=g.finish('盲道 · 导向砖',c)
    g.base(TILE,0,0,-.0023,.296,.36,.0068)
    for i in range(4):
        for j in range(5):
            lathe(g,TILE,(i-1.5)*.069,(j-2)*.068,[(.016,.004),(.014,.009),(.012,.010)],9)
    warning=g.finish('盲道 · 提示砖',c)
    used=set()
    for side in (-1,1):
        for i in range(262):
            ob=warning if i in (0,1,260,261) else normal
            if ob.name in used:ob=dupe(ob,ob.name,c)
            else:used.add(ob.name)
            ob.location=(side*(28.151+.30*i),-9.531,DECK)

def hydrant(c,x,y,z):
    g=Geo()
    lathe(g,RED,x,y,[(r,z+h) for r,h in [
        (.147,-.012),(.157,.018),(.157,.048),(.127,.06),(.114,.081),
        (.104,.373),(.121,.395),(.123,.559),(.13,.58),(.135,.608),
        (.125,.627),(.119,.669),(.099,.715),(.061,.74),(.034,.748)]],20)
    for h,r in [(.202,.121),(.224,.121),(.33,.126),(.57,.146),(.595,.146)]:
        lathe(g,RED,x,y,[(r*.88,z+h-.012),(r,z+h-.009),(r,z+h+.012),(r*.88,z+h+.014)],22)
    for j in range(8):
        t=tau*j/8+.327
        g.cyl(STEEL,x+.136*cos(t),y+.136*sin(t),z+.052,.013,.018,6)
    for a,r in [(pi*.09,.055),(pi*1.09,.055),(pi*1.59,.088)]:
        u=Vector((cos(a),sin(a),0.));q=Vector((x,y,z+.47))
        for key,ra,rb,rad,n in [(RED,.04,.177,r,20),(RED,.147,.174,r+.012,18),(LID,.17,.191,r*.93,18),
                            (RED,.187,.221,r+.003,18),(RED,.218,.244,.026,6)]:
            sweep(g,key,[q+u*ra,q+u*rb],rad,n)
        if r>.08:
            for i in range(18):
                t=i/17
                v=Vector((x-.013*(1-t),y,z+.406-.249*sin(t*pi*.79)))+u*(.139+.068*t)
                # Interlocking chain on the blanking plug
                s=Vector((.009,0,0) if i%2 else (0,.011,0))
                g.line(LID,[v+s*cos(tau*j/10)+Vector((0,0,.018*sin(tau*j/10))) for j in range(10)],.002,4,True)
    g.cyl(LID,x,y,z+.738,.052,.022,16)
    g.cyl(STEEL,x,y,z+.757,.031,.035,5)
    g.finish('路侧 · 红漆地上栓',c,(x,y,z))

def cone(c,x,y,z,dark=False,turn=0.):
    g=Geo()
    k=DARK if dark else RED
    capbox(g,DARK,0,0,0,.352,.352,.034,.044)
    lathe(g,k,0,0,[(.155,.027),(.153,.054),(.139,.066),(.129,.075),(.038,.623),
        (.032,.656),(.023,.661),(.018,.655),(.018,.607),(.113,.065),(.137,.042),(.143,.028)],18,True)
    for a,b in [(.265,.336),(.408,.489)]:
        rr=lambda h:.1306-(h-.075)*.091/.548
        lathe(g,IVORY,0,0,[(rr(a),a),(rr(b),b),(rr(b)-.0025,b),(rr(a)-.0025,a)],18,True)
    ob=g.finish('交通锥 · '+('黑' if dark else '红'),c)
    ob.location=(x,y,z);ob.rotation_euler.z=turn

def slowing(c,x):
    # The transverse road strips in the street video are independent of the gate rails.
    g=Geo()
    for i in range(32):
        y=-21.47+(i-15.5)*.499
        h=ROAD
        pts=[(-.184,.0003),(-.177,.009),(-.129,.029),(-.073,.046),(-.034,.049),
             (.06,.049),(.119,.035),(.165,.017),(.18,.006),(.18,-.004),(-.184,-.004)]
        n=len(pts)
        vs=[(x-a,y+s*.246,h+b) for s in (-1,1) for a,b in pts]
        fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
        fs.extend((j,j+n,(j+1)%n+n,(j+1)%n) for j in range(n))
        g.mesh(DARK if i%2 else ALERT,vs,fs)
        for t in (-1,1):
            g.cyl(LID,x,y+t*.146,h+.048,.017,.006,9)
            g.cyl(STEEL,x,y+t*.146,h+.051,.009,.004,6)
    g.finish('校园路 · 拼接缓行带',c,(x,-21.47,ROAD))

def service(c):
    g=Geo()
    for x,y in [(-42.7,-8.38),(-27.31,-10.269),(27.553,-10.312),(49.184,-8.637),
                (66.125,-10.73),(-82.67,-8.71),(96.448,-8.27)]:
        z=DECK
        capbox(g,GRIT,x,y,z-.012,.866,.866,.016,.038)
        lathe(g,LID,x,y,[(.38,z-.001),(.381,z+.006),(.368,z+.01),(.34,z+.01),(.337,z+.001)],36,True)
        g.cyl(BLACK,x,y,z+.005,.338,.006,40)
        g.cyl(LID,x,y,z+.008,.328,.0039,40)
        for i in range(6):
            r=.079+i*.045
            lathe(g,STEEL if not i else LID,x,y,[(r,z+.009),(r,z+.013),(r-.009,z+.013),(r-.009,z+.009)],36,True)
        for i in range(36):
            a=tau*i/36
            for r in [.191,.237,.281]:
                g.box(LID,x+r*cos(a),y+r*sin(a),z+.0112,.034,.012,.004,a+.489)
        for s in (-1,1):
            capbox(g,BLACK,x+s*.157,y,z+.011,.021,.06,.0031,.008)
    g.finish('人行道 · 防滑圆形井盖',c,(0,-9,0))

def gratings(c):
    g=Geo()
    for i in range(12):
        x=-109.55+i*19.68
        for y in (-13.463,-29.544):
            if abs(x)<28.2:continue
            g.base(BLACK,x,y,ROAD-.006,.836,.466,.011)
            for s in [-1,1]:
                g.base(LID,x+s*.397,y,ROAD-.004,.044,.472,.015)
                g.base(LID,x,y+s*.212,ROAD-.004,.751,.046,.015)
                g.base(LID,x,y+s*.081,ROAD-.001,.749,.018,.011)
                for t in [-1,1]:g.cyl(STEEL,x+s*.397,y+t*.18,ROAD+.0112,.012,.004,6)
            for j in range(15):g.base(LID,x+(j-7)*.051,y,ROAD+.001,.025,.378,.0115)
    g.finish('校园路 · 路缘集水箅',c,(0,-21.,0))

def placards(c):
    g=Geo()
    for s in (-1,1):
        for i in (0,3,6,9):
            x=s*(29.695+i*6.788);y=-11.573
            for t in (.0,1.113):
                g.rod(STEEL,(x,y,2.038+t),(x,y-.973,2.038+t),.022,8)
                lathe(g,LID,x,y,[(.19,2.009+t),(.19,2.066+t),(.107,2.066+t),(.107,2.009+t)],14,True)
            g.box(PALM,x,y-.603,2.598,.016,.633,1.109)
            for d in (-1,1):
                g.box(IVORY,x+d*.009,y-.605,2.639,.004,.528,.83)
                for k in range(6):
                    g.box(PALM,x+d*.012,y-.408,2.854-k*.085,.003,.049,.052)
                # Non-text illustration on the banner, no speculative school names.
                for k in range(3):
                    g.box(ALERT,x+d*.0125,y-.628,2.331+k*.083,.003,.33-k*.058,.068)
                g.box(IVORY,x+d*.011,y-.617,2.142,.0026,.472,.022)
    g.finish('行道树 · 双面公益挂旗（图案示意）',c,(0,-11,0))

def build(parent):
    palette()
    c=collection('校园路 · 缘石、树池与沿街物件',parent)
    apron(c)
    tactile(collection('盲道 · 方向条及起止提示砖',c))
    service(c);gratings(c);placards(c)
    cc=collection('沿街 · 自行车及临时设施（点位估计）',c)
    # The red bicycle and dark cones follow the approach on the eastern pavement.
    for x,y,a,k,col in [(-36.42,-8.61,1.05,'bike','grey'),(-38.73,-8.55,-1.26,'bike','red'),
                        (-66.18,-8.42,1.21,'ebike','white'),(41.84,-8.418,-1.35,'bike','red'),
                        (34.316,-8.53,1.121,'bike','black'),(61.12,-8.44,-1.293,'ebike','silver')]:
        o=traffic.park(cc,x,y,a,k,col);o.location.z=DECK-.001
    hydrant(c,43.194,-8.923,DECK)
    for x,y,z,d in [(42.423,-9.012,DECK,True),(-35.268,-8.85,DECK,True),
                    (10.329,-12.154,.008,False),(-10.374,-12.135,.008,False),
                    (-19.156,-10.086,.008,True),(19.178,-10.15,.008,True)]:
        cone(cc,x,y,z,d,x*.343)
    for x in [-21.63,21.51]:slowing(c,x)
    import groundcover
    groundcover.footway(c)
    return c
