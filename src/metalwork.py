"""Rolled-steel sculpture and stone plinth. References are approximate elevations, not shop drawings."""
from construction import *
from craft import sweep,lathe,capbox
def palette():
    m=mat('未来 · 缎光钢带','DDDCD5',.284,.82,.13)
    b=bsdf(m)
    b.inputs['Coat Weight'].default_value=.115
    b.inputs['Coat Roughness'].default_value=.296
    mat('未来 · 磨砂侧边','8F918D',.365,.78,.13)
    mat('未来 · 书口阴线','8F8C81',.39,.65,.09)
    mat('未来 · 装订内页','C7C4B9',.34,.68,.14)
    mat('未来 · 黄铜衬套','B48B4C',.328,.72,.18)
    mat('旗台 · 编绳','C1BBAF',.72,0,.19)
    mat('旗台 · 衬边','D3BDA0',.75,0,.15)
    mat('旗台 · 压条','BA2921',.62,0,.03)

def book(g,cx,cy,base,w,d,h,a,reverse):
    f=Wall(g,cx,cy,a);sp=1 if reverse else -1
    for z in (base+.023,base+h-.023):
        f.box('未来 · 缎光钢带',0,0,z,w,d,.044)
        f.box('未来 · 磨砂侧边',0,-sp*(d*.5-.018),z,w-.058,.047,.024)
    # A rolled, partly embedded spine with inset ends.
    f.rod('future_chrome',(-w*.5+.004,sp*(d*.5-.014),base+h*.5),(w*.5-.004,sp*(d*.5-.014),base+h*.5),.497*h,48)
    for sign in (-1,1):
        e=sign*w*.5
        f.rod('未来 · 磨砂侧边',(e,sp*(d*.5-.014),base+h*.5),(e+sign*.004,sp*(d*.5-.014),base+h*.5),h*.454,32)
    # Slightly concave fore-edge of the bound pages and thin alternating signatures.
    n=18;v=[];fs=[];z0=base+.044;bh=h-.088
    for j in range(n+1):
        t=j/n;recess=sin(pi*t)**.77;du=w*.5-.058-.052*recess;dv=d*.5-.058-.073*recess
        lo,hi=(-d*.5+.044,dv) if sp<0 else (-dv,d*.5-.044)
        v.extend(f.p(u,p,z0+t*bh) for u,p in [(-du,lo),(du,lo),(du,hi),(-du,hi)])
        if j==n:break
        for k in range(4):
            l=j*4+k;m=j*4+(k+1)%4;fs.append((l,m,m+4,l+4))
    fs.extend([(3,2,1,0),tuple(range(n*4,n*4+4))])
    start=len(g.f)
    g.mesh('未来 · 装订内页',v,fs)
    for j in (2,6,11,16):
        g.mi[start+4*j:start+4*j+4]=[g.slot('future_pages')]*4
    for j in range(1,13):
        t=j/13;z=z0+t*bh;recess=sin(pi*t)**.77
        d0=d*.5-.058-.073*recess
        f.box('未来 · 书口阴线',0,-sp*d0,z,w-.281,.006,.0024)
    for s in (-1,1):
        f.box('未来 · 磨砂侧边',s*(w*.5-.05),sp*(d*.5-.011),base+h*.5,.009,.029,h-.037)

def ribbon(g,y,z0):
    # Four-sided swept, tapered steel sash rising from the right edge of the top book.
    n=48;vs=[];fs=[];satin='未来 · 缎光钢带'
    for j in range(n+1):
        t=j/n
        xa=-.411+1.538*t+.026*sin(pi*t);xb=.629+1.015*t+.148*sin(t*pi)
        za=z0+1.304*t;zb=z0+1.401*t-.092*sin(pi*t)
        v=y-1.184+.397*t**2+.028*sin(t*pi)
        vs.extend([(xa,v,za),(xb,v+.057,zb),(xb+.071,v+.438,zb-.191),(xa+.101,v+.404,za-.107)])
        if j==n:break
        for i in range(4):
            a=4*j+i;b=4*j+(i+1)%4
            fs.append((a,b,b+4,a+4))
    fs.extend([(3,2,1,0),tuple(range(n*4,n*4+4))])
    start=len(g.f);g.mesh(satin,vs,fs)
    for j in range(n):
        for k in (0,1,2,3):g.sm.append(start+4*j+k)
        g.mi[start+4*j+1]=g.slot('未来 · 磨砂侧边')
    for k in (0,1):
        sweep(g,'future_steel',[vs[4*j+k] for j in range(n+1)],.0091,7)
    sweep(g,'future_steel',[(1.274,y-.855,z0+1.131),(1.321,y-.918,z0+1.709)],.018,9)
    for i in range(3):
        x=.118+i*.126
        q=9.529-i*.412
        g.rod('future_chrome',(x,y+.326,4.427),(x,y+.326,q),.054-i*.008,16)
        g.ball('未来 · 黄铜衬套',x,y+.326,q,.055-i*.008,n=12,rings=6)
    for z in (6.64,7.673,8.521):
        g.rod('future_steel',(-.013,y+.303,z),(.383,y+.327,z),.0143,8)

def plinth(c,y):
    g=Geo()
    # Bronze locator studs and stainless shadow band under the upper slab.
    for s in (-1,1):
        g.box('未来 · 磨砂侧边',0,y+s*1.692,1.787,5.336,.029,.021)
        g.box('未来 · 磨砂侧边',s*2.667,y,1.785,.029,3.353,.021)
        for j in range(4):
            g.box('steel',s*2.669,y-.987+j*.658,1.018,.008,.006,1.531)
        for z in (.417,1.03):g.box('steel',s*2.669,y,z,.012,3.372,.008)
        for t in (-1,1):
            g.rod('未来 · 黄铜衬套',(s*.535,y-1.797,1.308+t*.412),(s*.535,y-1.813,1.308+t*.412),.0128,10)
            g.rod('brass',(s*.535,y-1.812,1.308+t*.412),(s*.535,y-1.816,1.308+t*.412),.009,8)
    g.finish('未来 · 石材收边及铭牌连接件',c,(0,y,0))

def flag_gear(g,y):
    # Rosette, holding-down plate, hex bolts, rope cleat, pulley and slotted stair nosing.
    lathe(g,'trim',0,y,[(.29,.664),(.287,.685),(.266,.691),(.261,.718),(.226,.751)],28)
    for i in range(8):
        phi=tau*(i+.5)/8
        x,t=.331*cos(phi),y+.331*sin(phi)
        g.cyl('steel',x,t,.673,.033,.012,12)
        g.cyl('trim',x,t,.698,.024,.039,6)
    for z,r in [(1.236,.13),(5.71,.114),(10.35,.095),(15.12,.075),(20.318,.062)]:
        g.cyl('trim',0,y,z,r+.006,.045,24)
    g.box('metal',0,y-.137,1.393,.087,.059,.247)
    sweep(g,'alum',[(0,y-.195,1.27),(0,y-.209,1.332),(0,y-.191,1.393),(0,y-.209,1.451),(0,y-.195,1.514)],.014,9)
    for z in (1.316,1.505):g.rod('metal',(0,y-.135,z),(0,y-.202,z),.019,9)
    for j in range(7):
        g.rod('旗台 · 编绳',(-.055,y-.193,1.327+j*.018),(.05,y-.225,1.364+j*.018),.0069,6)
    g.rod('未来 · 黄铜衬套',(-.047,y-.109,20.287),(.047,y-.109,20.287),.073,14)
    for j in range(4):
        width=4.489-.37*j;depth=3.15-.301*j;z=.145*(j+1)
        for side in (-1,1):
            for k in range(3):
                g.box('gate_dark',0,y+side*(depth/2-.045-k*.023),z+.001,width-.29,.009,.0035)
            g.box('flag_step',0,y+side*(depth/2+.004),z-.012,width-.06,.026,.027)
        for i in range(4):g.box('seam',(i-1.5)*width/5,y,z+.001,.0034,depth-.02,.0031)
    for s in (-1,1):
        for t in (-1,1):
            x=s*2.246;b=y+t*1.396
            g.base('stone',x,b,1.02,.382,.425,.055)
            g.base('flag_step',x,b,.468,.343,.397,.063)
            g.base('metal',x,b,1.068,.338,.384,.016)
            for j in range(3):g.box('seam',x,b,.215+j*.216,.342,.393,.005)
