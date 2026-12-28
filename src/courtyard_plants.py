"""Tiered planted borders, silver-edged stone urns and the bamboo behind the motto."""
from dc import *
from courtyard_tools import _tube, _lathe, _blade
import random


def _leaf(g,m,p,heading,tilt,l,w,droop):
    """A folded, tapered leaf. The tip and root meet the ridgeline."""
    p=Vector(p)
    axis=Vector((cos(heading)*cos(tilt),sin(heading)*cos(tilt),sin(tilt)))
    side=Vector((-sin(heading),cos(heading),0))
    up=axis.cross(side)
    def along(v):return p+l*(v*axis-droop*v*v*up)
    verts=[tuple(p)]
    for t in (.32,.67):
        c=along(t)
        verts.extend(tuple(v) for v in (c+side*w*.48+up*w*.12,c+up*w*.054,
                                        c-side*w*.48+up*w*.12,c-up*w*.078))
    verts.append(tuple(along(1)))
    faces=[]
    for i in range(4):
        a=i+1;b=(i+1)%4+1
        faces.extend([(0,b,a),(a,b,b+4,a+4),(a+4,b+4,9)])
    g.mesh(m,verts,faces)


def _head(g,rng,x,y,z,r,shade):
    """Round marigold head with a scalloped outer whorl and a second crimped crown."""
    verts=[(x,y,z-r*.71)];faces=[]
    n=10
    for k,(rr,h) in enumerate(((.83,-.32),(1.,.23),(.78,.65),(.42,.858))):
        for i in range(n):
            a=tau*i/n+.115*k
            s=r*rr*rng.uniform(.921,1.098)
            verts.append((x+s*cos(a),y+s*sin(a),z+r*(h+.08*(-1)**i)))
    verts.append((x,y,z+r*.967))
    for i in range(n):
        a=i+1;b=(i+1)%n+1
        faces.extend([(0,b,a),(3*n+a,3*n+b,4*n+1)])
        for j in range(3):
            faces.append((a+n*j,b+n*j,b+n*(j+1),a+n*(j+1)))
    g.mesh(shade,verts,faces)


def _flowerpot(g,rng,x,y,z,kind):
    r=rng.uniform(.094,.111)
    _lathe(g,'苑·vermilion',x,y,[(.66*r,z),(.69*r,z+.029),(.921*r,z+.136),
                                (r,z+.141),(r,z+.162),(.889*r,z+.169),(.86*r,z+.149)],9)
    g.cyl('soil',x,y,z+.15,.857*r,.018,9)
    g.rod('苑·青枝',(x,y,z+.142),(x,y,z+.261),.009,6,.005)
    for i in range(18):
        a=i*2.39996
        p=(x+.003*cos(a),y+.003*sin(a),z+.176+i*.0048)
        l=rng.uniform(.096,.158)
        color=rng.choice(('苑·vine','苑·vine2','苑·青枝','苑·vine2'))
        angle=rng.uniform(-.162,.972)
        if i%4:
            _blade(g,color,p,a,angle,l,l*.593)
        else:
            _leaf(g,color,p,a,angle,l,l*.68,.437)
    for i in range(3):
        a=i*tau/3+rng.uniform(-.67,.67)
        u=x+.062*cos(a);v=y+.062*sin(a)
        top=z+rng.uniform(.271,.361)+(.044 if kind==1 else -.036 if kind==2 else .007)
        g.rod('苑·青枝',(x,y,z+.157),(u,v,top),.005,5,.003)
        if kind==1:
            for j in range(6):
                h=top-.076+.015*j
                k=(h-z-.157)/(top-z-.157)
                _blade(g,'苑·朱穗' if j%3 else 'signred',(x+k*(u-x),y+k*(v-y),h),
                       a+j*2.13,rng.uniform(.413,1.22),.054-j*.003,.025)
        elif kind==2:
            for j in range(5):
                slope=.465+.187*cos(j*2.34+a)
                q=a+j*tau/5
                root=(u+.004*cos(q),v+.004*sin(q),top+.001)
                _leaf(g,'苑·粉瓣' if i else '苑·petal',root,q,slope,.039,.031,-.112)
            g.cyl('苑·anther',u,v,top+.008,.010,.016,6)
        else:
            _head(g,rng,u,v,top,.030+rng.random()*.015,
                '苑·菊橙' if kind==3 and i==2 else rng.choice(('苑·菊金','苑·anther','苑·菊金')))


def _tier(col,seed):
    # The planting follows the actual semicircular stone edging. Each pot sits on its shelf.
    g=Geo()
    rng=random.Random(seed)
    half=.1015
    def arc(r,s):
        return [(r*sin(s*half*(i/4-1)),-r*cos(s*half*(i/4-1))) for i in range(9)]
    for j,(kind,count) in enumerate(((3,5),(2,5),(1,5),(0,4),(1,4))):
        radius=6.104-j*.259
        z=.295+j*.139
        g.slab('苑·iron',arc(radius+.123,1)+arc(radius-.123,-1),z-.027,.027)
        for a in (-.087,.087):
            foot=.242 if j==0 else .258
            g.base('苑·iron',radius*sin(a),-radius*cos(a),foot,.035,.045,z-.027-foot,a)
        for k in range(count):
            a=-half+2*half*(k+.5)/count
            r=radius+rng.uniform(-.011,.011)
            _flowerpot(g,rng,r*sin(a),-r*cos(a),z,kind)
    return g.finish('校训石前  /  五阶弧架与盆花',col)


def _bamboo(col):
    rng=random.Random(615)
    g=Geo()
    for i in range(11):
        h=rng.uniform(2.405,4.582)
        x=rng.uniform(-.86,.86);y=rng.uniform(-.498,.425)
        lean=rng.uniform(-.338,.211)
        pts=[(x+lean*k/13+.138*(k/13)**2,y+.069*sin(k*.413),h*k/13) for k in range(14)]
        _tube(g,'苑·青枝',pts,[.022-.00129*k for k in range(14)],6)
        for k in range(4,13):
            p=Vector(pts[k])
            a=i*2.324+k*2.382
            g.cyl('苑·vine3',*p,.0211-.00128*k,.018,7)
            q=p+Vector((cos(a)*.34,sin(a)*.34,.182))
            g.rod('苑·青枝',p,q,.006,5,.0026)
            for j in range(9):
                t=.18+.102*j
                w=rng.uniform(.121,.235)
                _leaf(g,rng.choice(('苑·vine2','苑·青枝','苑·vine3')),
                    p.lerp(q,t),a+(.78 if j%2 else -.78),rng.uniform(.051,.947),w,.029,.592)
    proto=g.finish('书页后  /  竹节、枝梢与竹叶',col)
    proto.location=(-1.416,187.282,.267)
    o=dupe(proto,'书页后  /  竹节、枝梢与竹叶',col)
    o.location=(1.172,187.184,.267);o.rotation_euler.z=2.647


def _cycad(col):
    # A pair of low feather-leaved planters flank the old memorial.
    g=Geo()
    _lathe(g,'苑·dark',0,0,[(.193,0),(.214,.046),(.287,.331),(.313,.36),(.302,.41),(.243,.416),(.239,.39)],14)
    g.cyl('soil',0,0,.39,.25,.021,14)
    g.cyl('苑·oak',0,0,.519,.136,.26,12,.083)
    for i in range(16):
        a=i*2.39996;l=.537+.121*sin(i*2.7);stretch=.667+.332*cos(i*1.77)
        path=[(l*cos(a)*k/12,l*sin(a)*k/12,.55+stretch*(.995*k/12-.724*(k/12)**2)) for k in range(13)]
        _tube(g,'苑·vine2',path,[.011-.00067*k for k in range(13)],5)
        for j in range(2,12):
            for s in (-1,1):
                _blade(g,'苑·vine' if i%3 else '苑·vine2',path[j],a+s*1.073,
                       .391-.052*j,.179-.0077*j,.026)
    proto=g.finish('中亭前  /  羽状叶盆栽',col)
    proto.location=(-1.817,234.343,.061)
    cp=dupe(proto,'中亭前  /  羽状叶盆栽',col)
    cp.location=(1.817,234.343,.061);cp.rotation_euler.z=2.017


def flowers(col):
    for k,c in (('菊金','F4C044'),('菊橙','F08126'),('朱穗','A71726'),('粉瓣','D567A7'),
                ('青枝','46743B'),('嫩梢','9C6840')):
        mat('苑·'+k,c,.60,0,.23)
    proto=[]
    for i in range(11):
        if i<2:
            o=_tier(col,9023+i)
            proto.append(o)
        else:o=dupe(proto[i%2],'校训石前  /  五阶弧架与盆花',col)
        o.location=(0,186.42,0)
        o.rotation_euler.z=(i-5)*.203
    # The red-green hedge lies behind the upper tier, just below the last character.
    hedge(col,0,183.627,6.29,1.137,.679,.267,'green')
    hedge(col,0,182.571,4.21,1.029,.553,.267,'green')
    g=Geo();rng=random.Random(591)
    for i in range(369):
        x=rng.uniform(-3.09,3.09);y=rng.uniform(183.084,184.127);z=rng.uniform(.887,.967)
        # The new shoots are a separate edit layer. Keep them rooted in the turf even
        # if the shared, clipped green hedge is hidden in the outliner.
        g.rod('苑·青枝',(x+.083*cos(i*2.39),y+.074*sin(i*2.39),.256),
              (x,y,z+.004),.0056,5,.003)
        for j in range(3):
            _leaf(g,rng.choice(('苑·嫩梢','苑·vine2','苑·嫩梢')),(x,y,z),
                  i*2.39+j*tau/3+rng.uniform(-.317,.317),
                  rng.uniform(.393,1.457),rng.uniform(.087,.141),.059,.34)
    g.finish('校训石前  /  绿篱新梢',col,(0,183.63,0))
    _bamboo(col)
    # The flat memorial bed has a separate, shallower planting pattern.
    for j,kind in enumerate((1,0)):
        z=.061+.084*j
        if j:g.base('苑·iron',0,.247,.061,1.192,.216,.084)
        for k in range(5):_flowerpot(g,rng,(k-2)*.238,j*.247,z,kind)
    proto=g.finish('中亭前  /  红穗与黄菊',col)
    for i in range(5):
        o=proto if i==0 else dupe(proto,'中亭前  /  红穗与黄菊',col)
        o.location=((i-2)*1.192,233.19,0)
    _cycad(col)
