"""Surrounding streets only. Campus Road between the gates stays with the principal model."""
from dc import *
from street import ROAD,PAVE,TARMAC,WHITE,YELLOW,SIDE,car,DECK
from construction import Wall
from south_site import BOUNDARY
from craft import sweep,capbox
import street,context_city as ctx,skyline,sitework
from traffic import park
from math import hypot
R=random.Random(427788)
W0,W1=-149.81,-127.39
E0,E1=115.995,131.405
Y0,Y1=-400.073,-380.612
Y2=-29.95
WIDTH=Y1-Y0
MIDDLE=(Y1+Y0)/2
def rect(g,k,x0,x1,y0,y1,z=-.019,depth=.248):
    assert x1>x0 and y1>y0
    g.base(k,(x0+x1)/2,(y0+y1)/2,z-depth,x1-x0,y1-y0,depth)

def strip(g,k,x0,y0,x1,y1,w,z,h):
    g.base(k,(x0+x1)/2,(y0+y1)/2,z,hypot(x1-x0,y1-y0),w,h,atan2(y1-y0,x1-x0))

def roads(c):
    g=Geo()
    # Four arms share the asphalt grade and stop at a single east-west slab.
    for l,r in ((W0,W1),(E0,E1)):
        rect(g,TARMAC,l,r,Y1,Y2,ROAD,.483)
        rect(g,TARMAC,l if l<0 else 117.802,r if l<0 else 129.017,-492,Y0,ROAD,.483)
    rect(g,TARMAC,-409.775,401.19,Y0,Y1,ROAD,.486)
    g.finish('三面街巷 · 沥青及十字口',c,(0,-230,0))
    rect(g,PAVE,-157,W0,-378,Y2)
    rect(g,PAVE,E1,139,-378,Y2)
    # South-side paving between the street and the high-rise respects the two chamfers.
    a,b,t,d,e,f,yq,p=BOUNDARY
    L=-107.741;H=107.741
    wpad=[(W1,Y1),(W1,Y2),(L,Y2),(L,a[1]),a,p,yq,f,(-86.178,Y1)]
    spad=[(-86.178,Y1),f,e,(106.998,Y1)]
    epad=[(E0,Y1),(106.998,Y1),e,d,t,b,(H,b[1]),(H,Y2),(E0,Y2)]
    for idx,pts in enumerate((wpad,spad,epad)):
        g.slab(PAVE,pts,-.299-.0003*idx,.28+.0003*idx)
    for x1,x2 in [(-405,W0),(E1,402)]:rect(g,PAVE,x1,x2,Y1,-378)
    for x1,x2 in [(-400,W0),(W1,117.802),(129.017,400)]:rect(g,PAVE,x1,x2,-408,Y0)
    for x1,x2 in [(-152,W0),(W1,-118),(116,117.802),(129.017,131.4)]:rect(g,PAVE,x1,x2,-492,-408)
    g.finish('一中校外 · 三侧人行道及临街广场',c,(0,-228,0))
    for x in (W0,W1,E0,E1):
        for a,b in ([(-377.087,-202.81),(-194.97,-33.74)] if x==E0 else [(-377.087,-145.81),(-138.56,-33.74)] if x==W0 else [(-377.087,-33.74)]):
            strip(g,SIDE,x,a,x,b,.203,-.189,.182)
    for y in (Y0,Y1):
        for x1,x2 in ((-393.343,W0-4.48),(W1+6.125,-86.78),(-83.277,-1.996),
                      (3.32,9.12),(19.23,47.02),(52.4,109.81),(E1+4.67,389.31)):
            strip(g,SIDE,x1,y,x2,y,.197,-.187,.181)
    for y in (Y0,Y1):
        for x,s in ((W0,-1),(W1,1),(E0,-1),(E1,1)):
            size=3.341
            pts=[(x+size*s*(1.-cos(t*pi/16)),y+(size*(1.-sin(t*pi/16)))*(1 if y==Y1 else -1)) for t in range(9)]
            for a,b in zip(pts,pts[1:]):
                strip(g,SIDE,*a,*b,.201,-.179,.172)
    # Narrow driveway connections overlay the nominal footway, with the toe cut to the asphalt.
    def slope(points,hi):
        lows=[-.218]*len(points)
        v=[(*p,z) for heights in (lows,hi) for p,z in zip(points,heights)]
        g.mesh('concrete',v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    # Paving between a building and road is thin. Use a 1.2 m projecting taper at the kerb.
    slope([(109.694,-202.781),(E0,-202.781),(E0,-195.133),(109.694,-195.133)],[.008,-.011,-.011,.008])
    slope([(E0,-202.781),(117.25,-202.781),(117.25,-195.133),(E0,-195.133)],[-.011,ROAD+.003,ROAD+.003,-.011])
    slope([(-157.048,-145.81),(W0,-145.81),(W0,-138.56),(-157.048,-138.56)],[.003,-.012,-.012,.003])
    slope([(W0,-145.81),(W0+1.211,-145.81),(W0+1.211,-138.56),(W0,-138.56)],[-.012,ROAD+.002,ROAD+.002,-.012])
    for l,r in [(-86.78,-83.277),(-1.996,3.32),(9.12,19.23)]:
        slope([(l,Y1),(r,Y1),(r,-373.46),(l,-373.46)],[-.01,-.01,.008,.008])
        slope([(l,Y1-1.134),(r,Y1-1.134),(r,Y1),(l,Y1)],[ROAD+.002,ROAD+.002,-.01,-.01])
    g.finish('一中校外 · 弧形路口与门前接坡',c,(0,-240,0))
    # Most of the dark strip on the park side is planted, separate from the fenced strip of the school.
    for x0,x1,y0,y1 in [(-120.601,-109.832,-348.19,-47.641),(-155.317,-151.424,-374.4,-145.81),(-155.317,-151.424,-138.56,-38.18),
        (-126.162,-123.532,-371.97,-41.543),(110.14,113.563,-191.636,-47.218),
        (110.112,113.485,-370.12,-222.524),(133.39,137.883,-369.17,-232.279)]:
        rect(g,'道 · 绿带',x0,x1,y0,y1,.035,.116)
        for x in [x0,x1]:strip(g,SIDE,x,y0,x,y1,.151,-.028,.121)
    g.slab('道 · 绿带',[(-120.601,-348.19),(-109.832,-348.19),(-109.833,-350.37),
       (-86.971,-373.761),(-86.975,-377.29),(-107.71,-377.295),(-120.625,-367.412)],-.074,.108)
    for a,b in [(-82.196,-3.96),(20.4,106.78)]:
        rect(g,'道 · 绿带',a,b,-378.353,-374.941,.025,.089)
    g.finish('公园东路 · 条状林地与路缘',c,(-43,-235,0))

def marks(c):
    g=Geo();z=ROAD+.0043
    for low,high in ((-393.,-156.19),(-119.66,110.063),(137.16,396.03)):
        for s in (-1,1):
            g.box(YELLOW,(low+high)/2,MIDDLE+s*.123,z,high-low,.124,.008)
            n=round((high-low)/7.41)
            for i in range(n):
                x=low+(i+.5)*(high-low)/n
                g.box(WHITE,x,MIDDLE+s*3.655,z,3.067,.12,.007)
            g.box(WHITE,(low+high)/2,MIDDLE+s*6.961,z,high-low,.089,.006)
    for k in (-1,1):
        g.box(YELLOW,-138.6+k*.118,(-489+Y0-7.5)/2,z,.114,489+Y0-7.5,.007)
    for x,dx in [(-138.6,21.767),(123.7,14.461)]:
        for s in (-1,1):
            for j in range(20):
                g.box(WHITE,x+s*(dx*.5+3.241),MIDDLE+(j-9.5)*.916,z,3.718,.422,.006)
            n=round(dx/.957)
            for j in range(n):
                g.box(WHITE,x+(j-(n-1)*.5)*.957,MIDDLE+(WIDTH/2+3.04)*s,z,.463,3.443,.006)
    g.finish('公园北路及四个路口 · 交通标线',c,(0,-391,0))

def avenue(c):
    R=random.Random(38183)
    g=Geo()
    for x,lo,hi,sp,z,mode in [(-153.256,-369.31,-39.4,6.107,.035,0),(-124.851,-369.821,-43.595,6.92,.035,1),
             (-118.028,-364.161,-52.678,5.623,.035,0),(-113.189,-355.37,-49.81,6.201,.035,2),
             (111.815,-368.353,-49.717,6.31,.035,3),(135.017,-368.209,-43.617,6.61,-.019,0)]:
        for j in range(round((hi-lo)/sp)+1):
            y=lo+j*sp+R.uniform(-.374,.659);u=x+R.uniform(-.448,.412)
            if x<W0 and -148.419<y<-135.47:continue
            if 0<x<130 and -221.15<y<-192.054:continue
            if x>132 and -75.<y<-65:continue
            h=R.uniform(7.7,11.246) if mode!=2 else R.uniform(5.916,9.731)
            if mode in (1,3) or (mode==2 and j%3==0) or (x>132 and -271<y<-125):
                tree(c,u,y,h,('plane' if mode==1 else 'poplar' if mode==3 else 'round'),z)
            else:ctx.lowtree(c,u,y,h,z)
            if x==-113.189:
                ctx.lowtree(c,u+1.873,y-1.74,R.uniform(2.13,4.366),z)
                if j%3==0:tree(c,u+1.456,y-1.272,R.uniform(2.21,3.076),'shrub',z)
    for x in (-123.325,113.992):
        for i in range(10):
            y=-363.216+i*34.721
            if abs(y+198.84)<6.:continue
            lamp(c,x,y,pi/2,9.7)
    for j in range(36):
        x=-106.491+6.013*j
        if 6.<x<21 or -2.619<x<3.6 or -89.45<x<-81.16:continue
        y=-376.73+R.uniform(-.325,.314)
        tree(c,x,y,R.uniform(6.5,9.353),'broad',.025)
        if j%5==0:lamp(c,x+2.953,-379.525,0,8.81)
    for i in range(108):
        x=-385+7.253*i
        if -155<x<-119 or 113<x<139:continue
        ctx.lowtree(c,x,-402.008+R.uniform(-.395,.261),R.uniform(6.732,10.61),-.019)
    for y in (-366.74,-363.,-359.71):
        for x in (-115.71,-111.362,-106.9,-102.11):
            if x<-109.694 or x+y<-463:ctx.lowtree(c,x,y,R.uniform(6.12,9.994),.01)
    for i in range(10):
        y=-357.861+i*32.963
        for x in (-126.787,-150.621,114.788):
            if x>0 and abs(y+199)<6.2:continue
            sitework.grate(g,x,y,DECK+.001)
    g.finish('校外街口 · 雨水口',c,(0,-193,0))

def parking(c):
    t=collection('公园北路及东侧临停 · 仅示意',c)
    for x in (117.585,129.721):
        for j in range(55):
            y=-371.68+6.022*j+R.uniform(-.291,.424)
            if R.random()>.652 or abs(y+199.)<7.81 or -75.<y<-65.:continue
            street.car(t,x+R.uniform(-.153,.165),y,pi+R.uniform(-.026,.027) if x<124 else 0)
    for j in range(36):
        x=-104.+6.186*j+R.uniform(-.106,.331)
        if R.random()<.217 or -5.483<x<5.932 or 6.525<x<22. or -89.368<x<-80:continue
        street.car(t,x,-382.44,pi/2+R.uniform(-.035,.04))
    for x,y,a in ((-141.224,-78.146,pi),(-145.887,-178.382,pi),(-145.167,-201.887,pi),
                  (-132.991,-232.891,0),(-136.141,-275.965,0),(-134.774,-131.656,0),
                  (121.863,-259.846,pi),(126.342,-225.867,0),(121.873,-141.517,pi),
                  (-57.406,-385.809,pi/2),(44.773,-394.28,-pi/2),(58.485,-392.756,-pi/2)):
        street.car(t,x,y,a)

def stalls(c):
    """The two shallow roofs seen beside the opening on the east side of the dining hall."""
    g=Geo()
    for y,d in [(-206.038,6.371),(-214.851,10.986)]:
        x=112.397;w=4.622
        g.base('wall',x,y,-.019,w,d,3.418)
        g.base('roof',x,y,3.394,w+.463,d+.146,.212)
        g.base('cap',x,y,3.589,w+.493,d+.159,.067)
        n=2 if d<7 else 3
        wall=Wall(g,x+w/2,y,pi/2)
        for i in range(n):
            u=(i+.5-n/2)*d/n;span=d/n-.264
            wall.box('seam',u,-.033,1.402,span,.071,2.824)
            for j in range(25):wall.box('trim',u,-.08,.141+j*.093,span-.133,.067,.082)
            wall.box('glass',u,-.071,2.589,span-.066,.046,.389)
            wall.box('道 · 蓝棚',u,-.126,3.131,span+.183,.242,.513)
            for k in (-1,1):wall.box('steel',u+k*span*.5,-.112,1.414,.082,.109,2.841)
    g.finish('餐厅外侧 · 沿街平顶小屋（估）',c,(112.36,-212.,0))

def build(root):
    ctx.palette();skyline.palette()
    c=collection('街景 · 公园东路南段及公园北路',root)
    roads(c);marks(c);avenue(c);parking(c);stalls(c)
