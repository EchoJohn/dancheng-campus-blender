"""北校区两座餐厅、后花园与状元桥。平面依照校轴正射影像，以米为单位。

照片索引见《餐厅与庭园》。高度、入口进深、雕塑背面由透视关系估计。
"""
from dc import *
from courtyard_tools import _span, _yz, _tube, _blade
import random
from math import radians, exp


def _materials():
    for k,c,r,m,g in (
        ('tile','BFBBB2',.66,0,.38),('shell','E1D6C2',.66,0,.52),
        ('bronze','514236',.51,.53,.36),('straw','B5A376',.74,0,.27),
        ('vine','284D23',.86,0,.56),('vine2','497826',.84,0,.56),
        ('vine3','699539',.84,0,.64),('leaf','699B4A',.47,0,.34),
        ('leaf2','41663A',.42,0,.26),('petal','DA8B94',.54,0,.18),
        ('roof','AA4736',.71,0,.58),('tilecap','BC5C46',.67,0,.45),
        ('cyan','28555B',.14,.36,.08),('canopy','B0C4BB',.29,.30,.29),
        ('sun','88402F',.69,0,.24),('water','1C514A',.077,.058,.53),
        ('blush','F5CECB',.53,0,.18),('leaf_rib','91AA5C',.46,0,.19),
        ('peach','DFB89F',.74,0,.60),('dark','454B4A',.45,.08,.59),
        ('pebbles','AEA18B',.74,0,.95),('granite','B5B5AB',.68,0,.61),
        ('travertine','CFBC9F',.75,0,.62),('moss','6F8543',.81,0,.63),
        ('roof2','656466',.82,0,.87),('anther','FFC54A',.57,0,.12),
        ('oak','6B593F',.85,0,.6),('stone','E4E2D8',.62,0,.31),
        ('vermilion','963E34',.56,0,.31),
        ('iroko','B76032',.44,0,.32),('acacia','CA753F',.48,0,.40),
        ('iron','282C2D',.41,.54,.27),
        ('墨石','292625',.32,.10,.19),('刻漆','85252A',.47,.05,.23),
        ('缝灰','89847B',.82,0,.38),('青苔水线','605D4A',.72,0,.69),
        ('页边','DBC3B4',.60,0,.37),
    ):
        mat('苑·'+k,c,r,m,g)
    # Granite mosaic selected from the repeating pale and dark squares beside the bridge.
    for k,cell,light,dark,mortar in (
        ('court',.85,'CFCBC2','A6A59E','85857D'),
        ('brick',.24,'A44C3A','984438','986556'),
        ('soft',.50,'BE907A','B78671','916A61'),
    ):
        m=mat('苑·'+k,light,.72)
        nt=m.node_tree
        geo=node(nt,'ShaderNodeNewGeometry',-1050,80)
        brick=node(nt,'ShaderNodeTexBrick',-580,80)
        brick.offset=0 if k!='brick' else .5
        brick.inputs['Scale'].default_value=1.0
        brick.inputs['Brick Width'].default_value=cell
        brick.inputs['Row Height'].default_value=cell if k!='brick' else .083
        brick.inputs['Color1'].default_value=lin(light)
        brick.inputs['Color2'].default_value=lin(dark)
        brick.inputs['Mortar'].default_value=lin(mortar)
        brick.inputs['Mortar Size'].default_value=.004 if k=='brick' else .005
        brick.inputs['Mortar Smooth'].default_value=.055
        v=geo.outputs['Position']
        if k=='brick':
            split=node(nt,'ShaderNodeSeparateXYZ',-930,25)
            combine=node(nt,'ShaderNodeCombineXYZ',-675,25)
            add=node(nt,'ShaderNodeMath',-800,120,operation='ADD')
            nt.links.new(v,split.inputs[0])
            nt.links.new(split.outputs[0],add.inputs[0]);nt.links.new(split.outputs[1],add.inputs[1])
            nt.links.new(add.outputs[0],combine.inputs[0]);nt.links.new(split.outputs[2],combine.inputs[1])
            v=combine.outputs[0]
        if k=='court':
            check=node(nt,'ShaderNodeTexChecker',-830,-280)
            check.inputs['Scale'].default_value=1./cell
            nt.links.new(v,check.inputs['Vector'])
            for c1,c2,sk in [('CFCFC5','B1B0AA','Color1'),('D5D4CB','AAA9A2','Color2')]:
                mix=node(nt,'ShaderNodeMixRGB',-710,-320 if sk=='Color1' else -530)
                mix.inputs[1].default_value=lin(c1);mix.inputs[2].default_value=lin(c2)
                nt.links.new(check.outputs['Fac'],mix.inputs[0])
                nt.links.new(mix.outputs[0],brick.inputs[sk])
        nt.links.new(v,brick.inputs['Vector'])
        nt.links.new(brick.outputs['Color'],bsdf(m).inputs['Base Color'])
        bump=node(nt,'ShaderNodeBump',-260,-65)
        bump.inputs['Strength'].default_value=.30
        bump.inputs['Distance'].default_value=.003
        nt.links.new(brick.outputs['Fac'],bump.inputs['Height'])
        bump.invert=True
        nt.links.new(bump.outputs[0],bsdf(m).inputs['Normal'])
    m=MATS['苑·water']
    nt=m.node_tree
    pos=node(nt,'ShaderNodeNewGeometry',-980,-250)
    noise=node(nt,'ShaderNodeTexNoise',-700,-250)
    noise.inputs['Scale'].default_value=3.8
    noise.inputs['Detail'].default_value=3.8
    noise.inputs['Roughness'].default_value=.47
    bump=node(nt,'ShaderNodeBump',-245,-255)
    bump.inputs['Strength'].default_value=.45
    bump.inputs['Distance'].default_value=.043
    wind=node(nt,'ShaderNodeVectorMath',-876,-506,operation='MULTIPLY')
    wind.inputs[1].default_value=(.67,1.25,1.)
    nt.links.new(pos.outputs['Position'],wind.inputs[0])
    nt.links.new(wind.outputs[0],noise.inputs['Vector'])
    bsdf(m).inputs['IOR'].default_value=1.335
    bsdf(m).inputs['Coat Weight'].default_value=.26
    bsdf(m).inputs['Coat Roughness'].default_value=.097
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],bsdf(m).inputs['Normal'])
    nt.links.new(bump.outputs[0],bsdf(m).inputs['Coat Normal'])
    m=MATS['苑·pebbles']
    nt=m.node_tree
    geo=node(nt,'ShaderNodeNewGeometry',-965,280)
    vor=node(nt,'ShaderNodeTexVoronoi',-760,280)
    vor.voronoi_dimensions='2D'
    vor.feature='DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value=24.3
    nt.links.new(geo.outputs['Position'],vor.inputs['Vector'])
    ramp=node(nt,'ShaderNodeValToRGB',-515,295)
    r=ramp.color_ramp
    r.elements[0].position=.009
    r.elements[0].color=lin('5A5146')
    r.elements[1].position=.112
    r.elements[1].color=lin('BFB5A1')
    nt.links.new(vor.outputs['Distance'],ramp.inputs[0])
    nt.links.new(ramp.outputs[0],bsdf(m).inputs['Base Color'])
    bump=node(nt,'ShaderNodeBump',-221,-75)
    bump.inputs['Strength'].default_value=.48
    bump.inputs['Distance'].default_value=.013
    nt.links.new(vor.outputs['Distance'],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],bsdf(m).inputs['Normal'])




def _hall(parent,side):
    from courtyard_halls import hall
    hall(parent,side)


def _court(col):
    from courtyard_masonry import bridge, ponds, pavement
    pavement(col)
    bridge(col)
    ponds(col)
    _benches(col)


def _benches(col):
    """Cedar-coloured seat slats on paired scroll-ended cast iron sides."""
    g=Geo()
    iron='苑·iron'
    # Six slightly dished seat slats and four inclined back slats.
    for j in range(6):
        y=-.238+.084*j
        z=.424+.308*y*y
        section=[(-.035,-.0165),(.035,-.0165),(.0385,-.012),(.0385,.012),
                 (.034,.0165),(-.034,.0165),(-.0385,.012),(-.0385,-.012)]
        _yz(g,'苑·acacia' if j%3 else '苑·iroko',-.93,.93,
            [(y+v,z+u+.616*y*v) for v,u in section])
        for x in (-.86,.86):g.cyl('bronze',x,y,z+.0165,.0064,.0041,8)
    for j in range(4):
        y=.251+.026*j
        z=.509+j*.106
        p=[(y+.269*dz+dy,z+dz-.269*dy) for dy,dz in
           ((-.012,-.043),(.012,-.043),(.015,-.04),(.015,.04),
            (.012,.043),(-.012,.043),(-.015,.04),(-.015,-.04))]
        _yz(g,'苑·iroko' if j==1 else '苑·acacia',-.93,.93,p)
        for x in (-.86,0.,.86):
            g.rod('bronze',(x,y-.014,z),(x,y-.018,z+.001),.0067,8)
    _tube(g,'trim',[(0,-.158,.387),(0,.139,.389),(0,.234,.437),
                    (0,.282,.518),(0,.37,.863)],[.018]*5,7)
    _yz(g,'trim',-.038,.038,[(.315,.865),(.347,.856),(.351,.869),(.319,.878)])
    for side in (-1,1):
        x=.929*side
        def tube(points,r=.018):
            _tube(g,iron,[(x,y,z) for y,z in points],[r]*len(points),7)
        for j in (-1,1):
            g.base(iron,x,.274*j,0,.082,.10,.026)
            tube([(j*a,b) for a,b in [( .274,.009),(.264,.085),(.214,.162),(.14,.208),(.031,.228),(-.066,.245),(-.144,.279),(-.201,.346),(-.214,.407)]],.026+.0015*j)
        tube([(-.29,.422),(-.232,.411),(-.095,.396),(.103,.396),(.207,.411),(.252,.464),(.284,.574),(.36,.867),(.382,.884)],.024)
        tube([(-.153,.441),(-.207,.451),(-.258,.495),(-.275,.555),(-.253,.618),(-.204,.667),(-.06,.690),(.20,.677),(.261,.646),(.286,.587)],.013)
        for a,b,r in [(-.119,.536,.097),(.064,.48,.059)]:
            coil=[]
            for k in range(23):
                u=k/22
                t=-pi/2-u*1.96*pi
                coil.append((a+r*(1-u*.81)*cos(t),b+r*(1-u*.81)*sin(t)))
            tube(coil,.015)
            g.ball(iron,x,*coil[-1],.019,n=7,rings=4)
        for yy,zz in ((-.286,.427),(.38,.884),(.299,.638)):
            g.ball(iron,x,yy,zz,.031,n=8,rings=4)
    g.box(iron,0,-.151,.390,1.85,.034,.047)
    g.box(iron,0,.162,.392,1.85,.034,.047)
    proto=g.finish('桥畔  /  榉木卷草纹长椅',col)
    i=0
    for s in (-1,1):
        for k,x in enumerate((16.21,21.64,27.23)):
            o=proto if i==0 else dupe(proto,'桥畔  /  榉木卷草纹长椅',col)
            o.location=(s*x,215.884,.061 if x<23 else .064)
            o.rotation_euler.z=pi
            i+=1
        for x in (17.84,26.5):
            o=dupe(proto,'桥畔  /  榉木卷草纹长椅',col)
            o.location=(s*x,219.83,.061 if x<23 else .064)
            o.rotation_euler.z=0
        for y in (215.36,220.32):
            g.base('苑·tile',s*23.74,y,.019,15.14,.173,.336)
            g.base('苑·dark',s*23.74,y,.355,15.19,.232,.052)
        g.base('苑·travertine',s*26.439,217.843,.035,10.06,4.82,.029)
        for k in range(3):
            g.base('苑·granite',s*(21.45+4.7*k),217.843,.063,.166,4.82,.004)
        for y in (215.83,219.86):
            g.base('苑·granite',s*26.439,y,.064,10.06,.296,.002)
        g.base('苑·dark',s*20.958,217.827,.060,.232,.98,.005)
        for k in range(-6,7):
            g.base('苑·tile',s*20.958,217.827+k*.074,.065,.19,.034,.004)
    g.finish('桥畔  /  花坛压顶、嵌条铺装和篦子',col,(0,218,0))



def _leafy(g,rng,point,sizes,colors=('苑·vine','苑·vine2','苑·vine3'),segments=8):
    """Uneven foliage clusters scaled to the arch on which the vines actually rest."""
    start=len(g.v)
    smooth=len(g.sm)
    g.ball(rng.choice(colors[:2]),*point,*(s*.82 for s in sizes),n=segments,rings=4)
    del g.sm[smooth:]
    x,y,z=point
    for j in range(start,len(g.v)):
        a,b,c=g.v[j]
        r=rng.uniform(.87,1.16)
        g.v[j]=(x+(a-x)*r,y+(b-y)*r,z+(c-z)*r)
    small=sizes[0]<.2
    origins=[]
    for i in range(13 if small else 124 if sizes[0]>.55 else 38):
        a=rng.uniform(0,tau)
        t=rng.uniform(-1.29,1.26)
        # Keep new shoots slightly apart, even at the poles of a small clump.
        for retry in range(12):
            dx=.76*sizes[0]*cos(a)*cos(t)
            dy=.76*sizes[1]*sin(a)*cos(t)
            dz=.74*sizes[2]*sin(t)
            if all((u-dx)**2+(v-dy)**2+(w-dz)**2>.011**2 for u,v,w in origins):
                break
            a+=.237
        origins.append((dx,dy,dz))
        l=rng.uniform(.052,.122) if small else rng.uniform(.097,.219)
        # Seat the petiole inside the irregular crown, keeping the blade tips at the photo silhouette.
        root=(x+.676*dx,y+.676*dy,z+.676*dz)
        _blade(g,rng.choice(colors),(x+dx,y+dy,z+dz),a+rng.uniform(-.76,.76),
               t+.137,l,l*rng.uniform(.43,.689),root=root)


def _pavilion(col):
    from courtyard_tiles import pavilions
    pavilions(col)


def _bust(col):
    """Small monument on the central terrace. Identity and inscription are not inferred."""
    g=Geo()
    y=235.04
    x=0
    g.base('苑·dark',0,y,.024,2.98,2.53,.16)
    g.base('苑·vermilion',0,y,.184,2.70,2.23,.143)
    g.base('brick',0,y,.326,1.92,1.61,1.65)
    g.base('苑·shell',0,y-.811,.903,1.32,.041,.893)
    for a in (-.623,.623):
        for h in (.945,1.749):
            g.rod('bronze',(a,y-.830,h),(a,y-.838,h),.011,8)
    bronze='苑·bronze'
    g.base(bronze,0,y,1.976,1.42,.79,.051)
    def loft(rows,n,shape=None):
        verts=[]
        for z,w,r,offset in rows:
            for k in range(n):
                t=tau*k/n
                u,v=w*sin(t),offset-r*cos(t)
                a,b,c=shape(u,v,z,t) if shape else (u,v,z)
                verts.append((a,b+y,c))
        f=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k)
           for j in range(len(rows)-1) for k in range(n)]
        g.sm.extend(range(len(g.f),len(g.f)+len(f)))
        g.mesh(bronze,verts,f+[tuple(reversed(range(n))),tuple((len(rows)-1)*n+k for k in range(n))])
    # Squared jacket shoulders. The sleeves, high collar and metal buttons catch the light.
    loft([(2.01,.609,.302,.015),(2.095,.628,.312,.01),(2.267,.654,.305,.009),
          (2.361,.607,.294,.021),(2.437,.537,.276,.022),(2.463,.425,.252,.022),
          (2.485,.218,.209,.006),(2.501,.163,.154,-.01)],28,
          lambda u,v,z,t:(u*(1+.177*cos(t)**2),v,z))
    loft([(2.462,.165,.167,-.017),(2.508,.163,.166,-.019),(2.561,.148,.154,-.021)],20)
    loft([(2.482,.142,.149,-.02),(2.608,.131,.151,-.022),(2.752,.151,.144,-.018)],18)
    _tube(g,bronze,[(.021,y+v,z) for z,v in [(2.018,-.288),(2.22,-.304),(2.351,-.276),
               (2.408,-.259),(2.462,-.231),(2.50,-.185),(2.548,-.181)]],[.007]*7,6)
    for z,v in [(2.087,-.303),(2.205,-.305),(2.324,-.283),(2.44,-.249),(2.519,-.183)]:
        g.rod(bronze,(0,y+v+.019,z),(0,y+v-.008,z),.016,9)
    for s in (-1,1):
        g.box(bronze,.291*s,y-.273,2.257,.219,.034,.044,s*.179)
        g.ball(bronze,.287*s,y-.292,2.251,.011,.009,.011,6,3)
        _tube(g,bronze,[(s*u,y+v,z) for u,v,z in [(.401,-.24,2.019),(.404,-.253,2.18),(.422,-.216,2.35),(.416,-.156,2.432)]],[.009]*4,6)
    # The existing memorial is a landscape fixture. The photograph only resolves
    # a dark silhouette, so keep broad modelling planes rather than a likeness.
    profile=[(2.572,.041,.053,-.148),(2.587,.091,.119,-.098),(2.608,.124,.154,-.058),
             (2.65,.149,.179,-.023),(2.704,.161,.187,-.019),(2.735,.17,.191,-.015),
             (2.769,.173,.196,-.012),(2.816,.176,.199,-.006),(2.849,.178,.208,-.003),
             (2.936,.172,.206,.006),(2.979,.163,.194,.009),(3.018,.147,.171,.008),
             (3.057,.101,.112,.004),(3.072,.049,.061,0)]
    def relief(u,v,z,t):
        if cos(t)>0:
            v-=.045*exp(-(u/.036)**2-((z-2.749)/.055)**2)
            v+=.011*exp(-((abs(u)-.083)/.07)**2-((z-2.816)/.029)**2)
        return (u,v,z)
    loft(profile,24,relief)
    for s in (-1,1):g.ball(bronze,s*.174,y-.017,2.774,.026,.034,.061,9,5)
    # Shallow swept hair ridges over a fitted cap.
    loft([(2.797,.177,.147,.053),(2.88,.182,.177,.032),(2.963,.176,.204,.002),
          (3.015,.165,.187,.008),(3.065,.11,.147,.002),(3.09,.048,.07,-.022)],24,
          lambda u,v,z,t:(u+.008*sin(t),v,z+.169*max(0,cos(t))**2*max(0,(2.965-z)/.168)))
    for i in range(-4,5):
        r=i/5
        _tube(g,bronze,[(r*rx+.008,y+dy*sqrt(1.-r*r),z-.026*r*r)
            for rx,dy,z in [(.163,-.20,2.977),(.177,-.184,3.013),(.137,-.142,3.068),
                            (.102,-.071,3.089),(.083,.058,3.083),(.074,.111,3.064)]],
            [.005,.01,.009,.007,.005,.002],6)
    g.finish('中亭前  /  铜像与红石基座',col,(x,y,0))
    for side in (-1,1):
        hedge(col,4.7*side,y,2.57,2.47,.71,.061,'lime')
        tree(col,4.7*side,y,1.54,'round',z=.061)


def _gallery(col):
    _pavilion(col)
    _bust(col)
    def p(a,r=22.25):return (r*sin(a),218+r*cos(a))
    g=Geo();rng=random.Random(126)
    for s in (-1,1):
        angles=[radians(s*(6.33+55.29*k/6)) for k in range(7)]
        for i,a in enumerate(angles):
            for r in (20.90,23.60):
                x,y=p(a,r)
                g.base('苑·granite',x,y,.103,.364,.362,.104,-a)
                g.base('ivory',x,y,.158,.252,.238,2.764,-a)
                g.base('cream',x,y,2.75,.326,.338,.174,-a)
                g.base('苑·tile',x,y,.207,.306,.308,.041,-a)
                g.base('ivory',x,y,2.892,.368,.379,.064,-a)
            if i==6:continue
            b=angles[i+1];mid=(a+b)/2
            for r in (20.90,23.60):
                _span(g,'ivory',p(a,r),p(b,r),2.933,.232,.227)
            for k in range(8):
                t=a+(b-a)*(k+.5)/8
                # Saw-cut profile and rebate of an individual rafter end.
                before=len(g.v)
                _yz(g,'ivory',-.073,.073,[(20.43,3.208),(20.43,3.101),(20.494,3.037),
                    (20.551,3.036),(20.598,2.996),(23.869,2.996),(23.913,3.036),
                    (23.976,3.037),(24.048,3.101),(24.048,3.208)])
                for idx in range(before,len(g.v)):
                    u,v,h=g.v[idx]
                    g.v[idx]=(v*sin(t)+u*cos(t),218+v*cos(t)-u*sin(t),h)
            # Opening every third bay lets pedestrians pass to the outside paths.
            if i in (1,4):
                x,y=p(mid,23.53)
                g.base('苑·granite',x,y,.029,3.156,.189,2.51,-mid)
                x,y=p(mid,23.425)
                g.base('苑·travertine',x,y,.335,2.871,.041,1.965,-mid)
                x,y=p(mid,23.374)
                g.base('苑·shell',x,y,.473,2.621,.033,1.702,-mid)
                # The lines cannot be read. Retain the stone surround and the metal fixings.
                for du in (-1.254,1.254):
                    for h in (.526,2.119):
                        u=x+du*cos(mid);v=y-du*sin(mid)
                        g.rod('bronze',(u,v,h),(u-.027*sin(mid),v-.027*cos(mid),h),.015,8)
            if i!=2:
                x,y=p(mid,22.983)
                g.base('stone',x,y,.458,2.358,.52,.112,-mid)
                for t in [-.70,.70]:
                    g.base('苑·granite',x+t*cos(mid),y-t*sin(mid),.008,.19,.466,.45,-mid)
                x,y=p(mid,21.29)
                g.base('苑·dark',x,y,.445,2.37,.399,.099,-mid)
                for t in (-.79,.79):g.base('stone',x+t*cos(mid),y-t*sin(mid),.015,.194,.35,.43,-mid)
        # Curving two-tone path follows the bright stone pergola.
        ang=[radians(s*(6.0+56.2*k/20)) for k in range(21)]
        g.slab('苑·tile',[p(a,24.16) for a in ang]+[p(a,20.35) for a in reversed(ang)],.009,.078)
        g.slab('苑·shell',[p(a,24.025) for a in ang]+[p(a,20.49) for a in reversed(ang)],.087,.018)
        for r in (20.414,24.092):
            g.slab('苑·dark',[p(a,r+.039) for a in ang]+[p(a,r-.039) for a in reversed(ang)],.087,.014)
        for a in angles[1:-1]:
            _span(g,'苑·tile',p(a,20.503),p(a,24.023),.103,.017,.007)
    g.finish('紫藤长廊  /  双排廊柱、挑檐与文化墙',col,(0,218,0))
    # Different growth on alternating bays leaves sections of the open frame visible.
    # Each trailing shoot grows from a branch that actually rests on the timber line.
    sources=[]
    for variant in range(2):
        for j in range(3):
            t=(j-1)*1.174
            trunk=[(t+.092*sin(k*.53),-1.548+.225*k,3.236+.062*cos(k*.73)) for k in range(15)]
            _tube(g,'苑·oak',trunk,[.026-.0009*k for k in range(15)],6)
            for k in range(3):
                if (j,k)==((0,0) if not variant else (2,1)):continue
                v=(k-1)*1.063
                _leafy(g,rng,(t+rng.uniform(-.119,.117),v,3.338+rng.uniform(-.071,.048)),
                       (.729,.691,.287))
                for h in range(2):
                    dx=t+rng.uniform(-.5,.5);dy=v+rng.uniform(-.367,.36)
                    _leafy(g,rng,(dx,dy,3.369+rng.uniform(-.128,.114)),(.311,.305,.208),segments=6)
        for j in (-1,1):
            for k in range(4+variant):
                t=rng.uniform(-1.53,1.54)
                length=rng.uniform(.215,.749)
                pts=[(t+.062*sin(h*.67),j*(1.537+.071*sin(h*.368)),3.26-length*h/11)
                     for h in range(12)]
                _tube(g,'苑·oak',pts,[.012-.0007*h for h in range(12)],5)
                for h,pt in enumerate(pts):
                    a=rng.uniform(-.27,.81)*j+(pi if h%2 else 0)
                    l=rng.uniform(.112,.168)*(1.-.017*h)
                    _blade(g,rng.choice(('苑·vine','苑·vine2','苑·vine3')),pt,a,
                           rng.uniform(-1.21,-.148),l,l*.61)
        sources.append(g.finish('紫藤长廊  /  攀援枝叶',col))
    for s in (-1,1):
        for i in range(6):
            mid=radians(s*(6.33+55.29*(i+.5)/6))
            idx=(i+(1 if s>0 else 0))%2
            o=sources[idx] if s<0 and i<2 else dupe(sources[idx],'紫藤长廊  /  攀援枝叶',col)
            o.location=(*p(mid),0.)
            o.rotation_euler.z=-mid+(pi if i in (2,3,5) else 0)
    # Woodier old climbing stems hug the outside columns.
    for s in (-1,1):
        for i in (0,2,3,5,6):
            a=radians(s*(6.33+55.29*i/6))
            x,y=p(a,23.60)
            path=[(x+.188*cos(.41*k),y+.188*sin(.41*k),.098+k*.132) for k in range(25)]
            _tube(g,'苑·oak',path,[.042-.0011*k for k in range(25)],8)
            for k in (6,9,16,18,22):
                _leafy(g,rng,path[k],(.184,.176,.263),segments=6)
    g.finish('紫藤长廊  /  盘柱老藤与新叶',col,(0,218,0))




def _horse(col):
    """Carved white horse. Both rear feet, the tail and the front support meet the plinth."""
    g=Geo()
    origin=(-15.71,195.,1.145)
    stone='苑·stone'
    g.base('苑·granite',0,0,-.976,1.206,2.234,.677)
    g.base(stone,0,0,-.33,1.476,2.84,.273)
    g.base('white',0,0,-.061,1.42,2.79,.061)
    def sweep(rows,n=10,step=3,m=stone):
        # Interpolate the cross sections along each limb, preserving the change in girth.
        rows=[Vector((*row,*([row[-1]] if len(row)==4 else []))) for row in rows]
        pts=[];radii=[]
        for k in range(len(rows)-1):
            a,b,c,d=rows[max(0,k-1)],rows[k],rows[k+1],rows[min(len(rows)-1,k+2)]
            for j in range(step):
                t=j/step
                p=b+.5*t*(c-a+t*((2*a-5*b+4*c-d)+t*(3*(b-c)-a+d)))
                pts.append(tuple(p[:3]))
                radii.append((max(.002,p[3]),max(.002,p[4])))
        pts.append(tuple(rows[-1][:3]))
        radii.append(tuple(rows[-1][3:]))
        _tube(g,m,pts,radii,n)
    # Deep barrel, rising shoulder and a distinctly arched crest.
    sweep([(0,-.951,1.111,.086,.114),(0,-.867,1.157,.243,.292),
           (0,-.69,1.183,.322,.38),(0,-.477,1.202,.329,.361),
           (0,-.22,1.319,.363,.389),(0,.039,1.431,.365,.437),
           (0,.246,1.551,.335,.412),(0,.392,1.588,.213,.295),
           (0,.486,1.623,.119,.142)],16)
    sweep([(0,.157,1.493,.287,.334),(0,.223,1.724,.241,.302),
           (0,.204,1.943,.182,.242),(0,.19,2.132,.154,.211),
           (0,.235,2.286,.145,.189),(0,.369,2.373,.104,.115)],14)
    sweep([(0,.215,2.299,.099,.145),(0,.317,2.30,.152,.189),
           (0,.429,2.293,.16,.199),(0,.545,2.276,.132,.147),(0,.727,2.231,.11,.097),
           (0,.835,2.196,.117,.099),(0,.894,2.179,.082,.058)],14)
    sweep([(0,.317,2.188,.129,.083),(0,.452,2.16,.131,.078),(0,.663,2.119,.09,.046),
           (0,.81,2.085,.089,.052),(0,.861,2.077,.049,.036)],10)
    for s in (-1,1):
        sweep([(s*.089,.349,2.418,.054,.045),(s*.103,.365,2.499,.052,.036),
               (s*.117,.390,2.589,.013,.008)],8)
        for u,v,z,rx,ry,rz in [(.14,.491,2.34,.022,.038,.023),(.106,.823,2.21,.018,.033,.018)]:
            g.ball('苑·granite',s*u,v,z,rx,ry,rz,8,4)
        sweep([(s*.143,.405,2.366,.01),(s*.156,.488,2.375,.021),
               (s*.137,.531,2.356,.012),(s*.112,.592,2.329,.006)],7,2)
        sweep([(s*.093,.787,2.198,.007),(s*.114,.798,2.232,.015),
               (s*.103,.842,2.237,.011),(s*.09,.866,2.218,.006)],6,2)
        sweep([(s*.151,.39,2.176,.014),(s*.14,.459,2.198,.02),
               (s*.107,.652,2.202,.008)],6,2)
        # Strong haunch and a long metatarsus. Opposite hocks are offset for balance.
        d=(1-s)*.082
        sweep([(s*.206,-.56,1.331,.158,.208),(s*.207,-.583,1.128,.184,.254),
               (s*.22,-.515+d*.5,.937,.15,.173),(s*.205,-.576+d,.799,.108,.126),
               (s*.179,-.631+d,.602,.077,.09),(s*.172,-.522+d,.470,.056,.062),
               (s*.169,-.299+d,.219,.048,.056),(s*.175,-.25+d,.16,.061,.068),
               (s*.178,-.239+d,.115,.05,.051),(s*.17,-.186+d,.067,.061,.059)],10)
        sweep([(s*.172,-.226+d,.12,.066,.066),(s*.175,-.184+d,.052,.085,.084),
               (s*.176,-.154+d,.003,.089,.098)],9,2)
        # Directional carving around the two shoulder blades.
        sweep([(s*.23,.074,1.774,.064,.08),(s*.248,.262,1.552,.119,.17),
               (s*.245,.361,1.411,.101,.119)],10)
    sweep([(.237,.273,1.457,.127,.154),(.243,.404,1.493,.107,.118),(.239,.485,1.695,.077,.084),
           (.243,.571,1.912,.07,.081),(.241,.611,1.951,.076,.076),(.235,.719,1.965,.048,.052),
           (.232,.996,1.988,.048,.052),(.227,1.054,2.001,.059,.063),(.22,1.139,1.978,.047,.049)],10)
    sweep([(.227,1.099,1.986,.058,.064),(.218,1.174,1.952,.077,.081),(.217,1.219,1.912,.081,.084)],9,2)
    sweep([(-.225,.211,1.512,.11,.146),(-.22,.412,1.358,.103,.112),(-.209,.663,1.417,.075,.079),
           (-.205,.818,1.502,.077,.084),(-.189,.937,1.409,.051,.059),
           (-.176,1.092,1.229,.049,.052),(-.171,1.119,1.173,.058,.065),(-.175,1.096,1.097,.046,.056)],10)
    sweep([(-.171,1.107,1.114,.052,.064),(-.178,1.09,1.064,.076,.077),(-.184,1.053,1.004,.078,.081)],9,2)
    # The scalloped mare's mane, a long fluted tail and the load-bearing carved cloud.
    for s in (-1,1):
        for i in range(6):
            t=i/5
            sweep([(s*.019,.309-.321*t,2.46-.39*t,.026),(s*.084,.217-.272*t,2.416-.383*t,.043),
                   (s*.123,.101-.234*t,2.335-.379*t,.033),(s*.145,-.009-.156*t,2.212-.353*t,.009)],6,2)
    sweep([(0,-.826,1.279,.13),(0,-.996,1.118,.125),(-.029,-1.086,.887,.147),
           (-.061,-1.048,.633,.129),(-.038,-1.071,.352,.131),(.012,-1.174,.106,.112),(.041,-1.248,.011,.074)],12)
    for j in range(9):
        a=tau*j/9
        sweep([(x+.127*cos(a),v+.123*sin(a),z,r) for x,v,z,r in
               [(0,-.851,1.23,.019),(-.011,-1.065,.98,.029),(-.05,-1.053,.652,.028),
                (-.036,-1.064,.369,.025),(.003,-1.193,.126,.019),(.013,-1.255,.02,.007)]],6,2)
    sweep([(0,.464,-.006,.203,.192),(0,.502,.114,.205,.191),(0,.504,.438,.146,.149),
                (0,.464,.709,.116,.127),(0,.471,.918,.156,.15),(0,.387,1.295,.113,.139)],11)
    for j in range(7):
        a=j*2.4
        g.ball(stone,.086*sin(a),.475+.067*cos(a),.623+.087*j,.122,.126,.136,8,4)
    g.finish('西侧花坛  /  白石跃马',col).location=origin


def _sundial(col):
    from courtyard_stone import sundial
    sundial(col)


def _book(col):
    from courtyard_stone import book
    book(col)


def _flowers(col):
    from courtyard_plants import flowers
    flowers(col)


def _bannerlight(g,x,y,angle):
    """Dark garden post with two inset LED banks beneath the cantilevered head."""
    c=cos(angle);s=sin(angle)
    def at(u,v,z):return (x+c*u-s*v,y+s*u+c*v,z)
    def part(key,u,v,z,w,d,h):g.base(key,*at(u,v,z),w,d,h,angle)
    part('steel',0,0,.148,.245,.255,.047)
    part('steel',0,0,.191,.096,.118,4.352)
    for u in (-.093,.093):
        for v in (-.093,.093):g.cyl('metal',*at(u,v,.205),.012,.023,6)
    part('steel',.534,0,4.492,1.238,.282,.112)
    for u in (.484,.964):
        part('vent',u,0,4.48,.303,.189,.022)
        part('light',u,0,4.473,.258,.148,.011)
        for k in range(-2,3):part('trim',u+.041*k,0,4.471,.004,.151,.003)
    for h in (2.578,4.189):
        part('steel',.262,0,h,.545,.053,.035)
        part('alum',.284,0,h+.009,.467,.069,.013)
    part('signblue',.293,0,2.612,.425,.043,1.577)
    for h in (2.648,4.067):part('trim',.293,0,h,.393,.047,.018)


def _grounds(col):
    g=Geo()
    rng=random.Random(180243)
    def bed(pts,high=.139,grass='grass'):
        px=sum(a for a,b in pts)/len(pts);py=sum(b for a,b in pts)/len(pts)
        g.slab('苑·granite',pts,.004,high)
        g.slab(grass,[(px+(a-px)*.98,py+(b-py)*.98) for a,b in pts],high+.004,.02)
    # Rear walkways in plan split the shaded perimeter into six green islands.
    p=[(-25.5,249.04),(-29.5,249.04),(-23.46,239.75),(-18.33,234.15)]
    p+= [(24.38*sin(radians(a)),218+24.38*cos(radians(a))) for a in range(-47,48,2)]
    p+= [(18.33,234.15),(23.46,239.75),(29.50,249.04)]
    bed(p)
    for side in (-1,1):
        def mirrored(pts):return [(side*x,y) for x,y in pts]
        bed(mirrored([(25.1,225.37),(30.7,225.37),(31.31,226.1),(31.31,243.7),(30.65,243.7),(23.98,235.63),(22.70,230.83)]))
        bed(mirrored([(16.20,220.30),(31.29,220.3),(31.29,224.36),(24.64,224.36),(19.5,223.75),(16.8,223.75)]))
        bed(mirrored([(14.49,204.91),(31.27,204.91),(31.27,215.39),(16.21,215.39),(15.20,214.74),(14.08,207.23)]))
        bed(mirrored([(13.65,178.48),(29.7,178.48),(31.29,180.0),(31.29,201.85),(30.49,202.68),(13.25,202.68),(11.98,201.04),(11.98,180.12)]))
        g.base('苑·soft',side*27.34,221.38,-.052,9.87,52.45,.088)
        g.base('苑·court',side*34.55,214.21,-.064,5.54,69.59,.095)
    pts=[(6.11*cos(pi*k/30),196.48+6.11*sin(pi*k/30)) for k in range(31)]
    pts+= [(6.11*cos(pi*(1+k/30)),186.42+6.11*sin(pi*(1+k/30))) for k in range(31)]
    bed(pts,.243)
    g.slab('苑·dark',[(x*1.006,191.45+(y-191.45)*1.003) for x,y in pts],.237,.017)
    g.finish('后花园  /  树阵花坛、两侧铺地',col,(0,218.,0))
    # Planted perimeter, taller toward the north. Avoid obstructing the eaves and bridge.
    for k in range(-5,6):
        x=k*4.48
        tree(col,x,246.48+rng.uniform(-.35,.49),rng.uniform(6.45,8.76),'round' if k%4 else 'broad',z=.16)
        tree(col,x,244.38-.023*x*x,rng.uniform(2.27,3.91),'shrub',z=.162)
    for s in (-1,1):
        for i in range(5):
            v=206.91+3.685*i
            if 215.5<v<220.:continue
            for u in (19.28,24.15,29.03):
                if v>221 and u<22:continue
                tree(col,s*(u+rng.uniform(-.57,.57)),v+rng.uniform(-.33,.36),
                     rng.uniform(5.43,7.26) if u<25 else rng.uniform(7.1,8.41),'broad' if i%2 or u<23 else 'round',z=.164)
        for u,v in ((26.87,227.7),(29.36,232.2),(29.00,237.12),(20.22,239.34),(15.1,241.27),(23.63,242.08)):
            tree(col,s*u,v,rng.uniform(6.41,8.12),rng.choice(['broad','poplar','red']),z=.163)
        hedge(col,s*23.26,205.70,15.22,1.31,.67,.165,'red')
        hedge(col,s*22.87,214.53,13.10,1.3,.68,.165)
        hedge(col,s*24.37,221.27,13.10,1.3,.65,.165,'lime')
        hedge(col,s*30.21,209.92,1.41,7.18,.84,.165)
        for j in range(6):
            tree(col,s*(17.87+2.36*j),213.96,2.21+.74*abs(sin(j*1.53)),'shrub',z=.163)
        tree(col,s*16.98,221.56,3.09,'shrub',z=.162)
        for x,y,k in [(29.2,180.58,'red'),(22.55,183.15,'broad'),(15.41,182.11,'poplar'),
                      (29.05,187.12,'broad'),(26.51,198.56,'broad'),(29.81,200.25,'round'),
                      (19.35,200.14,'round'),(18.83,189.4,'red')]:
            tree(col,s*x,y,rng.uniform(5.29,7.79),k,z=.166)
        for i in range(9):
            tree(col,s*rng.uniform(17.4,28.),rng.uniform(185.43,198.03),rng.uniform(1.33,3.23),'shrub',z=.17)
        for x,y,w,d,h,t in [(12.81,190.48,1,19.45,.69,'lime'),(21.54,179.42,14.55,1.14,.67,'red'),
                            (22.04,201.71,17.25,1.18,.68,'green'),(30.42,190.45,1.23,20.13,.76,'green'),
                            (15.71,195.0,4.6,4.47,.84,'green'),(24.42,187.7,8.75,2.05,.64,'red')]:
            hedge(col,s*x,y,w,d,h,.164,t)
        for y in (184.0,207.9,236.94):lamp(col,32.53*s,y,0 if s==1 else pi,6)
        for y in (187.0,200.6):_bannerlight(g,s*12.87,y,pi if s>0 else 0.)
        for x in (20.7,29.68):_bannerlight(g,s*x,220.86,-pi*.5)
    # The photographed drain next to the white horse on the western path.
    g.base('苑·iron',-11.59,193.72,.036,.474,.849,.009)
    for y in (-.397,.397):
        g.base('metal',-11.59,193.72+y,.045,.451,.035,.023)
    for i in range(7):
        g.base('steel',-11.59+(i-3)*.068,193.72,.043,.031,.757,.028)
    for i in range(24):
        a=i*pi/12
        x=4.59*cos(a);y=191.53+8.95*sin(a)
        h=rng.uniform(1.12,1.77)
        if y<185.65 and abs(x)<3.47:continue
        tree(col,x,y,h,'shrub',z=.269)
    for s in (-1,1):
        for y in (188.55,194.36):
            tree(col,s*3.30,y,(4.74 if y>190 else 3.6),'round',z=.268)
        hedge(col,s*5.20,191.58,1.03,10.64,.67,.268,'lime')
        hedge(col,s*3.69,198.36,1.78,2.63,.58,.268,'green')
    hedge(col,0,196.61,6.10,2.23,.71,.268,'red')
    tree(col,0,189.84,4.96,'broad',z=.268)
    hedge(col,0,199.8,7.01,1.35,.73,.268,'lime')
    # Short engraved white pillars seen behind the dial.
    for k in (-2,-1,1,2):
        x=k*1.68;y=200.1-.322*x*x*.33
        h=1.885 if abs(k)==1 else 1.38
        g.base('苑·stone',x,y,.22,.272,.265,h)
        g.base('ivory',x,y,.22+h,.298,.294,.039)
        g.base('苑·granite',x,y,.259,.333,.325,.073)
        for side in (-1,1):
            g.base('苑·tile',x+side*.097,y+.133,.408,.006,.004,h-.311)
        for z in (.4,h+.096):g.base('苑·tile',x,y+.133,z,.201,.004,.008)
    g.finish('日晷庭  /  刻石与灯箱',col,(0,194.,0))
    _book(col)
    _sundial(col)
    _flowers(col)
    _horse(col)


def build():
    parent=collection('05 · 桃李苑与后花园')
    _materials()
    for s in (-1,1):
        _hall(parent,s)
    _court(collection('05C · 双池与状元桥',parent))
    _gallery(collection('05D · 三亭与紫藤长廊',parent))
    _grounds(collection('05E · 日晷庭、校训石与树阵',parent))
