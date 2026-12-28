"""Interlocking ceramic roofing and the repeated stone garden pavilions."""
from dc import *
from courtyard_tools import _lathe

EAVE=2.893
EAVE_Z=3.565
PITCH=.508
COURSES=15


def _tile_course(g,rot,j):
    """A closed, wavy shingle course. Its upper edge disappears under the next lip.

    The tile pitch is independent of the course width. Only the two tiles meeting
    a hip are tapered and clipped on the diagonal.
    """
    step=EAVE/COURSES
    start=EAVE-j*step
    end=max(.018,start-step-.012)
    samples=(COURSES-j)*16+1
    verts=[];faces=[]
    for thickness in (0.,-.026):
        for row,extent in enumerate((start,end)):
            for sample in range(samples):
                low=start*(-1+2*sample/(samples-1))
                x=low
                if row:
                    bound=max(0,end-.54*step)
                    if abs(low)>bound:
                        x=math.copysign(bound+(abs(low)-bound)*(end-bound)/(start-bound),low)
                a=tau*x/step
                shape=.022*cos(a)+.0055*cos(2*a)
                z=EAVE_Z+PITCH*(EAVE-extent)+shape+(.036 if not row else .004)+thickness
                verts.append(rot(x,-extent,z))
    n=samples
    for k in range(n-1):
        faces.extend([(k,k+1,k+n+1,k+n),(k+3*n,k+3*n+1,k+2*n+1,k+2*n)])
    g.sm.extend(range(len(g.f),len(g.f)+len(faces),2))
    edge=list(range(n))+list(reversed(range(n,2*n)))
    for a,b in zip(edge,edge[1:]+edge[:1]):
        faces.append((a,a+2*n,b+2*n,b))
    first=len(g.f)
    g.mesh('苑·roof',verts,faces)
    # The rounded arris at the end of a fired tile is lighter than the pan.
    slot=g.slot('苑·tilecap')
    for i in range(n-1):
        g.mi[first+2*(n-1)+i]=slot


def _hip(g,rot):
    bottom=Vector(rot(-EAVE-.046,-EAVE-.046,EAVE_Z+.023))
    top=Vector((0,0,EAVE_Z+EAVE*PITCH+.05))
    direction=(top-bottom).normalized()
    width=Vector(rot(1,-1,0)).normalized()
    up=width.cross(direction).normalized()
    # Tapered circular bonnets over the actual diagonal meeting line.
    for j in range(COURSES):
        a=bottom.lerp(top,j/COURSES)
        b=bottom.lerp(top,(j+1)/COURSES)+.028*direction
        ring=[(r*cos(t),r*sin(t)) for r,k0,k1 in ((.124,0,10),(.094,10,0))
              for t in (pi*(k0+(k1-k0)*k/10)/10 for k in range(11))]
        v=[tuple(p+scale*(u*width+h*up)) for p,scale in ((a,1.),(b,.855)) for u,h in ring]
        n=len(ring)
        f=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
        for i in range(n):
            k=(i+1)%n
            f.append((i,i+n,k+n,k))
        g.sm.extend(range(len(g.f)+2,len(g.f)+2+n))
        g.mesh('苑·tilecap',v,f)
    g.rod('苑·roof',bottom-direction*.013,bottom+direction*.036,.099,16,.094)
    g.rod('苑·tilecap',bottom-direction*.021,bottom-direction*.011,.066,16,.081)


def _roof(g):
    # A recessed backing keeps the interrupted line of the eaves legible from below.
    r=EAVE-.041
    base=[(-r,-r),(r,-r),(r,r),(-r,r)]
    deck=EAVE_Z+(EAVE-r)*PITCH-.032
    verts=[(u,v,z) for z in (3.508,deck) for u,v in base]+[(0,0,EAVE_Z+EAVE*PITCH-.032)]
    faces=[(3,2,1,0)]
    for i in range(4):
        k=(i+1)%4
        faces.extend([(i,k,k+4,i+4),(i+4,k+4,8)])
    g.mesh('苑·vermilion',verts,faces)
    for i in range(4):
        co=cos(i*pi/2);si=sin(i*pi/2)
        def rot(x,y,z):
            return (co*x-si*y,si*x+co*y,z)
        for j in range(COURSES):_tile_course(g,rot,j)
        _hip(g,rot)
    # The photographed apex is a low, faceted ceramic cap on a neck.
    z=EAVE_Z+EAVE*PITCH
    g.cyl('苑·roof',0,0,z+.025,.178,.124,8,.165)
    g.cyl('苑·tilecap',0,0,z+.148,.14,.167,8,.232)
    g.cyl('苑·roof',0,0,z+.244,.241,.046,8,.228)
    g.cyl('苑·tilecap',0,0,z+.313,.226,.094,8,.039)


def _frame(g):
    g.base('苑·granite',0,0,.007,5.20,5.20,.086)
    g.base('苑·shell',0,0,.093,5.075,5.075,.052)
    for i in (-1,1):
        for j in (-1,1):
            x=i*1.78;y=j*1.78
            _lathe(g,'苑·tile',x,y,[(.198,.145),(.198,.2),(.178,.218),(.164,.261)],20)
            g.cyl('cream',x,y,1.677,.159,2.846,24,.151)
            _lathe(g,'cream',x,y,[(.151,3.014),(.161,3.022),(.171,3.076),(.221,3.134),
                                    (.242,3.163),(.243,3.219)],20)
            g.base('ivory',x,y,3.216,.434,.434,.071)
    for i in (-1,1):
        g.base('ivory',0,i*1.787,3.146,3.888,.296,.189)
        g.base('ivory',i*1.787,0,3.146,.296,3.276,.189)
        g.base('cream',0,i*2.635,3.247,5.503,.211,.213)
        g.base('cream',i*2.635,0,3.247,.211,5.053,.213)
        g.base('苑·tile',0,i*2.749,3.478,5.536,.046,.028)
        g.base('苑·tile',i*2.749,0,3.478,.046,5.451,.028)
    g.base('ivory',0,0,3.302,5.469,5.469,.139)
    g.base('cream',0,0,3.429,5.652,5.652,.080)
    g.base('苑·vermilion',0,0,3.505,5.718,5.718,.031)
    # Keep the dark plaque, but allow no invented inscription.
    g.base('苑·墨石',0,-2.837,3.308,.503,.041,.168)
    for x in (-.224,.224):g.rod('bronze',(x,-2.856,3.392),(x,-2.862,3.392),.008,8)


def _seats(g):
    _lathe(g,'stone',0,0,[(.229,.145),(.234,.19),(.211,.226),(.159,.263),(.143,.716),
              (.198,.76),(.215,.796)],12)
    _lathe(g,'苑·shell',0,0,[(.601,.790),(.652,.807),(.662,.822),(.662,.875),(.646,.892)],32)
    for j in range(4):
        x=cos(j*pi/2)*1.06;y=sin(j*pi/2)*1.06
        _lathe(g,'stone',x,y,[(.194,.145),(.194,.174),(.138,.215),(.136,.427),(.18,.517)],10)
        _lathe(g,'苑·tile',x,y,[(.194,.509),(.231,.527),(.231,.579),(.217,.601)],16)


def pavilions(col):
    for build,title,bevel in ((_frame,'圆柱、梁架、素额与出檐',.002),
                              (_roof,'叠铺波形瓦、四条筒脊与陶顶',0),
                              (_seats,'圆石桌与四凳',0)):
        g=Geo()
        build(g)
        proto=g.finish('中亭  /  '+title,col,bevel=bevel)
        proto.location=(0,240.25,0)
        for s,name in [(-1,'西'),(1,'东')]:
            a=math.radians(68)*s
            o=dupe(proto,name+'亭  /  '+title,col)
            o.location=(22.25*sin(a),218+22.25*cos(a),0)
            o.rotation_euler.z=-a
