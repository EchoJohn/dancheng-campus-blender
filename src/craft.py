"""Small construction pieces. Coordinates are metres. Swept joints share a ring, without overlapping end caps."""
from dc import *

def lathe(g,m,x,y,profile,n=20,closed=False,smooth=True):
    """Ordered (radius, z) profile, bottom to top on the outside. For hollow rings return down the inside."""
    v=[(x+r*cos(tau*j/n),y+r*sin(tau*j/n),z) for r,z in profile for j in range(n)]
    assert min(p[0] for p in profile)>0
    f=[];L=len(profile)
    for i in range(L if closed else L-1):
        k=(i+1)%L
        if smooth and abs(profile[i][1]-profile[k][1])>.00001:g.sm.extend(range(len(g.f)+len(f),len(g.f)+len(f)+n))
        f.extend((n*i+j,n*i+(j+1)%n,n*k+(j+1)%n,n*k+j) for j in range(n))
    if not closed:f.extend((tuple(reversed(range(n))),tuple(range(n*(L-1),n*L))))
    g.mesh(m,v,f)

def sweep(g,m,pts,r,sides=10,cap=True):
    """Parallel-transport round tube through a polyline. Optional material per span."""
    pts=[Vector(q) for q in pts];L=len(pts)
    segs=[(b-a).normalized() for a,b in zip(pts,pts[1:])]
    assert L>1 and all(a.length>.4 for a in segs)
    tangents=[segs[0]]+[(a+b).normalized() for a,b in zip(segs,segs[1:])]+[segs[-1]]
    us=tangents[0].orthogonal().normalized()
    rings=[];f=[]
    for i,p in enumerate(pts):
        t=tangents[i];us=(us-t*us.dot(t)).normalized();vs=t.cross(us)
        rr=r if isinstance(r,(int,float)) else r[i]
        rings.extend(tuple(p+rr*(cos(tau*j/sides)*us+sin(tau*j/sides)*vs)) for j in range(sides))
    for i in range(L-1):
        a=sides*i;b=sides*(i+1)
        f.extend((a+j,a+(j+1)%sides,b+(j+1)%sides,b+j) for j in range(sides))
    if sides>=7:g.sm.extend(range(len(g.f),len(g.f)+len(f)))
    if cap:f.extend((tuple(reversed(range(sides))),tuple(range((L-1)*sides,L*sides))))
    if isinstance(m,(tuple,list)):
        assert len(m)==L-1
        g.mesh(m[0],rings,f)
        start=len(g.f)-len(f)
        for i,key in enumerate(m):
            g.mi[start+i*sides:start+(i+1)*sides]=[g.slot(key)]*sides
        if cap:g.mi[-1]=g.slot(m[-1])
    else:g.mesh(m,rings,f)

def arch(g,m,a,b,z,bottom,r,turn=.098,n=5,sides=10,stripes=0):
    """Bent U tube between points in plan; paint bands follow tube length."""
    dx=b[0]-a[0];dy=b[1]-a[1];length=math.hypot(dx,dy)
    assert length>2*turn and z-bottom>turn
    def p(t,h):return (a[0]+dx*t/length,a[1]+dy*t/length,h)
    q=[p(0,bottom),p(0,(z-turn+bottom)*.5)]
    q.extend(p(turn-turn*cos(pi*j/(2*n)),z-turn+turn*sin(pi*j/(2*n))) for j in range(n+1))
    if stripes:q.extend(p(turn+(length-2*turn)*j/stripes,z) for j in range(1,stripes))
    q.extend(p(length-turn+turn*sin(pi*j/(2*n)),z-turn+turn*cos(pi*j/(2*n))) for j in range(n+1))
    q.extend((p(length,(z-turn+bottom)*.5),p(length,bottom)))
    col=m
    if stripes:
        c,k=m
        col=[c,k]+[c]*n+[k if j%2==0 else c for j in range(stripes)]+[c]*n+[k,c]
    sweep(g,col,q,r,sides)

def roundrect(w,d,r,n=4):
    assert 0<r<min(w,d)*.5
    return [(sx*(w*.5-r)+r*cos((i+j/n)*pi/2),sy*(d*.5-r)+r*sin((i+j/n)*pi/2))
            for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for j in range(n+1)]

def capbox(g,m,x,y,z,w,d,h,r=.015,rot=0,n=3):
    c=cos(rot);s=sin(rot)
    g.slab(m,[(x+p*c-q*s,y+p*s+q*c) for p,q in roundrect(w,d,r,n)],z,h)

def panel(wall,m,u,v,z,width,height,d,r=.025,n=4):
    poly=roundrect(width,height,r,n);k=len(poly)
    verts=[wall.p(u+xx,v+y,z+zz) for y in (-d/2,d/2) for xx,zz in poly]
    faces=[tuple(range(k)),tuple(reversed(range(k,k*2)))]
    faces.extend((j,k+j,k+(j+1)%k,(j+1)%k) for j in range(k))
    wall.g.mesh(m,verts,faces)

def brickpillar(g,x,y,w,d,h,z,body='hwall',cap='fence_blue',globe=True,detail=True):
    """Half-bond stone-faced pier and a separate enamel coping."""
    if detail:
        g.base('seam',x,y,z,w-.018,d-.018,h)
        rows=max(2,round(h/.186));dh=h/rows;t=.031
        for j in range(rows):
            ycuts=2 if j%2 else 1
            for s in (-1,1):
                for i in range(ycuts):
                    du=(w+.008)/ycuts
                    g.base(body,x+du*(i-(ycuts-1)/2),y+s*(d/2-.011),z+j*dh+.004,du-.008,t,dh-.008)
                for i in range(3-ycuts):
                    dv=(d-.051)/(3-ycuts)
                    g.base(body,x+s*(w/2-.011),y+dv*(i-(2-ycuts)/2),z+j*dh+.004,t,dv-.007,dh-.008)
    else:
        g.base(body,x,y,z,w,d,h)
        for j in range(1,12):g.box('seam',x,y,z+j*h/12,w+.008,d+.009,.006)
    g.base('stone',x,y,z-.003,w+.048,d+.052,.131)
    g.base('围栏 · 榫槽',x,y,z+h-.034,w+.049,d+.043,.041)
    g.base(cap,x,y,z+h-.001,w+.105,d+.116,.083)
    g.base(cap,x,y,z+h+.078,w+.081,d+.092,.023)
    if globe:
        lathe(g,'steel',x,y,[(.134,z+h+.1),(.131,z+h+.13),(.08,z+h+.164),(.079,z+h+.199)],12)
        g.ball('围栏 · 乳黄灯罩',x,y,z+h+.331,.163,n=16 if detail else 10,rings=9 if detail else 6)
