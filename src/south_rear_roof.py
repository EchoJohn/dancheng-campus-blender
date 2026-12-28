"""南院宿舍平屋面。上屋面口两边各一，中部一个。南末排东南角退进。"""
from dc import Geo
from north_parts import bevel_box
from south_base import group
from south_rear_dorm import W,CX,E,Y,NORTH,SOUTH,TOWERS,NAMES,BAY,RETRACT,ROOM
from south_rear_lib import PIER, SASH, BLUE, PVC, EAVE, FLAT, TILE, CORNICE
from south_rear_windows import panel, surround


def _deck(g,i,roof):
    cy = Y[i]
    x0,x1 = W+ROOM,E-ROOM
    b,t = cy-SOUTH+ROOM,cy+NORTH-ROOM
    if i!=3:
        plan = [(x0,b),(x1,b),(x1,t),(x0,t)]
    else:
        h = cy-RETRACT+ROOM
        plan = [(x0,b),(x1-BAY,b),(x1-BAY,h),(x1,h),(x1,t),(x0,t)]
    # 实心暗背衬停在外墙背面，模型不推测平面房间分隔。
    g.slab('glass3',plan,.018,roof-.224)
    g.slab('concrete',plan,roof-.206,.206)
    g.slab(FLAT,plan,roof,.021)
    for s in (-1,1):
        g.box('seam',CX+s*(BAY/2+.119),(b+t)*.5,roof+.058,.154,t-b,.074)
        g.box(CORNICE,CX+s*(BAY/2+.119),(b+t)*.5,roof+.111,.12,t-b-.026,.039)
    for j in range(17):
        y = b+1.045*(j+1)
        last = x1-BAY if i==3 and y<cy-RETRACT+ROOM else x1
        g.box('seam',(x0+last)*.5,y,roof+.0225,last-x0-.014,.021,.003)


def _edges(g,i,roof):
    cy = Y[i]
    z = roof+1.533
    def straight(xa,xb,y):
        x = (xa+xb)*.5
        g.box(CORNICE,x,y,z+.053,xb-xa,.456,.106)
        g.box(EAVE,x,y,z+.112,xb-xa+.011,.469,.027)
    def turn(x,a,b):
        g.box(CORNICE,x,(a+b)/2,z+.053,.457,b-a-.015,.106)
        g.box(EAVE,x,(a+b)/2,z+.112,.47,b-a-.007,.027)
    left,right = W-.076,E+.076
    n,s = cy+NORTH-.16,cy-SOUTH+.16
    for a,b in ((left,W+BAY*3),(W+BAY*4,W+BAY*11),
                (W+BAY*12,W+BAY*19),(W+BAY*20,right)):
        straight(a,b,n)
    straight(left,right-(BAY if i==3 else 0),s)
    turn(W+.159,s+.235,n-.235)
    if i==3:
        y = cy-RETRACT+.16
        straight(E-BAY-.076,right,y)
        turn(E-BAY-.159,s+.235,y-.235)
        turn(E-.159,y+.235,n-.235)
    else:
        turn(E-.159,s+.235,n-.235)


def _hatch(g,i,j,roof):
    # 入口正对南侧屋面，短门头保留上亮窗。两个外侧顶间与楼梯窗上下相接。
    x = W+BAY*(j+.5)
    b = Y[i]+.724
    t = Y[i]+NORTH+(.539 if j!=11 else .031)
    h = roof+3.093
    mat = PIER
    l,r = x-BAY/2,x+BAY/2
    surround(g,mat,l,r,roof+.013,h,x,1.092,roof+.148,2.311,b,.267)
    panel(g,'stone',x-.682,x+.682,roof+.021,roof+.149,b-.346,.356)
    panel(g,BLUE,x-.495,x+.495,roof+.155,roof+2.118,b+.089,.064)
    for s in (-1,1):
        panel(g,SASH,x+.519*s-.025,x+.519*s+.025,roof+.153,roof+2.46,b+.067,.092)
        g.box(SASH,x,b+.113,roof+2.281+s*.153,1.004,.086,.042)
    g.box('glass',x,b+.123,roof+2.28,1.005,.021,.262)
    g.rod('metal',(x+.356,b+.049,roof+1.084),(x+.356,b+.099,roof+1.084),.024,10)
    g.rod('metal',(x+.258,b+.049,roof+1.084),(x+.372,b+.049,roof+1.084),.012,10)
    panel(g,CORNICE,x-.746,x+.746,roof+2.62,roof+2.708,b-.369,.387)
    panel(g,mat,l,r,roof+.013,h,b+.267,Y[i]+NORTH-ROOM-b-.263)
    if j==11:
        y = Y[i]+NORTH-ROOM
        surround(g,mat,l,r,roof+.009,h,x,1.621,roof+.525,1.889,y,ROOM+.031)
        panel(g,'glass',x-.807,x+.807,roof+.525,roof+2.414,y+.124,.018)
        for k in (-1,0,1):
            g.box(SASH,x+k*.779,y+.154,roof+1.47,.052,.081,1.884)
            g.box(SASH,x,y+.146,roof+1.47+k*.911,1.516,.067,.047)
    cy = (b+t)*.5
    g.box(CORNICE,x,cy,h+.061,BAY+.247,t-b+.241,.122)
    g.box(EAVE,x,cy,h+.132,BAY+.26,t-b+.256,.052)
    cap = FLAT if i==0 and j==11 else TILE
    g.box(cap,x,cy,h+.166,BAY+.015,t-b+.005,.018)
    for k in (-1,1):
        g.box(CORNICE,x+k*(BAY+.099)*.5,cy,h+.194,.087,t-b+.153,.081)
        g.box(CORNICE,x,cy+k*(t-b+.085)*.5,h+.195,BAY+.008,.071,.083)


def _vents(g,i,roof):
    cy = Y[i]
    for j in range(1,23,2):
        x = W+BAY*j
        y = cy-SOUTH+1.398
        if j==11:
            x += .384
        bevel_box(g,'seam',x,y,roof+.078,.465,.456,.123,.014)
        g.cyl('steel',x,y,roof+.191,.149,.167,12,.10)
        g.cyl(PVC,x,y,roof+.518,.071,.677,12)
        g.cyl('metal',x,y,roof+.861,.091,.103,12)
        g.cyl('black',x,y,roof+.913,.064,.008,12)
        for side in (-1,1):
            g.cyl(PVC,x+side*.065,y,roof+.939,.01,.138,7)
        g.cyl(PVC,x,y,roof+1.023,.153,.048,16,.083)
    for j in (1,6,9,14,17,21):
        x = W+BAY*j+.87
        y = cy+NORTH-.542
        g.box('steel',x,y,roof+.048,.336,.354,.052)
        for k in range(5):
            g.box('metal',x+(k-2)*.052,y,roof+.079,.022,.343,.019)


def cap(parent,i,roof):
    col = group(parent,NAMES[i]+' · 屋面',CX,Y[i],roof)
    g = Geo()
    _deck(g,i,roof)
    g.finish(NAMES[i]+' · 主体、楼板与防水层',col,(CX,Y[i],0.))
    _edges(g,i,roof)
    _vents(g,i,roof)
    g.finish(NAMES[i]+' · 女儿墙压顶与通气帽',col,(CX,Y[i],roof))
    for j,name in zip(TOWERS,('西','中','东')):
        _hatch(g,i,j,roof)
        g.finish(NAMES[i]+' · '+name+'段屋顶间',col,(W+BAY*(j+.5),Y[i]+5.31,roof))
