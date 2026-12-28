"""校园路的两道旧横带、路缝和南侧架空线。所有高程相对北院原点，单位为米。

横带据正面和斜射照片保留外观，地下断面及用途未能由影像判明。
校门中央净空依 t3_000 的轮廓拟合，沿街余跨沿用相同张力近似。
"""
from math import cos, sin, cosh, tau, hypot
from random import Random
from dc import Geo, mat, lin, node, bsdf
from craft import sweep, lathe, capbox
from south_base import bind

ROAD = -.155
PAVE = -.019
ENDS = (-29.95, -14.185)
STRIP_X = (-8.60, 8.60)
POLE_Y = -34.55
POLES = (-104.6, -65.5, -25.5, 33.9, 69.4, 104.6)
MAIN_SPAN = POLES[3] - POLES[2]

# 横担上的前后偏距、夹持高程、中央跨垂度、模型半径。相机朝南。
LINES = (
    (0., 12.452, 1.732, .0082),
    (.84, 11.625, 1.879, .0088),
    (-.94, 11.613, 1.338, .0088),
    (1.03, 10.981, 1.676, .0110),
    (-.33, 10.927, 1.254, .0108),
    (-.84, 11.031, 1.410, .0114),
)
BUNDLE = (.285, 8.184, 2.409)
# 小束内各芯相对中心的偏距，不对架空线路用途或等级作推断。
STRANDS = ((-.021, .023, .015), (.015, .018, .019),
           (-.024, -.014, .019), (.019, -.022, .021))

CEMENT = '路杆 · 离心混凝土'
RIM = '路杆 · 接缝'
IRON = '路杆 · 旧镀锌'
STUD = '路杆 · 螺栓'
CERAMIC = '路杆 · 灰白瓷釉'
SHELL = '路杆 · 炭黑护套'
CABLE = '路杆 · 灰黑细线'
TIE = '路杆 · 绑扎带'
RUST = '横带 · 氧化铁皮'
TREAD = '横带 · 擦磨面'
COLD = '横带 · 冷补料'
DARK = '横带 · 老封边'
GRIT = '横带 · 骨料'
BITUMEN = '路面 · 灌缝'
ASHADE = '路面 · 旧补缝'
PIT = '路面 · 裂纹暗部'


def _weather(key, colors, metal):
    """Centimetre-scale exposed metal flecks on a patchy oxide layer."""
    m = mat(key, colors[1], .64, metal)
    if m.get('露铁'): return
    nt = m.node_tree
    b = bsdf(m)
    pos = node(nt, 'ShaderNodeNewGeometry', -1150, 60)
    tex = node(nt, 'ShaderNodeTexNoise', -912, 192)
    tex.inputs['Scale'].default_value = 10.6
    tex.inputs['Detail'].default_value = 5.5
    tex.inputs['Roughness'].default_value = .706
    grain = node(nt, 'ShaderNodeTexNoise', -912, -184)
    grain.inputs['Scale'].default_value = 203.
    grain.inputs['Detail'].default_value = 2.75
    bump = node(nt, 'ShaderNodeBump', -256, -247)
    bump.inputs['Distance'].default_value = .00096
    bump.inputs['Strength'].default_value = .46
    ramp = node(nt, 'ShaderNodeValToRGB', -554, 267)
    elements = ramp.color_ramp.elements
    elements.new(.51)
    elements.new(.62)
    for e, t, col in zip(list(elements), (.29, .48, .565, .705), colors):
        e.position = t
        e.color = lin(col)
    gloss = node(nt, 'ShaderNodeMapRange', -397, 8)
    for name, v in zip(('From Min','From Max','To Min','To Max'), (.33, .71, .841, .364)):
        gloss.inputs[name].default_value = v
    for n in (tex, grain):
        nt.links.new(pos.outputs['Position'], n.inputs['Vector'])
    nt.links.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(tex.outputs['Fac'], gloss.inputs['Value'])
    nt.links.new(gloss.outputs['Result'], b.inputs['Roughness'])
    nt.links.new(grain.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    m['露铁'] = '氧化与擦磨的混合推定'


def palette():
    for key, col, rough, metal, texture in [
        (CEMENT, 'B3ADA2', .78, 0., 'concrete'), (RIM, '7E7970', .79, 0., 'concrete'),
        (IRON, '74766F', .46, .63, 'steel'), (STUD, '8F938B', .36, .71, 'metal'),
        (CERAMIC, 'A1B5AA', .31, .08, 'enamel'), (SHELL, '1C1C1B', .73, .015, 'rubber'),
        (CABLE, '474847', .56, .35, 'steel'), (TIE, '30322E', .62, .08, 'rubber'),
        (COLD, '67635D', .84, 0., 'asphalt'), (DARK, '39352F', .86, 0., 'asphalt'),
        (GRIT, '757268', .79, 0., 'asphalt'), (BITUMEN, '43413D', .74, 0., 'asphalt'),
        (ASHADE, '575451', .81, 0., 'asphalt'), (PIT, '302F2C', .88, 0., 'asphalt'),
    ]:
        mat(key, col, rough, metal, .29)
        bind(key, texture)
    _weather(RUST, ('382E26', '865B35', 'AF7B41', 'BC9C64'), .22)
    _weather(TREAD, ('372C26', '4D4034', '796148', '928878'), .39)


def _level(xa, xb, t, z, drop):
    # Constant effective tension, so short spans show less sag than the gate span.
    length = xb - xa
    sag = drop * (length / MAIN_SPAN) ** 2
    k = 4 * sag / length
    return z - sag * (cosh(k) - cosh(k * (2*t - 1))) / (cosh(k) - 1)


def _span(parent, index, a, b):
    ys = POLE_Y
    count = round((b-a) / .59)
    def point(t, v, h, d):
        return a + (b-a)*t, ys+v, _level(a,b,t,h,d)
    # Both ends are buried inside the saddle. Avoid coincident end caps at the pole.
    gap = .024 / (b-a)
    steps = [gap + (1-2*gap)*j/count for j in range(count+1)]
    g = Geo()
    for v,h,d,r in LINES:
        sweep(g, CABLE, [point(t,v,h,d) for t in steps], r, 8)
    pos = ((a+b)*.5, ys, 10.54)
    ob = g.finish(f'校园路 · {index:02d} 跨六根细线',parent,pos)
    ob['净跨参考'] = b - a
    ob['断面'] = '按公开正面照片的六道轮廓拟合'
    v,h,d = BUNDLE
    for i,(dv,dh,r) in enumerate(STRANDS):
        pts = [point(t, v+dv, h+dh, d) for t in steps]
        sweep(g, SHELL if i != 0 else TIE, pts,r,9)
    nt = round((b-a)/2.39)
    for i in range(nt):
        t = (i+.5)/nt
        dt = .019/(b-a)
        x,y,z = point(t,v,h,d)
        g.rod(TIE,point(t-dt,v,h,d),point(t+dt,v,h,d),.0525,12)
        g.box(IRON,x,y,z-.051,.022,.021,.011)
    ob = g.finish(f'校园路 · {index:02d} 跨下束线缆与束带',parent,((a+b)*.5,ys+v,h))
    ob['跨中标高'] = _level(a,b,.5,h,d)


def _radius(z):
    return .192 - .091 * (z - PAVE) / (12.158 - PAVE)


def _collar(g,x,z,depth=.075):
    """Two fastening ears beyond the circular hoop, with exposed nuts."""
    y = POLE_Y
    r = _radius(z)
    p = r+.013
    lathe(g,IRON,x,y,[(p-.004,z-depth/2),(p,z-depth/2+.004),
                      (p,z+depth/2-.004),(p-.004,z+depth/2),
                      (r-.003,z+depth/2),(r-.003,z-depth/2)],20,True)
    for side in (-1,1):
        v = y+side*(p+.013)
        for t in (-1,1):
            g.box(IRON,x+t*.012,v,z,.012,.071,depth-.013)
            g.rod(STUD,(x+t*.016,v+side*.011,z),(x+t*.032,v+side*.011,z),.0135,6)
        g.rod(IRON,(x-.038,v+side*.011,z),(x+.038,v+side*.011,z),.007,8)


def _channel(g,x,z,reach):
    """Back-to-back galvanized channels fixed to a tapered shaft."""
    _collar(g,x,z,.093)
    y = POLE_Y
    r = _radius(z)
    for s in (-1,1):
        # Local section in (x,z). Extrusion points south so x cross z = -y.
        section = [(0.,-.042),(.058,-.042),(.058,-.032),(.010,-.032),
                   (.010,.032),(.058,.032),(.058,.042),(0.,.042)]
        if s < 0: section.reverse()
        vs = [(x+s*(r+.008+dx), u, z+dz) for u in (y+reach,y-reach) for dx,dz in section]
        n = len(section)
        fs = [tuple(reversed(range(n))),tuple(range(n,n*2))]
        fs.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
        g.mesh(IRON,vs,fs)
    for d in (-.257,.24):
        g.rod(IRON,(x-r-.052,y+d,z),(x+r+.052,y+d,z),.008,8)
        for s in (-1,1):
            p = x+s*(r+.017)
            g.rod(STUD,(p,y+d,z),(p+s*.018,y+d,z),.0195,6)


def _pin(g,x,v,h,base):
    """Pin, rain sheds, top groove and retaining bands at a cable seat."""
    y = POLE_Y+v
    if v:
        # Bridge over the open channel pair. The pin bolts through this plate.
        r = _radius(base)
        g.box(IRON,x,y,base+.046,r*2+.116,.139,.014)
        for s in (-1,1):
            g.cyl(STUD,x+s*(r+.038),y,base+.058,.0135,.013,6)
    else:
        lathe(g,IRON,x,y,[(.108,base-.028),(.11,base+.018),
                          (.098,base+.038),(.046,base+.053)],20)
    g.rod(STUD,(x,y,base+.042),(x,y,h-.136),.021,12)
    g.cyl(IRON,x,y,base+.063,.032,.025,6)
    # Two stepped, overhanging skirts, narrow neck and a rounded crown.
    profile = ((.028,-.189),(.034,-.18),(.035,-.151),(.063,-.156),
               (.071,-.156),(.072,-.144),(.062,-.136),(.033,-.117),
               (.033,-.101),(.061,-.106),(.064,-.098),(.060,-.09),
               (.034,-.075),(.032,-.056),(.038,-.05),(.040,-.035),
               (.032,-.024),(.026,-.017))
    lathe(g,CERAMIC,x,y,[(radius,h+dz) for radius,dz in profile],14)
    g.rod(IRON,(x-.061,y,h),(x+.061,y,h),.024,12)
    for t in (-1,1):
        g.rod(STUD,(x+t*.031,y,h),(x+t*.041,y,h),.029,12)


def _bundle_seat(g,x):
    v,h,d = BUNDLE
    y = POLE_Y
    _collar(g,x,h-.104,.111)
    g.box(IRON,x,y+.231,h-.103,.066,.215,.063)
    g.box(IRON,x,y+v,h-.071,.214,.156,.045)
    g.box(SHELL,x,y+v,h-.032,.172,.114,.051)
    for offset in (-.059,.059):
        # Cable cleats embrace all four strands and bolt below the seat.
        arc = [(x+offset,y+v+.061*cos(tau*j/20),h+.058*sin(tau*j/20)) for j in range(11)]
        sweep(g,STUD,[(x+offset,y+v+.061,h-.122)]+arc+[(x+offset,y+v-.061,h-.122)],.0078,8)
        for s in (-1,1):
            g.cyl(IRON,x+offset,y+v+s*.061,h-.101,.014,.017,6)
    g.rod(TIE,(x-.078,y+v,h),(x+.078,y+v,h),.053,14)


def _loop(g,x):
    """West side only. The rear view shows one small dark loop below the bundle."""
    v,h,d = BUNDLE
    y = POLE_Y+v
    centre = (x-.236,y,h-.289)
    pts = [(x-.736,y+.016,h-.075),(x-.626,y+.021,h-.064),
           (x-.517,y+.041,h-.075),(x-.42,y+.053,h-.081)]
    for j in range(95):
        theta = tau*(.33-j/44)
        pts.append((centre[0]+.246*cos(theta), y+.055+.038*j/44, centre[2]+.244*sin(theta)))
    pts.extend(((x+.044,y+.121,h-.079),(x+.198,y+.086,h-.08),
                (x+.324,y+.046,h-.084),(x+.462,y+.018,h-.076)))
    sweep(g,SHELL,pts,.0155,9)
    for side in (-1,1):
        xx = centre[0]+side*.246
        yc = y+.09604-side*.0095
        capbox(g,TIE,xx,yc,centre[2]-.016,.041,.078,.032,.019,n=4)
    for start,end,offset in ((POLES[1],x,-.736),(x,POLES[3],.462)):
        sleeve = []
        for delta in (-.052,-.043,.043,.052):
            px = x + offset + delta
            level = _level(start,end,(px-start)/(end-start),h,d)
            sleeve.append((px,y,level))
        sweep(g,TIE,sleeve,(.051,.057,.057,.051),12)


def _pole(parent,index,x):
    y = POLE_Y
    g = Geo()
    lathe(g,RIM,x,y,[(.283,PAVE-.068),(.283,PAVE+.018),(.261,PAVE+.039),
                      (.216,PAVE+.056),(.191,PAVE+.057)],28)
    lathe(g,CEMENT,x,y,[(_radius(PAVE-.17),PAVE-.17),(.101,12.158)],28)
    # Exposed section seams on the tapered concrete shaft.
    for z in (3.033,6.121,9.174):
        r = _radius(z)
        lathe(g,RIM,x,y,[(r-.002,z-.009),(r+.003,z-.003),(r+.003,z+.007),
                          (r-.002,z+.016)],28)
    lower,upper = 10.648,11.337
    _channel(g,x,lower,1.14)
    _channel(g,x,upper,1.073)
    _collar(g,x,10.196)
    for s in (-1,1):
        g.rod(IRON,(x+.138,y+s*.022,10.196),(x+.135,y+s*.802,lower-.021),.0145,8)
    for i,(v,h,d,r) in enumerate(LINES):
        _pin(g,x,v,h,12.158 if i == 0 else (upper if i < 3 else lower))
    _bundle_seat(g,x)
    if index == 3: _loop(g,x)
    ob = g.finish(f'校园路 · {index:02d} 号锥形杆及横担',parent,(x,y,PAVE))
    ob['杆位依据'] = '门侧杆按反向照片推算' if index in (3,4) else '沿街范围内推定续跨'


def _ribbon(g,m,samples,bottom,top):
    """Tapered, closed repair ribbon with separate rings at bends and no alpha cards."""
    pts = []
    n = len(samples)
    for i,(x,y,w) in enumerate(samples):
        ax,ay,_ = samples[max(i-1,0)]
        bx,by,_ = samples[min(i+1,n-1)]
        scale = w / (2*hypot(bx-ax,by-ay))
        u,v = (ay-by)*scale,(bx-ax)*scale
        pts.extend(((x-u,y-v,bottom),(x+u,y+v,bottom),(x+u*.84,y+v*.84,top),(x-u*.84,y-v*.84,top)))
    fs = [(3,2,1,0),tuple(range(4*n-4,4*n))]
    for off in range(0,4*n-4,4):
        for j in range(4):
            a,b = off+j,off+(j+1)%4
            fs.append((a,b,b+4,a+4))
    g.mesh(m,pts,fs)


def _rib(g,x,y,along,width,depth,z,m,rng):
    """Shallow metal flange with a chamfered lip worn bright by traffic."""
    z0 = ROAD + (.00072 if along else .00148)
    rand = rng.uniform
    # The visible strips widen where they enter the rusty border. Vary the
    # small exposed lips along the traffic-worn stretches, leaving no open gaps.
    if along:
        rings = [(depth*(j/22-.5),rand(.94,1.068),rand(-.0013,.0013),
                  rand(-.00104,0.)) for j in range(23)]
    else:
        rings = [(-depth*.5,rand(1.56,2.33),0.,.00046),
                 (-.127,rand(1.11,1.43),-.00078,.00022),
                 (-.099,rand(.92,1.08),.00062,-.00021),
                 (.103,rand(.93,1.14),-.00038,-.00014),
                 (.128,rand(1.15,1.52),.00053,.00018),
                 (depth*.5,rand(1.62,2.24),0.,.00047)]
    n = 6
    vs = []
    for d,scale,offset,wear in rings:
        half = width*scale*.5
        zz = z + wear
        lip = min(.004,half*.36)
        for dx,h in ((-half,z0),(half,z0),(half,zz-.0027),
                     (half-lip,zz),(-half+lip,zz),(-half,zz-.0027)):
            t = dx+offset
            vs.append((x-t,y+d,h) if along else (x+d,y+t,h))
    start = len(g.f)
    fs = [tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
    for i in range(0,len(vs)-n,n):
        fs.extend((i+j,i+(j+1)%n,i+(j+1)%n+n,i+j+n) for j in range(n))
    g.mesh(RUST,vs,fs)
    for i in range(len(rings)-1):
        worn = rng.random() < .27 if along else i in (1,2,3)
        g.mi[start+5+n*i] = g.slot(TREAD if worn else m)


def _cross_strip(parent,x):
    y0,y1 = ENDS
    name = '西' if x < 0 else '东'
    rng = Random(9227 if x < 0 else 19531)
    rand = rng.uniform
    centre = (y0+y1)*.5
    g = Geo()
    # A fine dark cut edge, oxidised sides and a grey centre are visible.
    # There is no visible open void. Do not cut a speculative pit in the road.
    g.base(DARK,x,centre,ROAD-.012,.357,y1-y0-.007,.0148)
    for s in (-1,1):
        edge = [(x+s*rand(.174,.181),y0+.003+(y1-y0-.006)*j/240,rand(.019,.036)) for j in range(241)]
        _ribbon(g,BITUMEN,edge,ROAD-.006,ROAD+.00218)
    sections = 8
    size = (y1-y0)/sections
    for i in range(sections):
        start = y0 + size*i
        cy = start + size*.5
        fill = GRIT if i == 4 and x < 0 else COLD
        g.base(fill,x,cy,ROAD-.003,.296,size-.015,.0081)
        base_z = ROAD+rand(.011,.0139)
        for s in (-1,1):
            side = x+s*rand(.157,.159)
            _rib(g,side,cy,True,.032,size-.009,base_z,TREAD if i % 3 == 0 else RUST,rng)
        count = 11
        for j in range(count):
            t = (j+.5)/count
            row = start+size*t+rand(-.005,.005)
            worn = .15 < t < .78 and i in (2,5,6)
            # Do not duplicate the recessed faces where ribs meet side flanges.
            z = base_z-(.00431 if worn else .00313)
            _rib(g,x,row,False,rand(.024,.032),.299,z,TREAD if rng.random() > .21 else RUST,rng)
    ob = g.finish('校园路 · '+name+'侧横带与嵌缝',parent,(x,centre,ROAD))
    ob['影像读数'] = '清晰段可见间距约 0.15 至 0.19 m 的横肋'
    ob['工程性质'] = '仅复原可见边缘、锈色和灰色填缝。功能及地下断面待证。'


def _repair(parent):
    # Control points reprojected on the asphalt from t3_000. Individual rough
    # edges and aggregate interruptions are procedural below image resolution.
    paths = [
        ([(4.07,-25.913),(3.984,-24.588),(4.041,-22.922),(4.077,-22.009),
          (4.151,-21.163),(4.24,-20.077),(4.357,-18.965),(4.459,-18.162),
          (4.505,-17.728),(4.452,-17.508)],.0195),
        ([(4.45,-17.506),(4.328,-17.559),(4.083,-17.798),(3.708,-18.123),
          (2.894,-18.064)],.009),
        ([(-3.021,-25.871),(-1.9,-22.7),(-1.609,-21.315)],.011),
        ([(6.439,-18.541),(6.372,-18.496),(6.161,-18.475)],.017),
        ([(5.716,-18.377),(5.55,-18.349),(5.389,-18.437)],.014),
    ]
    g = Geo()
    rng = Random(94551)
    for k,(path,width) in enumerate(paths):
        outline = []
        for (x,y),(u,v) in zip(path,path[1:]):
            length = hypot(u-x,v-y)
            n = max(2, round(length/.055))
            for j in range(n):
                mul = rng.uniform(-.016,.016)/length if j else 0.
                outline.append((x+(u-x)*j/n+(v-y)*mul,y+(v-y)*j/n-(u-x)*mul,width*rng.uniform(.39,1.37)))
        outline.append((*path[-1],.0016))
        outline[0] = (*outline[0][:2],.0019)
        # Keep the shoulder of each repair below the thermal lane marking.
        z = ROAD+.00164-k*.000305
        if k == 0:
            _ribbon(g,ASHADE,[(x,y,w*2.31) for x,y,w in outline[1:-1]],ROAD-.0048,ROAD+.00082)
        _ribbon(g,BITUMEN,outline,ROAD-.002+k*.00022,z)
        if k == 0:
            for j in range(4,len(outline)-4,10):
                edge = outline[j:j+rng.randint(3,8)]
                _ribbon(g,PIT,[(x,y,.49*w) for x,y,w in edge],ROAD+.00108,ROAD+.002)
    g.finish('校园路 · 旧沥青拼补与裂纹',parent,(1.,-21.,ROAD))


def build(parent):
    """Create editable world-space meshes directly in the supplied street collection."""
    palette()
    for x in STRIP_X:
        _cross_strip(parent,x)
    _repair(parent)
    for i,x in enumerate(POLES,1):
        _pole(parent,i,x)
    for i,(a,b) in enumerate(zip(POLES,POLES[1:]),1):
        _span(parent,i,a,b)
