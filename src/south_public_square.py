"""Single flagstaff and floral arrangements photographed in front of the south office building."""
from dc import *
from south_base import group
from south_public_clips import clipped
from south_public_parts import slab
from courtyard_tools import _lathe,_tube,_blade,_yz
from mathutils.geometry import delaunay_2d_cdt

X=.642
Y=-90.498
H=18.984
FLOOR=.008
CHERRY='一中·红岗石'


def _platform(g,col):
    # Three terracotta-colour granite risers on either side, stepped white shoulders.
    slab(g,CHERRY,X-3.261,X+3.261,Y-2.617,Y+1.428,FLOOR,.465)
    slab(g,'一中·广场石',X-3.268,X+3.268,Y-2.638,Y+1.431,.465,.516)
    slab(g,CHERRY,X-1.656,X+1.656,Y+1.428,Y+2.418,FLOOR,.499)
    for side in (-1,1):
        u=X+2.238*side
        for k in range(3):
            a=Y+2.436-.336*k
            h=.169*k
            slab(g,CHERRY,u-.581,u+.581,a-.336,a,FLOOR,h+.146)
            slab(g,'brasschar',u-.567,u+.567,a-.022,a+.005,h+.146,h+.153)
            slab(g,CHERRY,u-.595,u+.595,a-.329,a+.014,h+.153,h+.177)
        # Profiled stone shoulder with a taller square stop at the upper landing.
        x=X+side*3.025
        p=[(-2.612,.516),(-2.612,.906),(1.029,.906),(1.029,1.188),
           (1.313,1.188),(1.313,1.043),(1.449,1.043),(1.449,.908),
           (1.656,.908),(1.752,.835),(1.811,.71),(2.001,.71),(2.124,.57),
           (2.242,.57),(2.316,.473),(2.467,.433),(2.467,FLOOR),
           (1.428,FLOOR),(1.428,.516)]
        _yz(g,'porcelain',x-.205,x+.205,[(Y+d,z) for d,z in p])
        g.base('casing',x,Y+1.169,1.188,.434,.312,.047)
        g.base('cap',x,Y-.728,.906,.418,3.476,.028)
    g.base('porcelain',X,Y-2.402,.516,5.64,.385,.401)
    g.base('cap',X,Y-2.402,.917,5.681,.423,.039)
    for w,d,h,z,m in ((2.392,1.704,.096,.516,'stone'),(2.173,1.514,.272,.612,'porcelain'),
                      (2.23,1.559,.089,.884,'cap'),(1.673,1.153,.145,.973,'porcelain'),
                      (1.798,1.181,.062,1.118,'cap')):
        g.base(m,X,Y,z,w,d,h)
    g.finish('一中旗台  /  双侧三步、白石梯帮与基座',col,(X,Y,0))
    # Tapered stainless shaft, foot flange and looped halyard.
    _lathe(g,'metal',X,Y,[(.266,1.18),(.266,1.231),(.174,1.241),(.161,1.31),
           (.131,1.465),(.127,1.762),(.069,H-.103),(.072,H-.041)],24)
    for i in range(8):
        angle=i*tau/8
        g.cyl('steel',X+.21*cos(angle),Y+.21*sin(angle),1.247,.021,.032,6)
    for z,r in ((1.638,.136),(6.093,.122),(12.714,.102),(H-.309,.078)):
        g.cyl('trim',X,Y,z,r,.037,20)
    g.ball('metal',X,Y,H,.126,n=20,rings=12)
    for z in (1.961,2.132):
        g.rod('steel',(X-.069,Y,z),(X-.221,Y,z),.016,8)
    g.rod('metal',(X-.192,Y,1.849),(X-.192,Y,2.249),.021,8)
    pts=[(X-.21,Y,1.939),(X-.19,Y-.049,2.004),(X-.081,Y-.064,H-.195),
         (X-.084,Y,H-.115),(X-.08,Y+.061,H-.169),(X-.193,Y+.044,2.166),
         (X-.163,Y,2.106)]
    _tube(g,'cream',pts,[.0065]*len(pts),6,True)
    g.finish('一中旗台  /  锥形旗杆、底锚、绳索与系缆',col,(X,Y,0))


def _colours(g,col):
    # CDT puts each star in the actual fabric tessellation. No intersecting decal layers.
    v=[(0.,0.),(30.,0.),(30.,20.),(0.,20.)]
    outlines=[[0,1,2,3]]
    for j,(u,w) in enumerate(((5,5),(10,2),(12,4),(12,7),(10,9))):
        R=1. if j else 3.
        a=atan2(5-w,5-u) if j else -pi/2
        outlines.append(list(range(len(v),len(v)+10)))
        for k in range(10):
            r=R*(.381966011 if k%2 else 1.)
            v.append((u+r*cos(a+pi*k/5),w+r*sin(a+pi*k/5)))
    for j in range(17):
        for i in range(39):
            t,w=i*30/38,j*20/16
            if (t,w) in v[:4] or any(math.hypot(t-s,w-z)<.18 for s,z in v[4:54]):continue
            v.append((t,w))
    xy,lines,tri,_,__,regions=delaunay_2d_cdt(v,[],outlines,1,.00001,True)
    n=len(xy)
    edge={}
    verts=[]
    def fabric(u,w,side):
        t=u/30
        curl=sin(13.03*t+.091*w)
        return (X-.093-u*.093-.012*t*sin(.339*w),
                Y+.019+.194*t*curl+.064*t*sin(t*7.2-.161*w)+.002*side,
                H-.227-.096*w-.278*t*t+.116*t*curl+.036*t*sin(.64*w))
    for side in (-1,1):
        verts.extend(fabric(u,w,side) for u,w in xy)
    faces=[];mats=[]
    red='一中·旗红'
    yellow='一中·旗黄'
    for face,parts in zip(tri,regions):
        assert len(face)==3 and 0 in parts
        faces.extend((tuple(face),tuple(i+n for i in reversed(face))))
        mats.extend([yellow if len(parts)>1 else red]*2)
        for a,b in zip(face,face[1:]+face[:1]):
            if (b,a) in edge:del edge[(b,a)]
            else:edge[(a,b)]=True
    faces.extend((b,a,a+n,b+n) for a,b in edge)
    mats.extend([red]*len(edge))
    g.mesh(red,verts,faces)
    g.mi[:]=[g.slot(m) for m in mats]
    assert abs(sum(abs((xy[f[1]]-xy[f[0]]).cross(xy[f[2]]-xy[f[0]]))*.5
            for f in tri)-600)<.01
    for off in (.264,1.204,2.111):
        z=H-off
        g.rod('cream',(X-.059,Y,z),(X-.111,Y+.021,z),.021,8)
    g.cyl('cream',X-.098,Y+.016,H-1.188,.017,1.934,9)
    ob=g.finish('一中旗台  /  旗面与双侧嵌色五角星',col,(X,Y,H))
    ob['构造']='按 30 × 20 作图格，大小五星均在布面三角网内。自然下垂状态为静态近似。'

def _pot(g,x,y,z,r):
    _lathe(g,'一中·花盆',x,y,[(.664*r,z),(.916*r,z+1.342*r),
            (r,z+1.36*r),(r,z+1.545*r),(.844*r,z+1.564*r)],8)
    g.cyl('soil',x,y,z+r*1.561,.825*r,.099*r,8)


def _frond(g,x,y,z,a,length,height,rng):
    def path(t):
        return (x+t*length*cos(a),y+t*length*sin(a),
            z+height*(1.74*t-.783*t*t))
    _tube(g,'一中·苏铁叶心',[path(i*.125) for i in range(9)],
          [.013-.009*i/8 for i in range(9)],5)
    for j in range(12):
        for d in (-1,1):
            t=.166+(j+.16*d)*.068
            t0=rng.uniform(.21,.53)
            m='一中·苏铁' if (j+int(a*6))%3 else '一中·苏铁新绿'
            _blade(g,m,path(t),a+d*(.918-.22*t),t0,
                length*(.174+.109*sin(pi*t)-.131*t),.022-.009*t)


def _bloom(g,x,y,z,r,rng,rich=False):
    _pot(g,x,y,z,r)
    p=(x,y,z+r*1.594)
    for j in range(9 if rich else 6):
        angle=2.399*j+rng.uniform(-.129,.274)
        m=('一中·紫叶' if j%5 else '一中·胭脂') if rich else (
             '一中·苏铁叶心' if j%3 else '一中·苏铁新绿')
        h=rng.uniform(.516,1.349)
        _blade(g,m,p,angle,h,r*rng.uniform(1.32,2.29),r*.684)
    if not rich:
        for i in range(3):
            a=rng.uniform(-.38,.38)+i*tau/3
            end=(x+r*.721*cos(a),y+r*.721*sin(a),z+r*rng.uniform(2.914,3.766))
            g.rod('一中·苏铁新绿',p,end,.007,4)
            colour='一中·花心' if i==0 else '一中·胭脂'
            g.ball(colour,*end,.029,.028,.021,n=6,rings=3)
            for k in range(4):
                _blade(g,colour,end,a+k*pi*.5,.176,.045,.035)


def _island(g,col,x,y,index):
    rng=random.Random(47036+index*257)
    r=.639
    for i in range(22):
        a=tau*i/22
        _bloom(g,x+r*cos(a),y+r*sin(a),FLOOR,.087,rng)
    for i in range(14):
        a=tau*i/14+.126
        _bloom(g,x+.444*cos(a),y+.444*sin(a),FLOOR,.097,rng,True)
    _pot(g,x,y,FLOOR,.278)
    # A low collar of burgundy leaves surrounds the crown.
    crown=FLOOR+.444
    for j in range(5):
        for k in range(28):
            a=(k+.45*j+rng.uniform(-.134,.134))*tau/28
            r=.206-.023*j
            p=(x+cos(a)*r,y+sin(a)*r,crown+.0015*j)
            _blade(g,'一中·紫叶',p,a,-.493+.209*j+rng.uniform(-.042,.046),
                   rng.uniform(.217,.309),.101)
    g.cyl('wood',x,y,crown+.063,.108,.175,10,.123)
    for i in range(23):
        a=i*2.399+index*.61
        elevated=i%4==1
        _frond(g,x+.059*cos(a),y+.059*sin(a),crown+.11+.008*(i%5),a,rng.uniform(.198,.334) if elevated else rng.uniform(.331,.581),
              rng.uniform(.353,.451) if elevated else rng.uniform(.181,.298),rng)
    return g.finish('一中旗台  /  苏铁、紫叶与环列小盆花 · '+str(index+1),col,(x,y,0))


def _flowers(g,col):
    rng=random.Random(709451)
    # In the April 2021 reverse view this is a single row, with a clear gap on the axis.
    for i,(x0,x1) in enumerate(((-3.958,3.868),(-10.896,10.703),(-17.785,17.725))):
        ob=_island(g,col,x0,-78.225,i)
        right=dupe(ob,'一中旗台  /  东侧盆花 · '+str(i+1),col,(x1-x0,0,0))
        right.rotation_euler[2]=pi*.267*(i+1)
    for s in (-1,1):
        for x,y,z in ((X+s*.976,Y+1.947,.499),(X+s*4.009,Y-.437,FLOOR)):
            _pot(g,x,y,z,.262)
            g.cyl('wood',x,y,z+.606,.042,.39,8,.026)
            clipped(col,x,y,.919,z+.572,stretch=1.173)
        x=X+s*4.009
        for k in range(25):
            a=k*tau/25
            _bloom(g,x+.605*cos(a),Y-.437+.831*sin(a),FLOOR,.071,rng,k%3!=0)
    # Distribute along the arclength of each ellipse to keep the terracotta rims apart.
    for rx,ry,count,r,rich in ((1.552,.619,26,.064,False),(1.339,.437,21,.066,True)):
        t=np.linspace(0.,pi,512)
        dist=np.r_[0,np.cumsum(np.hypot(rx*np.diff(np.cos(t)),ry*np.diff(np.sin(t))))]
        for a in np.interp(np.linspace(0.,dist[-1],count),dist,t):
            _bloom(g,X+rx*cos(a),Y+2.51+ry*sin(a),FLOOR,r,rng,rich)
    g.finish('一中旗台  /  弧列盆花与四株球灌底座',col,(X,Y,0))


def build(parent):
    c=group(parent,'一中旗台',X,Y)
    g=Geo()
    _platform(g,c)
    _colours(g,c)
    _flowers(g,group(c,'旗台前盆花',X,Y+7.516))
