"""一中四排住宿楼。第一排六层，后三排五层，南末排带东南退台。"""
from math import cos, pi, sin
from random import Random
from dc import Geo, dupe, label
from north_parts import ring
from south_base import group
from south_rear_lib import BRICK, PIER, RECESS, PLINTH, CORNICE, SILL
from south_rear_windows import panel, surround, room, narrow, door, stairs
from south_rear_service import FRONT, cooler, shelves, down

Y = (-225.21,-269.26,-313.47,-357.83)
NAMES = ('星海楼','二号公寓','三号公寓','四号公寓')
COUNTS = (6,5,5,5)
W = 20.30
BAY = 3.64
WIDTH = 23*BAY
E, CX = W+WIDTH, W+WIDTH/2
NORTH, SOUTH = 9.46, 9.65
RETRACT = 1.16
TOWERS = (3,11,19)
ROOM = .319
AXES = (W+2.5*BAY,E-2.5*BAY)


def levels(count):
    return [.25]+[3.97+3.6*i for i in range(count-1)]


def _place(g,title,col,origin,angle=0.):
    ob = g.finish(title,col)
    ob.location = origin
    ob.rotation_euler.z = angle
    return ob


def _porch(g,x):
    # 门扇落在第三级平台，厚混凝土挑篷前缘有一条下挂。
    panel(g,'stone',x-1.584,x+1.584,.041,.124,-1.347,1.352)
    panel(g,SILL,x-1.537,x+1.537,.124,.245,-1.005,1.013)
    panel(g,RECESS,x-1.951,x+1.951,3.187,3.488,-2.017,2.034)
    panel(g,'concrete',x-1.968,x+1.968,3.145,3.578,-2.127,.114)
    for s in (-1,1):
        g.box('concrete',x+1.918*s,-1.002,3.362,.104,2.011,.378)
        g.box(RECESS,x+1.339*s,.003,1.664,.142,.209,2.882)
        g.box('light',x+.906*s,-1.172,3.169,.353,.118,.044)
        for y,z in ((-1.267,.125),(-.919,.246)):
            g.box('seam',x,y+.023*s,z,2.993,.021,.003)
    g.box(CORNICE,x,-.98,3.503,3.702,1.907,.032)
    g.box('steel',x,-1.914,3.184,3.731,.026,.012)


def _tower(g,win,gr,rng,left,floors,roof):
    right = left+BAY
    center = (left+right)*.5
    face = -.539
    panel(g,PLINTH,left,right,.003,.25,face,.858)
    for k,b in enumerate(floors):
        level = floors[k+1] if k+1<len(floors) else roof
        mat = BRICK if k==0 else PIER
        bottom = b+(.826 if not k else .127)
        h = 2.33 if not k else 2.985
        w = 1.73 if not k else 1.801
        surround(g,mat,left,right,b,level,center,w,bottom,h,face,.858)
        stairs(win,gr,rng,center,face,bottom,w,h,ground=(k==0))
    surround(g,PIER,left,right,roof,roof+3.093,center,1.795,roof+.175,2.393,face,.858)
    stairs(win,gr,rng,center,face,roof+.175,1.795,2.393)


def _partition(index):
    # 大窗对大窗，成对小窗放在浅色凹槽中。楼梯两旁保留单个小窗。
    j = min(index,22-index)
    s = -1 if j%2==0 else 1
    return s if index<=11 else -s


def _bay(g,win,guard,rng,j,front,floors,roof,slots):
    left,right = j*BAY,(j+1)*BAY
    center = left+BAY/2
    side = _partition(j)
    x = center+side*.512
    xt = center-side*1.237
    if side<0:
        main = (left,right-1.164)
        slot = (right-1.164,right)
    else:
        main = (left+1.164,right)
        slot = (left,left+1.164)
    is_door = front and j in (2,20)
    slots.append((xt,side,is_door))
    panel(g,PLINTH,left,right,.002,.25)
    for k,b in enumerate(floors):
        last = k+1 == len(floors)
        t = roof if last else floors[k+1]
        if last and not (j==11 and front):
            t += 1.533
        if k==0 and is_door:
            surround(g,BRICK,left,right,b,t,center,2.64,b,2.775)
            door(win,center,0.,b,2.64,2.775)
            _porch(g,center)
            continue
        bottom = b+.851
        h = 2.14 if k else 2.264
        a,c = main
        if k and j==0:
            panel(g,PIER,a,a+.256,b,t)
            a += .256
        elif k and j==22:
            panel(g,PIER,c-.256,c,b,t)
            c -= .256
        surround(g,PIER if last else BRICK,a,c,b,t,x,1.726,bottom,h)
        room(win,guard,rng,x,bottom,h,1.726,last,k==0)
        low = b+1.372
        surround(g,PIER if k else BRICK,*slot,b,t,xt,.574,low,1.24,FRONT,.242)
        narrow(win,rng,xt,low)
        if last and side>0 and j<22 and not (front and j in (2,18)):
            # 顶层窄凸肋正好落在相邻两大窗的砖墙上。
            panel(g,PIER,right-.144,right+.144,b,t,-.133,.138)
    # 薄立面边肋和小窗包角。
    edge = slot[0] if side<0 else slot[1]
    e = edge - side*.013
    panel(g,RECESS,e-.012,e+.012,floors[1],roof+1.509 if not (front and j==11) else roof,
          FRONT-.077,.078)


def _side(parent,i,north,floors,roof,cache):
    title = NAMES[i] + (' · 北立面' if north else ' · 南立面')
    face_y = Y[i] + (NORTH if north else -SOUTH)
    start_x = E if north else W
    col = group(parent,title,CX,face_y)
    loc,ang = (start_x,face_y,0.),pi if north else 0.
    rng = Random(78357 + i*127 + north)
    g,win,guard = Geo(),Geo(),Geo()
    slots = []
    bays = 22 if (i==3 and not north) else 23
    for j in range(bays):
        if north and j in (3,19):
            _tower(g,win,guard,rng,j*BAY,floors,roof)
        else:
            _bay(g,win,guard,rng,j,north,floors,roof,slots)
    _place(g,title+' · 窗间墙与门廊',col,loc,ang)
    _place(win,title+' · 推拉窗、上悬扇与楼梯窗',col,loc,ang)
    _place(guard,title+' · 底层斜格护窗',col,loc,ang)
    shelves(g,slots,floors)
    for x in (.214,8*BAY-.198,16*BAY-.198,bays*BAY-.214):
        # 远离开窗、压条和可开启小扇。
        down(g,x,0.,floors,roof)
    _place(g,title+' · 外机板和雨水管',col,loc,ang)
    for n,(x,side,is_door) in enumerate(slots,1):
        key = (len(floors),side,is_door)
        name = title+f' · 外机与管束 {n:02d}'
        world = (start_x+(-x if north else x), face_y,0.)
        if key not in cache:
            o = _place(cooler(floors,side,is_door),name,col,world,ang)
            cache[key] = o
            o.data['外机数'] = len(floors)-int(is_door)
        else:
            o = dupe(cache[key],name,col)
            o.location = world
            o.rotation_euler.z = ang


def _side_exit(g,x):
    panel(g,'stone',x-1.16,x+1.16,.024,.136,-.925,.931)
    panel(g,SILL,x-1.095,x+1.095,.136,.246,-.619,.622)
    panel(g,RECESS,x-1.289,x+1.289,3.173,3.37,-1.042,1.058)
    panel(g,CORNICE,x-1.311,x+1.311,3.311,3.411,-1.061,1.102)
    g.box('light',x,-.64,3.157,.387,.121,.043)


def _name(col,i,floors):
    from faculty_facade import tie_letters
    cy = Y[i]+5.041
    num_z = floors[1]+1.761
    pins = Geo()
    if i==0:
        for j,ch in enumerate('星海楼'):
            z = num_z+(3-j)*3.60
            ob = label(col,'星海楼 · 西面立字 '+ch,ch,W-.047,cy,z,
                       1.101,1.36,'brass',-pi/2,.065,'kai')
            tie_letters(pins,ob,0.,-.047,z,0.,.065,.009)
    ob = label(col,NAMES[i]+' · 西面楼号',str(i+1),W-.053,cy,num_z,
               .446 if not i else .68,.98,'brass',-pi/2,.066,'bold')
    tie_letters(pins,ob,0.,-.053,num_z,0.,.066,.014)
    _place(pins,NAMES[i]+' · 立字固定脚',col,(W,cy,0.),-pi/2)
    g = Geo()
    ring(g,'brass',(W-.062,cy,num_z),(0,1,0),(0,0,1),.703,.046,56,8)
    for a in (0,pi/2,pi,3*pi/2):
        yy,zz = cy+.703*cos(a),num_z+.703*sin(a)
        g.rod('bronze',(W-.071,yy,zz),(W+.007,yy,zz),.018,8)
    g.finish(NAMES[i]+' · 铜色楼号环',col,(W,cy,num_z))


def _gable(parent,i,west,floors,roof):
    # 西面中央的通层竖窗后退，横向分隔线成对跨过白墙。
    title = NAMES[i] + (' · 西山墙' if west else ' · 东山墙')
    low = RETRACT if (i==3 and not west) else SOUTH
    w = NORTH+low-2*ROOM
    center = w*.5
    g,win,guard = Geo(),Geo(),Geo()
    ay = Y[i]+(NORTH-ROOM if west else -low+ROOM)
    ax = W if west else E
    col = group(parent,title,ax,ay+(-center if west else center))
    loc,ang = (ax,ay,0.),-pi/2 if west else pi/2
    rng = Random(4277 + i*11 + west)
    panel(g,PLINTH,0,w,.003,.25)
    for k,b in enumerate(floors):
        t = floors[k+1] if k+1<len(floors) else roof+1.533
        m = BRICK if not k else PIER
        a,d = center-1.217,center+1.217
        panel(g,m,0,a,b,t)
        if not k and west:
            x = center+5.392
            surround(g,m,d,w,b,t,x,1.92,b,2.785)
            door(win,x,0.,b,1.92,2.785)
            _side_exit(g,x)
        else:
            panel(g,m,d,w,b,t)
        front = .133
        z = b+.389
        surround(g,m,a,d,b,t,center,1.817,z,2.828,front,.187)
        stairs(win,guard,rng,center,front,z,1.817,2.828,ground=not k,gable=True)
        if k:
            for l,r in ((0.,a),(d,w)):
                for dz in (.196,.783):
                    panel(g,'seam',l+.021,r-.019,b+dz,b+dz+.019,-.004,.007)
                x = a-.007 if not l else d+.007
                panel(g,RECESS,x-.015,x+.015,b+.003,t-.003,-.014,.141)
    _place(g,title+' · 白墙分缝与首层',col,loc,ang)
    _place(win,title+' · 通层窗和外启扇',col,loc,ang)
    if west:
        _name(col,i,floors)
    if not west and i==3:
        # 第四排东南少一个开间。转折位置按影像外墙走向连续封口。
        depth = SOUTH-RETRACT
        for k,b in enumerate([.003]+floors[1:]):
            t = floors[k+1] if k+1<len(floors) else roof+1.533
            m = PIER if k else BRICK
            panel(g,m,0,depth,b,t)
            g.box(m,depth-.160,-BAY*.5,(b+t)/2,.318,BAY,t-b)
        _place(g,'四号公寓 · 东南角回折墙',col,(E-BAY,Y[i]-SOUTH+ROOM,0.),pi/2)


def buildings(parent):
    from south_rear_roof import cap
    cache = {}
    for i,(title,cy,count) in enumerate(zip(NAMES,Y,COUNTS)):
        floors = levels(count)
        roof = floors[-1]+3.60
        col = group(parent,title,CX,cy)
        col['层数_影像判读'] = count
        col['南北序号'] = i+1
        col['主屋面_m'] = roof
        col['楼名证据'] = '西山墙近景' if i==0 else '方位顺序暂称'
        _side(col,i,True,floors,roof,cache)
        _side(col,i,False,floors,roof,cache)
        _gable(col,i,True,floors,roof)
        _gable(col,i,False,floors,roof)
        cap(col,i,roof)
