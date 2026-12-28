"""宿舍开洞窗、格栅和门扇。局部 +Y 指墙体内部，外立面在 y=front。"""
from math import cos, sin
from north_parts import tube
from south_rear_lib import RECESS, BLUE, PLINTH, SILL, SASH, FROST, GLAZE


def panel(g, m, l, r, b, t, front=0., depth=.32):
    if min(r-l,t-b) > .0001:
        g.box(m,(l+r)/2,front+depth/2,(t+b)/2,r-l,depth,t-b)


def surround(g,m,l,r,b,t,x,w,bottom,h,front=0.,depth=.32):
    """门窗四周实体砌体，仅在洞口内落窗料。"""
    a,c = x-w/2,x+w/2
    assert l <= a and c <= r and b <= bottom and bottom+h <= t+.0001, (l,r,b,t,a,c,bottom,h)
    panel(g,m,l,a,b,t,front,depth)
    panel(g,m,c,r,b,t,front,depth)
    panel(g,m,a,c,b,bottom,front,depth)
    panel(g,m,a,c,bottom+h,t,front,depth)


def _frame(g,x,y,z,w,h,bar=.045,d=.054,mat=SASH):
    for s in (-1,1):
        g.box(mat,x+s*(w-bar)/2,y,z,bar,d,h)
        g.box(mat,x,y,z+s*(h-bar)/2,w-2*bar,d,bar)


def _light(g, m, x, y, z, w, h, t=.015):
    if min(w,h) > 0:
        g.box(m,x,y,z,w,t,h)


def _awning(g,x,y,top,w,h,angle,glass):
    """围绕上横轴转动的四根窗料和内嵌玻璃。下端挑出时露出深色窗洞。"""
    c,s = cos(angle),sin(angle)
    def cuboid(m,u,v,center,dx,dy,dz):
        verts = []
        for t in (-1,1):
            for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
                q,r = v+j*dy/2,center+t*dz/2
                verts.append((x+u+i*dx/2, y+q*c+r*s, top-q*s+r*c))
        g.mesh(m,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    a=.032
    cuboid(glass,0,.006,-h/2,w-2*a,.013,h-2*a)
    for sign in (-1,1):
        cuboid(SASH,sign*(w-a)/2,0,-h/2,a,.044,h)
        cuboid(SASH,0,0,-h/2+sign*(h-a)/2,w-2*a,.044,a)
        if angle>.10:
            x0 = x+sign*(w/2-.015)
            g.rod('metal',(x0,y+.044,top-h*.75),
                  (x0,y-h*.58*s,top-h*.58*c),.006,6)


def _lower_guard(g,x,y,b,w,h):
    # 钢丝斜向搭接，四边截在压条后，底层上亮窗不封死。
    for k in (-1,1):
        g.box(SASH,x+k*(w-.017)/2,y,b+h/2,.021,.032,h)
        g.box(SASH,x,y,b+h/2+k*(h-.017)/2,w-.023,.028,.021)
    cols,rows = max(3,round(w/.214)),max(3,round(h/.213))
    dx,dz = (w-.026)/cols,(h-.024)/rows
    for k in (-1,1):
        for j in range(-cols,rows):
            def v(i):
                t=(j+.5+i)*dz
                return (x-w/2+.013+i*dx,y+k*.0046,b+.012+t if k>0 else b+h-.012-t)
            g.rod(SASH,v(max(0.,-j-.5)),v(min(float(cols),rows-j-.5)),.0043,5)


def room(g, guards, rng, x, z, h=2.14, w=1.72, top=False, ground=False, front=0.):
    # 外口和窗扇之间留有 135 mm 进深。红砖门楣略内凹，顶层为素色抹灰。
    j = front+.149
    lintel = .078 if top else .138
    panel(g,RECESS if top else PLINTH, x-w/2,x+w/2,z+h-lintel,z+h,front+.083,.214)
    panel(g,SILL,x-w/2,x+w/2,z,z+.039,front-.027,.236)
    sill = z+.039
    height = h-lintel-.039
    rail = z+.039+height*.699
    _frame(g,x,j,sill+height/2,w-.008,height,.045,.075)
    g.box(SASH,x,j,rail,w-.098,.069,.062)
    _light(g,rng.choice(GLAZE[:3]),x,j+.015,(rail+.031+z+h-lintel-.045)/2,
           w-.098,z+h-lintel-.045-rail-.031)
    low,high = sill+.045,rail-.031
    span = (w-.104)*.5
    offset = rng.choice((0.,0.,0.,0.,.16,.29,.43))
    side = rng.choice((-1,1))
    for k in (-1,1):
        a = x + k*(span*.5-.013)
        delta = offset if side==k else 0.
        center = a-k*delta
        y = j-.021 if k<0 else j+.021
        _frame(g,center,y,(high+low)/2,span+.021,high-low,.032,.034)
        glass = rng.choice(GLAZE if rng.random()<.35 else GLAZE[:3])
        _light(g,glass,center,y+.004,(high+low)/2,span-.043,high-low-.064)
        g.box('metal',center-k*(span/2-.007),y-.022,low+.469,.014,.019,.13)
    g.box(SASH,x,j-.004,low+.005,w-.093,.077,.018)
    if ground:
        _lower_guard(guards,x,front-.019,sill,w-.014,rail-sill+.021)


def narrow(g,rng,x,z,h=1.24,w=.574,front=.078):
    y = front+.108
    _frame(g,x,y,z+h/2,w-.008,h-.008,.033,.061)
    panel(g,SILL,x-w/2,x+w/2,z,z+.027,front-.015,.126)
    angle = rng.choice((0.,0.,.19,.25,.33,.39))
    _awning(g,x,y-.029,z+h-.043,w-.08,h-.084,angle,
            rng.choice((FROST,GLAZE[1],GLAZE[0],GLAZE[2])))


def stairs(g,guards,rng,x,front,b,w,h,ground=False,gable=False):
    y = front+.145
    _frame(g,x,y,b+h/2,w-.006,h-.006,.049,.069)
    panel(g,SILL,x-w/2,x+w/2,b,b+.041,front-.024,.256)
    n = 4 if h>2.40 else 3
    space = h-.104
    for row in range(n):
        low = b+.052+space*row/n
        high = b+.052+space*(row+1)/n
        if row:
            g.box(SASH,x,y,low,w-.104,.072,.053)
        a = low+(.026 if row else .003)
        c = high-(.026 if row!=n-1 else .003)
        operable = row==(n-2 if gable else 0)
        cols = (2 if gable else 3) if operable else (3 if not gable and row==1 else 2)
        inner = w-.104
        for i in range(cols):
            cx = x-inner/2+(i+.5)*inner/cols
            if i:
                g.box(SASH,cx-inner/cols/2,y,(a+c)/2,.047,.062,c-a)
            if operable:
                angle = rng.choice((0.,.30,.51,.69)) if not ground or gable else 0.
                _awning(g,cx,y-.021,c-.002,inner/cols-.044,c-a-.004,
                        angle,rng.choice(GLAZE[:3]))
            else:
                _light(g,rng.choice(GLAZE[:3]),cx,y+.006,(a+c)/2,
                       inner/cols-.039,c-a)
    if ground and not gable:
        _lower_guard(guards,x,front-.015,b+.038,w-.014,h*.67)


def door(g,x,front,z,w,h):
    y = front+.183
    _frame(g,x,y,z+h/2,w-.004,h-.005,.071,.097,FRAME_COLOR)
    beam = z+h-.492
    g.box(FRAME_COLOR,x,y,beam,w-.146,.096,.08)
    _light(g,'glass3',x,y+.009,(beam+.04+z+h-.071)/2,w-.146,.381)
    clear = min(1.72,w-.148)
    if w-clear>.24:
        side = (w-.148-clear)/2
        for k in (-1,1):
            g.box(FRAME_COLOR,x+k*(clear+.064)/2,y,(z+beam)/2,.064,.089,beam-z-.008)
            _light(g,GLAZE[1],x+k*(.5*clear+.5*side+.032),y+.006,
                   (z+beam)/2,side-.064,beam-z-.094)
    for k in (-1,1):
        cx = x+k*clear/4
        base,head = z+.065,beam-.044
        _frame(g,cx,y-.011,(head+base)/2,clear/2-.011,head-base,.058,.055,FRAME_COLOR)
        mid = base+.72
        panel(g,BLUE,cx-clear/4+.06,cx+clear/4-.06,base+.058,mid,y-.036,.041)
        g.box(FRAME_COLOR,cx,y-.014,mid,clear/2-.104,.041,.046)
        _light(g,GLAZE[1],cx,y-.007,(mid+.023+head-.058)/2,
               clear/2-.123,head-.081-mid)
        tube(g,'metal',[(x+.103*k,y-.032,z+1.571),(x+.103*k,y-.106,z+1.565),
                        (x+.103*k,y-.106,z+.851),(x+.103*k,y-.032,z+.848)],.016,8)
        for zz in (z+.85,z+1.569):
            g.rod('metal',(x+.103*k,y-.045,zz),(x+.103*k,y-.011,zz),.026,9)
    panel(g,SILL,x-w/2,x+w/2,z-.042,z+.004,front-.051,.382)


FRAME_COLOR = 'alum'
