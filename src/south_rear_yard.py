"""一中生活院。分带铺面接至 X19、105.35，入口横向通道留空。"""
from math import cos, pi, sin
from random import Random
from dc import Geo, hedge, tree
from north_parts import bevel_box, tube
from south_base import group
from south_rear_dorm import W, E, CX, BAY, Y, WIDTH, NORTH, SOUTH, RETRACT
from south_rear_lib import ASPH, PATH, PATCH, LUSH, LOCKER, ROSE, FRAME, SILL, repeat
from sports import _rect

LEFT, RIGHT, TOP, END = 19.,105.35,-203.,-369.66
ENTRIES = (-207.90,-247.25,-291.37,-335.65)
STOOP = .036


def _gooseneck():
    # 宿舍近照为单臂白弯杆。原型朝向院子南面。
    g = Geo()
    bevel_box(g,'concrete',0,0,.071,.321,.335,.125,.006)
    bevel_box(g,'steel',0,0,.147,.253,.252,.042,.005)
    for s in (-1,1):
        for t in (-1,1):
            g.cyl('metal',s*.103,t*.103,.182,.011,.027,6)
    g.cyl('white',0,0,2.608,.079,4.916,14,.048)
    g.cyl(FRAME,0,0,.49,.096,.648,14,.085)
    g.cyl('steel',0,0,.832,.087,.042,14)
    tube(g,'white',[(0,-.869*(1-cos(t)),5.045+.869*sin(t))
                    for t in [i*1.206/13 for i in range(14)]],.047,10)
    g.rod('white',(0,-.555,5.856),(0,-1.029,6.02),.041,10)
    bevel_box(g,'steel',0,-1.155,6.011,.174,.479,.072,.021)
    bevel_box(g,'light',0,-1.169,5.965,.142,.390,.035,.012)
    return g


def _cover(g,x,y):
    g.box('steel',x,y,.0355,.318,.347,.009)
    g.box('black',x,y,.041,.252,.301,.004)
    for j in range(8):
        g.box(FRAME,x,y+(j-3.5)*.038,.045,.273,.014,.006)


def _verge(g,x1,x2,y,depth,mat=LUSH):
    x = (x1+x2)/2
    w = x2-x1
    g.base(mat,x,y,.007,w-.136,depth-.182,.087)
    for s in (-1,1):
        bevel_box(g,'concrete',x,y+s*(depth-.094)/2,.097,w,.108,.177,.008)
        bevel_box(g,'concrete',x+s*(w-.051)/2,y,.098,.102,depth-.204,.175,.008)


def _wallpath(g,i,north):
    sign = 1 if north else -1
    y = Y[i] + (NORTH if north else -SOUTH)
    r = E-BAY if (not north and i==3) else E
    w = r-W
    depth = 2.226 if north else 1.29
    g.box(PATH,(W+r)*.5,y+sign*depth*.5,.021,w,depth,.030)
    g.box('concrete',(W+r)*.5,y+sign*(depth-.067),.035,w-.018,.131,.024)
    g.box(SILL,(W+r)*.5,y+sign*.287,.035,w-.007,.566,.013)
    for j in range(1,round(w/BAY)):
        g.box('seam',W+BAY*j,y+sign*(depth+.44)/2,.0375,.016,depth-.71,.003)
    for dx in (.214,8*BAY-.198,16*BAY-.198,w-.214):
        x = E-dx if north else W+dx
        _cover(g,x,y+sign*.364)


def _corners(parent):
    col = group(parent,'一中寝楼通长便道',CX,(TOP+END)/2)
    g = Geo()
    for lo,hi in ((LEFT,W),(E,RIGHT)):
        center = (lo+hi)/2
        q = TOP
        for t in (*ENTRIES,END-3):
            a = t+3.
            if q>a:
                g.box(PATH,center,(a+q)*.5,.012,hi-lo,q-a,.024)
            if a>END+.01:
                _rect(g,ASPH,center,t,hi-lo,6.,.008)
            q = a-6.
    _rect(g,PATH,CX,(Y[-1]-SOUTH+END)/2,WIDTH,Y[-1]-SOUTH-END,.008)
    # 南排端部退进处的室外走道
    _rect(g,PATH,E-BAY*.5,Y[-1]-(SOUTH+RETRACT)*.5,BAY,SOUTH-RETRACT,.008)
    _wallpath(g,3,False)
    _wallpath(g,0,True)
    g.finish('四排寝楼 · 两侧步道及首尾散水',col,(CX,(TOP+END)/2,0.))


def _service(col):
    # u12 右下及正射约 4.1×2.3 m 的红顶绿面设施。避开臆测用途或字样。
    g = Geo()
    x,y = 27.015,-236.638
    w,d = 4.114,2.075
    g.box('stone',x,y,.092,w+.091,d+.066,.167)
    g.box(LOCKER,x,y,1.224,w,d,2.096)
    g.box(ROSE,x,y,2.371,w+.179,d+.176,.203)
    for i in range(5):
        u = x+w*(i*.25-.5)
        g.box('steel',u,y-d*.5-.009,1.184,.039,.036,2.087)
        if i==4:
            continue
        for h in (.323,2.06):
            g.box(FRAME,u+w*.125,y-d*.5-.019,h,w*.241,.031,.044)
        for h in range(4):
            g.box('seam',u+w*.125,y-d*.5-.013,.42+h*.054,.664,.024,.018)
        g.box(FRAME,u+w*.224,y-d*.5-.030,1.134,.034,.067,.123)
        bevel_box(g,ROSE,u+w*.125,y-.374,2.526,.736,.652,.129,.031)
    g.finish('星海楼南侧 · 红顶绿面设施',col,(x,y,0.))


def _forecourt(parent,i):
    north_edge = Y[i-1]-SOUTH if i else TOP
    south_edge = Y[i]+NORTH
    middle = (north_edge+south_edge)/2
    col = group(parent,'一中生活院 '+str(i+1),CX,middle)
    g = Geo()
    _rect(g,ASPH,CX,middle,WIDTH,north_edge-south_edge,.008)
    if i:
        _wallpath(g,i,True)
        _wallpath(g,i-1,False)
        x,y = [(63.23,-245.60),(62.43,-290.41),(62.51,-335.21)][i-1]
        _rect(g,PATCH,x,y,9.29,4.083,.0098)
    g.finish(f'生活院{i+1} · 灰色铺面与近楼散水',col,(CX,middle,0.))
    rng = Random(8427919+713*i)
    # 每排楼北立面浅草带。楼梯、主入口和通道前后保持开口。
    y = south_edge+3.733
    for a,b in ((21.65,26.24),(35.93,46.60),(48.73,58.93),
                (65.41,75.57),(77.83,88.59),(98.04,102.69)):
        _verge(g,a,b,y,1.337)
        hedge(col,(a+b)*.5,y+.394,b-a-.362,.32,rng.uniform(.408,.548),.094)
    for j,t in enumerate((23.8,41.77,53.67,69.19,84.37,100.16)):
        tree(col,t,y-.162,rng.uniform(4.4,6.1) if j else 6.78,
             'round' if j%3 else 'broad',.094)
    if i:
        y2 = north_edge-3.814
        for x in (42.11,86.37):
            _verge(g,x-1.142,x+1.142,y2,2.071,'soil')
            tree(col,x,y2,rng.uniform(6.27,7.185),'round',.094)
        if i==1:
            _service(col)
    g.finish(f'生活院{i+1} · 分段草带与树池',col,(CX,middle,0))
    repeat(_gooseneck(), f'生活院{i+1} · 白色弯臂路灯', col,
           [(x,y,.008,pi) for x in (47.54,76.74)])


def yards(parent):
    _corners(parent)
    for i in range(4):
        _forecourt(parent,i)
