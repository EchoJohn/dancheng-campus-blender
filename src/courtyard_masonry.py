"""Stonework at the two ponds. All local coordinates are metres on the campus grid."""
from dc import *
from courtyard_tools import _tube, _yz
import random

Y = 218.
C = 4.99
R = 4.655
ABUT = 1.355
DECK = 1.282
MID = .947
GOING = .338
RISE = .151
WING = MID + 8*GOING
WATER = .014
LEVEL = .061
LIMIT = math.acos((ABUT-C)/R)
STONE = '苑·stone'


def _arc(s,r,a,b,n):
    return [(s*(C+r*cos(a+(b-a)*k/n)),Y+r*sin(a+(b-a)*k/n)) for k in range(n+1)]


def pavement(col):
    """Complementary plan profiles leave a real opening instead of piling discs on a plaza."""
    g=Geo()
    for s in (-1,1):
        rim=_arc(s,R,-LIMIT,LIMIT,108)
        outer=[(s*21.90*sin(pi*k/96),Y+21.90*cos(pi*k/96)) for k in range(97)]
        outline=outer+[(0,Y-1.595),(s*ABUT,Y-1.595)]+rim+[(s*ABUT,Y+1.595),(0,Y+1.595)]
        g.slab('苑·court',outline,.001,LEVEL-.001)
    pad=[(-13,180.12),(13,180.12)]+[(x,Y-sqrt(21.88**2-x*x)) for x in (13-26*k/50 for k in range(51))]
    g.slab('苑·court',pad,.001,.038)
    g.finish('后花园  /  方格石坪、双池开口',col,(0,Y,0))
    # The two halves meet only under the arch. There is one visible, horizontal water face.
    pond=[]
    for s in (1,-1):
        pond += _arc(s,R+.007,-s*LIMIT,s*LIMIT,108)
        pond += [(s*ABUT,Y+s*1.606),(-s*ABUT,Y+s*1.606)]
    g.slab('苑·water',pond,.002,WATER-.002)
    o=g.finish('双池  /  桥下贯通的水面',col,(0,Y,0))
    o['水面高程_m']=WATER
    o['池岸高差_m']=LEVEL-WATER
    for s in (-1,1):
        def edge(x):
            return max(WING+.002,sqrt(max(0.,4.96**2-(C-abs(x))**2)))
        # Round-ended pebble lobes with alternating, square, inset stepping stones.
        points=[]
        for i in range(65):
            a=pi*i/64
            points.append((4.28*cos(a),Y+s*(4.98+2.89*sin(a))))
        for i in range(49):
            x=-4.28+i*8.56/48
            points.append((x,Y+s*edge(x)))
        g.slab('苑·pebbles',points,LEVEL-.004,.014)
        for i in range(5):
            for k in range(-5,6):
                if (i+k)%2:continue
                x=k*.744
                y=4.12+i*.772
                if edge(abs(x)+.342)>y-.326 or ((abs(x)+.342)/4.28)**2+((y+.342-4.98)/2.89)**2>1:continue
                g.base('苑·shell',x,Y+s*y,LEVEL+.009,.627,.626,.013)
    g.finish('后花园  /  桥头卵石与跳格方石',col,(0,Y,0),.003)


def _panel(g,x,y0,y1,z0,z1,count):
    """A bevelled through-hole plus two incised rules in each face of the sloping slab."""
    slope=(z1-z0)/(y1-y0)
    step=(y1-y0-.192)/count
    for j in range(count):
        y=y0+.096+(j+.5)*step
        z=z0+(y-y0)*slope+.466
        a=step/2
        out=[(a,.177),(a,.391),(-a,.391),(-a,.177),
             (-a,-.177),(-a,-.391),(a,-.391),(a,-.177)]
        out=[(y+dy,z+dz+dy*slope) for dy,dz in out]
        # The top and bottom rims are horizontal in the photos, including on the stair runs.
        verts=[];faces=[]
        for dx,r in ((-.069,None),(-.069,.199),(-.073,.193),(-.073,.185),(-.051,.168),
                     (.051,.168),(.073,.185),(.073,.193),(.069,.199),(.069,None)):
            if r:
                verts.extend((x+dx,y+r*cos((k+.5)*pi/4),z+r*sin((k+.5)*pi/4)) for k in range(8))
            else:
                verts.extend((x+dx,*yz) for yz in out)
        for i in range(10):
            p=i*8;q=(i+1)%10*8
            for k in range(8):
                n=(k+1)%8
                faces.append((p+k,q+k,q+n,p+n))
        g.mesh(STONE,verts,faces)
    for height,thick,d,trim,m in [(-.004,.19,.268,.016,STONE),(.891,.083,.162,.092,STONE),
                (.130,.014,.146,.103,'苑·tile'),(.159,.011,.148,.103,STONE),
                (.821,.010,.144,.103,'苑·tile'),(.790,.013,.147,.103,STONE)]:
        a=y0+trim;b=y1-trim
        h0=z0+slope*trim+height;h1=z1-slope*trim+height
        _yz(g,m,x-d/2,x+d/2,[(a,h0-thick/2),(b,h1-thick/2),
                               (b,h1+thick/2),(a,h0+thick/2)])


def _post(g,x,y,z):
    # Slightly tapered, chamfered square capital with a waisted neck and lowered panels.
    profile=[(.112,-.055),(.112,.903),(.111,.922),(.092,.948),(.087,.979),(.094,1.004),
             (.118,1.025),(.119,1.172),(.113,1.190),(.101,1.196)]
    vert=[]
    for r,h in profile:
        d=r-.012
        vert += [(x+u,y+v,z+h) for u,v in [(r,d),(d,r),(-d,r),(-r,d),(-r,-d),(-d,-r),(d,-r),(r,-d)]]
    faces=[tuple(reversed(range(8))),tuple(range(len(vert)-8,len(vert)))]
    for j in range(len(profile)-1):
        for i in range(8):
            a=8*j+i;b=8*j+(i+1)%8
            faces.append((a,b,b+8,a+8))
    g.mesh(STONE,vert,faces)
    for s in (-1,1):
        g.base('苑·tile',x+s*.112,y,z+.167,.002,.135,.671)
        g.base(STONE,x+s*.113,y,z+.171,.003,.126,.663)


def _endstone(g,x,y,d):
    # Carved cloud termination. The two incised spirals follow the lobes of the profile.
    p=[(0,.104),(.896,.104)]
    for u,h,r,a0,a1 in ((.782,.196,.145,-.67,2.12),(.548,.377,.125,-.73,.59),
                        (.408,.595,.224,-.58,1.98),(.018,.591,.362,.69,1.608)):
        for i in range(13):
            a=a0+(a1-a0)*i/12
            p.append((u+r*cos(a),h+r*sin(a)))
    p.append((0,.951))
    _yz(g,STONE,x-.083,x+.083,[(y+d*u,z+.058) for u,z in p])
    g.base(STONE,x,y+d*.448,.064,.236,.984,.105)
    for s in (-1,1):
        for u,h,r in ((.408,.595,.177),(.782,.196,.083)):
            am=1.18 if r>.12 else .55
            path=[]
            for i in range(32):
                t=i/31.;a=am+2.35*tau*t;rw=r*(1-.934*t)
                path.append((x+s*.0825,y+d*(u+rw*cos(a)),h+.058+rw*sin(a)))
            _tube(g,'苑·tile',path,[.0048]*len(path),5)


def _plaques(g,col,x,s,h):
    """The stone lozenges are read from the right. This holds on both faces of a rail."""
    spacing=(MID*2-.192)/3
    for i in range(3):
        v=Y+s*(1-i)*spacing
        _yz(g,'苑·墨石',x-.033,x+.033,[(v+.173*cos((k+.5)*pi/4),h+.466+.173*sin((k+.5)*pi/4)) for k in range(8)])
        for face in (-1,1):
            k=i if s==face else 2-i
            letter='状元桥'[k]
            label(col,'状元桥  /  '+letter,letter,x+face*.034,v,h+.466,
                  .191,.206,'brass',face*pi/2,.008,'kai')
    for i in (-1,0,1):
        w=.426 if i==0 else .486
        g.box('苑·墨石' if not i else '苑·tile',x+s*.139,Y+i*.571,h-.004,.025,w,.165)
        if i:
            g.box('苑·shell',x+s*.152,Y+i*.571,h-.004,.006,w-.026,.139)
    # Only the west face of the dark lower plaque is legible in st1_003_o.
    if s==-1:
        for i,c in enumerate('雨花池'):
            ob=label(col,'状元桥  /  池额 · '+c,c,x+s*.152,Y+s*(1-i)*.126,h-.003,
                     .105,.106,'brass',s*pi/2,.006)
            ob['判读']='西侧近照 st1_003_o，向东看从右读。边牌文字模糊，未填。'


def _arch(g):
    # Nine risers, with a functioning cutout through the abutments.
    half=[(Y-WING,.012),(Y-WING,.191)]
    for k in range(8):
        v=Y-WING+(k+1)*GOING
        half.extend([(v,.191+k*RISE),(v,.191+(k+1)*RISE)])
    arch=[(Y+1.656*cos(k*pi/36),.011+1.135*sin(k*pi/36)) for k in range(37)]
    _yz(g,'苑·缝灰',-ABUT-.005,ABUT+.005,half+[(2*Y-u,z) for u,z in reversed(half)]+arch)
    g.base('苑·shell',0,Y,1.396,2.704,2*MID,.053)
    for d in (-1,1):
        for k in range(8):
            v=Y+d*(WING-(k+.5)*GOING); z=.188+RISE*k
            g.base('苑·shell',0,v+d*.011,z,2.702,GOING+.022,.053)
            for u in (.093,.126):
                g.box('苑·tile',0,v+d*u,z+.049,2.334,.011,.010)
        # Stones of the two visible spandrels. The joints stop against the arch ring.
        x0,x1=sorted((d*1.353,d*1.374))
        for k in range(7):
            za=.015+.193*k;zb=za+.188
            def bounds(z):
                return (1.775*sqrt(max(0.,1-((z-.011)/1.25)**2)),
                        min(WING-.004,MID+(1.342-z)*GOING/RISE))
            a0,b0=bounds(za);a1,b1=bounds(zb)
            for sign in (-1,1):
                count=3 if k<4 else 2
                for j in range(count):
                    quad=[]
                    for a,b,z,h in ((a0,b0,za,0),(a0,b0,za,1),(a1,b1,zb,1),(a1,b1,zb,0)):
                        r=a+(b-a)*(j+h)/count
                        if j+h not in (0,count):r+=(.091 if k%2 else -.082)+(.002 if not h else -.002)
                        quad.append((Y+sign*r,z))
                    _yz(g,'苑·travertine',x0,x1,quad)
        # Full-depth arch liner and projecting voussoirs.
        for k in range(18):
            a=k*pi/18+.0013;b=(k+1)*pi/18-.0013
            ring=[(Y+r*cos(t),.011+h*sin(t)) for r,h,t in
                  [(1.62,1.102,a),(1.791,1.273,a),(1.791,1.273,b),(1.62,1.102,b)]]
            _yz(g,'苑·shell',*sorted((d*1.344,d*1.405)),ring)
    for k in range(18):
        a=k*pi/18;b=(k+1)*pi/18
        _yz(g,'苑·tile',-1.347,1.347,[(Y+r*cos(t),.011+h*sin(t)) for r,h,t in
               [(1.626,1.108,a),(1.66,1.142,a),(1.66,1.142,b),(1.626,1.108,b)]])


def bridge(col):
    g=Geo()
    _arch(g)
    g.finish('状元桥  /  砌石桥台、券石、拱腹与踏步',col,(0,Y,0),.0035)
    for s in (-1,1):
        x=DECK*s
        pts=[(Y-WING,.196),(Y-(WING+MID)*.5,.800),(Y-MID,1.404),(Y+MID,1.404),
             (Y+(WING+MID)*.5,.800),(Y+WING,.196)]
        for k,((v1,h1),(v2,h2)) in enumerate(zip(pts,pts[1:])):
            _panel(g,x,v1,v2,h1,h2,3 if k==2 else 2)
        for v,h in pts:_post(g,x,v,h)
        for d in (-1,1):_endstone(g,x,Y+d*WING,d)
        side='西' if s<0 else '东'
        g.finish('状元桥  /  '+side+'栏 · 八角孔、束腰望柱与抱鼓石',col,(x,Y,0))
        _plaques(g,col,x,s,1.404)
        o=g.finish('状元桥  /  '+side+'栏 · 八角墨石与池额',col,(x,Y,0))
        o['文向']='状元桥，从右向左读。'


def _ringseat(g,s):
    # Curved cap stones have rolled top arrises and narrow joints. The last stones
    # are scribed against the bridge wall so that the bench never overhangs a stair.
    for k in range(20):
        def ang(r,t):
            limit=math.acos((1.388-C)/r)
            return limit*(t*.1-1.)
        section=[(4.601,.456),(5.067,.456),(5.08,.466),(5.08,.529),
                 (5.072,.547),(5.051,.552),(4.611,.552),(4.596,.545),(4.59,.532),(4.59,.467)]
        if s<0:section.reverse()
        verts=[];faces=[]
        n=len(section)
        for j in range(9):
            for r,h in section:
                a=ang(r,k+.003+(j/8)*.994)
                verts.append((s*(C+r*cos(a)),Y+r*sin(a),h))
            if j:
                for i in range(n):
                    v=(j-1)*n+i;w=(j-1)*n+(i+1)%n
                    faces.append((v,v+n,w+n,w))
        faces.extend([tuple(range(n)),tuple(reversed(range(n*8,n*9)))])
        g.mesh('苑·travertine',verts,faces)
        c=ang(4.83,k+.5)
        g.base('苑·tile',s*(C+4.841*cos(c)),Y+4.841*sin(c),LEVEL,.364,.314,.395,s*c)
        # Dark strip at water level and the slightly projecting slab above it.
        a=-LIMIT+2*LIMIT/20*k;b=a+2*LIMIT/20
        g.slab('苑·青苔水线',_arc(s,R-.034,a,b,8)+_arc(s,R+.011,b,a,8),.004,.048)
        g.slab('苑·granite',_arc(s,R-.044,a+.0006,b-.0006,8)+
               _arc(s,4.902,b-.0006,a+.0006,8),.051,.022)


def _lotus_bowl(g,x):
    # Turned stone basin with an empty dished lip. Height relief in the petals is carried
    # by the section itself, so the scallops also read on the silhouette from water level.
    section=[(.306,.004,0),(.359,.046,.014),(.362,.126,.021),(.351,.189,.018),(.336,.229,.006),
             (.309,.257,.002),(.263,.317,.003),(.224,.399,.002),(.220,.448,0),(.249,.476,.001),
             (.282,.481,0),(.291,.506,0),(.274,.522,0),(.335,.531,.004),(.407,.565,.012),
             (.515,.599,.021),(.644,.674,.028),(.702,.731,.012),(.722,.749,0),(.844,.802,0),
             (.891,.825,0),(.962,.838,0),(.981,.853,0),(.983,.883,0),(.969,.912,0),
             (.928,.931,0),(.858,.932,0),(.839,.922,0),(.822,.894,0),(.737,.865,0),(.491,.85,0)]
    n=96
    verts=[];faces=[]
    for i,(r,z,lobe) in enumerate(section):
        for k in range(n):
            t=k*tau/n;rad=r+lobe*cos(t*16)
            verts.append((x+rad*cos(t),Y+rad*sin(t),z))
            if i:
                a=(i-1)*n+k;b=(i-1)*n+(k+1)%n
                faces.append((a,b,b+n,a+n))
    g.sm.extend(range(len(g.f),len(g.f)+len(faces)))
    faces.extend([tuple(reversed(range(n))),tuple(range((len(section)-1)*n,len(section)*n))])
    g.mesh('苑·travertine',verts,faces)
    g.cyl('苑·water',x,Y,.881,.792,.016,64)
    g.cyl('bronze',x,Y,.891,.026,.082,12)
    for j in range(16):
        t=j*tau/16
        for path in [
              [(-.175,.334,.028),(-.159,.343,.129),(-.128,.352,.181),(-.076,.354,.209),
               (0,.356,.222),(.076,.354,.209),(.128,.352,.181),(.159,.343,.129),(.175,.334,.028)],
              [(-.164,.667,.703),(-.130,.544,.622),(-.094,.469,.577),(-.055,.408,.563),
               (0,.381,.547),(.055,.408,.563),(.094,.469,.577),(.130,.544,.622),(.164,.667,.703)]]:
            points=[(x+cos(t+a)*r,Y+sin(t+a)*r,z) for a,r,z in path]
            _tube(g,'苑·shell',points,[.009]*len(path),6)


def _pads(col,s,seed):
    rng=random.Random(seed)
    x=s*C
    g=Geo()
    centers=[]
    for a,r in [(-2.13,3.8),(-1.02,3.55),(-.43,3.72),(.63,3.93),
                (1.14,3.22),(2.31,3.31),(-2.69,3.27)]:
        for j in range(40):
            t=rng.gauss(a,.186);rr=rng.gauss(r,.51)
            w=rng.uniform(.068,.175)
            u=x+s*rr*cos(t);v=Y+rr*sin(t)
            if rr>R-.15-w or rr<1.25 or abs(u)<ABUT+.083+w:continue
            if any((ax-u)**2+(ay-v)**2<(.86*(w+ar))**2 for ax,ay,ar in centers):continue
            h=WATER-rng.uniform(.0007,.0024)
            centers.append((u,v,w))
            _pad(g,rng.choice(['苑·leaf','苑·leaf2','苑·leaf2']),u,v,h,w,rng.uniform(0,tau))
    key='东池' if s==1 else '西池'
    g.finish(key+'  /  缺口圆叶、叶脉与浮叶群',col,(x,Y,0))
    for u,v,w in rng.sample([q for q in centers if q[2]>.127],4):
        _blossom(g,u,v,WATER+.013,rng.uniform(0,tau))
    g.finish(key+'  /  睡莲花冠与花蕊',col,(x,Y,0))


def ponds(col):
    g=Geo()
    for s in (-1,1):
        x=C*s
        name='东池' if s>0 else '西池'
        _ringseat(g,s)
        g.finish(name+'  /  分段弧形坐凳、池岸与水线',col,(x,Y,0))
        _lotus_bowl(g,x)
        g.finish(name+'  /  莲瓣浮雕承露盘',col,(x,Y,0))
        _pads(col,s,8544+s)


def _pad(g,m,x,y,h,w,a):
    """Notched, slightly curled leaf with radial ribs in the upper surface."""
    n=24
    p=[(x,y,h)]
    for j in range(n+1):
        t=a+(tau-.291)*j/n
        r=w*(1+.046*sin(t*7)+.027*cos(t*3))
        p.append((x+r*cos(t),y+r*sin(t),h+.004+.007*sin(4*t+.6*a)))
    k=len(p)
    v=p+[(a0,b,z+.0047) for a0,b,z in p]
    f=[(0,j+1,j) for j in range(1,n+1)]+[(k,k+j,k+j+1) for j in range(1,n+1)]
    f+=[(j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k)]
    g.mesh(m,v,f,True)
    if w>.132:
        for j in (3,7,11,15,19,23):
            g.rod('苑·leaf_rib',(x,y,h+.0045),Vector(v[k]).lerp(Vector(v[k+j]),.76),.0019,4,.00074)

def _blossom(g,x,y,h,a):
    g.rod('苑·leaf2',(x+.002,y-.003,WATER-.003),(x,y,h+.015),.005,6,.008)
    g.cyl('苑·anther',x,y,h+.036,.023,.067,12,.027)
    for row,n in enumerate([10,7,5]):
        for j in range(n):
            t=tau*j/n+a+row*.27+.037*sin(j*4.79+row)
            reach=.092-.03*row+.006*sin(j*2.706+a)
            pitch=.036+.029*row+.011*cos(j*2.954+a)
            root=h+.024+.0029*sin(j*2.698+row)
            u=Vector((cos(t),sin(t),0)); v=Vector((-sin(t),cos(t),0))
            petal=[];fs=[]
            for k in range(7):
                r=k/6
                width=.0015+(.022-.002*row)*sin(pi*.976*r)**.72
                origin=Vector((x,y,root+pitch*r+.012*r*r))+u*(.018-.0037*row+reach*r)
                lift=Vector((0,0,width*(.24+.076*sin(a+j*2.37))))
                petal.extend(tuple(pt) for pt in (origin-v*width+lift,origin-Vector((0,0,.002)),origin+v*width+lift,origin+Vector((0,0,.002))))
                if k:
                    for l in range(4):
                        m=4*(k-1)+l;q=4*(k-1)+(l+1)%4
                        fs.append((m,q,q+4,m+4))
            fs.extend([(3,2,1,0),(24,25,26,27)])
            g.mesh('苑·petal' if row==0 or j%3==0 else '苑·blush',petal,fs,True)
    for j in range(10):
        t=j*tau/10
        g.ball('苑·anther',x+.021*cos(t),y+.021*sin(t),h+.073,.004,.004,.011,n=6,rings=4)
