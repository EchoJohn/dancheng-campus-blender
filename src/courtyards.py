"""Front and rear classroom blocks share a brick-paved courtyard on each side.

Reference: https://www.douyin.com/note/7475183919168523547. The photograph shows the eastern
court looking south. Spacing in the west court is inferred by symmetry.
"""
from dc import *
from courtyard_tools import _tube, _lathe, _yz
import random


def _finishes():
    for name,color,r,m in (
        ('钴蓝','354BB5',.32,.16), ('海蓝','546FD1',.35,.09),
        ('橘红','D46741',.44,.16), ('橘黄','ED9365',.47,.13),
        ('磨砂钢','929694',.36,.71), ('亮钢','CBD1CC',.28,.72),
        ('听筒','273237',.33,.05), ('线缆','222628',.44,.06),
        ('话机','62856C',.41,.16), ('液晶','A2BDA6',.32,.24),
        ('纸张','EAE6D8',.71,0), ('底纹','CAD9DC',.67,0),
        ('栏头','AE553C',.58,0), ('栏脚','497AA1',.55,.04),
        ('图块','A0B1AC',.62,0), ('树围','968472',.69,0),
    ):
        mat('内院 · '+name,color,r,m,.125)
    # A thin, clear protective sheet over the two notice boards. Its backing
    # is deliberately opaque, so the printed paper remains legible in solid view.
    cover=mat('内院 · 橱窗罩面','EBF3F3',.087,0)
    b=bsdf(cover)
    b.inputs['Transmission Weight'].default_value=.962
    b.inputs['IOR'].default_value=1.455


def _profile(g,m,y0,y1,points):
    # Extrude a closed XZ profile. Viewed from the south, its front is CCW.
    p=list(points)
    if sum(x*b-z*a for (x,z),(a,b) in zip(p,p[1:]+p[:1]))<0:p.reverse()
    n=len(p)
    f=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
    f.extend((i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n))
    g.mesh(m,[(x,y,z) for y in (y0,y1) for x,z in p],f)


def _phone(g,x,y,z,s):
    """The photographed dark handset and green case, no invented operator or model name."""
    def pt(u,v,h):return (x+s*u,y+s*v,z+h)
    def box(m,u,v,h,w,d,t):g.box('内院 · '+m,*pt(u,v,h),w,d,t)
    def pin(m,a,b,r,n=8,r2=None):g.rod('内院 · '+m,pt(*a),pt(*b),r,n,r2)
    def rounded(m,u,v,h,w,d,t,r,steps=4):
        shape=[]
        for j,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(steps+1):
                angle=pi*.5*(j+i/steps)
                shape.append((x+s*(u+a*(w/2-r)+r*cos(angle)),z+h+b*(t/2-r)+r*sin(angle)))
        center=y+s*v
        _profile(g,'内院 · '+m,center-d/2,center+d/2,shape)
    rounded('听筒',0,.019,.019,.245,.066,.414,.016)
    rounded('话机',0,-.023,.004,.237,.051,.402,.015)
    # Recessed LCD bezel and card throat with the return and bottom lip.
    rounded('线缆',.019,-.052,.111,.144,.014,.066,.006)
    rounded('液晶',.019,-.061,.111,.124,.007,.048,.003)
    rounded('亮钢',.022,-.052,.049,.141,.013,.024,.005)
    rounded('线缆',.022,-.060,.05,.125,.006,.012,.003)
    box('磨砂钢',.022,-.069,.043,.132,.017,.004)
    rounded('磨砂钢',.027,-.051,-.057,.131,.014,.164,.006)
    for u in (-.047,.103):
        for h in (-.166,.181):
            pin('亮钢',(u,-.047,h),(u,-.051,h),.0038,8)
            box('线缆',u,-.0511,h,.0048,.0003,.0009)
    # Twelve individually raised keys and the same standard markings on both faces.
    strokes=[(-1,1,1,1),(1,1,1,0),(1,0,1,-1),(-1,-1,1,-1),(-1,0,-1,-1),(-1,1,-1,0),(-1,0,1,0)]
    numbers=['12','01643','01623','5612','05623','056432','012','0123456','015623','*','012345','#']
    for i in (-1,0,1):
        for j in range(4):
            cx=.027+i*.038;cz=-.003-j*.036
            rounded('线缆',cx,-.059,cz,.031,.004,.026,.004,2)
            rounded('亮钢',cx,-.064,cz,.028,.012,.023,.0035,2)
            num=numbers[3*j+i+1]
            if num=='*':lines=[(-1,0,1,0),(-.83,.79,.83,-.79),(-.83,-.79,.83,.79)]
            elif num=='#':lines=[(-1,.34,1,.34),(-1,-.34,1,-.34),(-.35,.95,-.68,-.95),(.64,.95,.27,-.95)]
            else:lines=[strokes[int(k)] for k in num]
            for a,b,c,d in lines:
                # A slight gap between strokes avoids end-cap duplicates at the corners.
                p=(cx+.004*(.936*a+.064*c),-.07015,cz+.0063*(.936*b+.064*d))
                q=(cx+.004*(.936*c+.064*a),-.07015,cz+.0063*(.936*d+.064*b))
                pin('听筒',p,q,.00072,5)
    # The two end caps sit in separate forks. The grip curves clear of the casing.
    for k in (-1,1):
        center=.012+k*.12
        rounded('听筒',-.103,-.067,center,.064,.057,.076,.013)
        for dx in (-1,1):
            rounded('线缆',-.107+dx*.037,-.092,center,.009,.035,.044,.003,2)
        profile=[(-.085,.034),(-.099,.043),(-.116,.042),(-.14,.036),(-.15,.027)]
        _tube(g,'内院 · 听筒',[pt(-.109,v,center) for v,r in profile],[r for v,r in profile],14)
        for dv in (-.104,-.139):
            pin('听筒',(-.109,dv,center),(-.109,dv-.003,center),.043 if dv>-.12 else .037,14)
    points=[pt(-.109,-.122-.022*sin(pi*j/10),-.104+.0232*j) for j in range(11)]
    _tube(g,'内院 · 听筒',points,[(.019+.008*cos(pi*j/10)**4,.017+.007*cos(pi*j/10)**4)
                              for j in range(11)],10)
    # A hanging flexible lead. The two stepped ferrules lie inside their sockets.
    path=[]
    for j in range(29):
        t=j/28
        x0=-.109+.116*t*t*(3-2*t)
        y0=-.127+.094*t*t
        h=-.134-.053*t-.183*sin(pi*t)
        path.append(pt(x0,y0,h))
    _tube(g,'内院 · 线缆',path,[.0048]*len(path),7)
    for i,j in ((0,2),(28,26)):
        start=Vector(path[i]).lerp(Vector(path[j]),-.068)
        g.rod('内院 · 听筒',start,path[j],.0095,8,.0066)
        for q in range(4):
            a=Vector(path[i]).lerp(Vector(path[j]),q/4+.058)
            b=Vector(path[i]).lerp(Vector(path[j]),q/4+.127)
            g.rod('内院 · 磨砂钢',a,b,.0097-.00065*q,8)


def _kiosk(col,blue):
    g=Geo()
    steel='内院 · 磨砂钢'
    bright='内院 · 亮钢'
    g.base(steel,0,0,0,.333,.324,.037)
    for x in (-.128,.128):
        for y in (-.119,.119):
            g.cyl(bright,x,y,.039,.020,.005,12)
            g.cyl(steel,x,y,.049,.014,.017,6)
    _lathe(g,steel,0,0,[(.109,.037),(.109,.059),(.103,.069),
                        (.082,.187),(.082,.211),(.073,.219)],20)
    g.cyl(bright,0,0,1.116,.062,1.82,24)
    g.cyl(steel,0,0,.225,.068,.025,20)
    g.cyl(steel,0,0,1.289,.079,.049,20,.088)
    if blue:
        # Two back-to-back hoods meet at the central support.
        def hood(r,t,z=1.327):
            arc=lambda h:[(h*cos(k*pi/44),1.829+h*sin(k*pi/44)) for k in range(45)]
            return [(r,z)]+arc(r)+[(-r,z),(-r+t,z)]+arc(r-t)[::-1]+[(r-t,z)]
        for d in (-1,1):
            _profile(g,'内院 · 海蓝',min(.017*d,.574*d),max(.017*d,.574*d),hood(.313,.026))
            _profile(g,'内院 · 钴蓝',min(.564*d,.592*d),max(.564*d,.592*d),hood(.324,.041,1.316))
            # Raised rolled rim, inner rain break and countersunk fasteners.
            for radius,dep,mat0,rad in ((.311,.591,'海蓝',.007),(.288,.567,'钴蓝',.006)):
                path=[(radius,dep*d,1.329)]+[(radius*cos(k*pi/42),dep*d,1.829+radius*sin(k*pi/42))
                                              for k in range(43)]+[(-radius,dep*d,1.329)]
                _tube(g,'内院 · '+mat0,path,[rad]*len(path),7)
            for u,h in ((-.303,1.409),(-.303,1.795),(0.,2.131),(.303,1.795),(.303,1.409)):
                g.rod(steel,(u,.589*d,h),(u,.594*d,h),.0064,8)
            for s in [-1,1]:
                g.box('内院 · 钴蓝',s*.301,d*.296,1.325,.036,.585,.036)
            g.box('内院 · 钴蓝',0,d*.103,1.364,.589,.167,.05)
            _phone(g,0,-d*.147,1.618,d)
        panel=[(.296,1.349)]+[(.297*cos(k*pi/44),1.829+.297*sin(k*pi/44)) for k in range(45)]+[(-.296,1.349)]
        _profile(g,'内院 · 钴蓝',-.103,.103,panel)
        _profile(g,'内院 · 钴蓝',-.025,.025,hood(.327,.029,1.31))
        for z in (.817,.997):g.cyl(steel,0,0,z,.073,.022,16)
        g.base('内院 · 橘黄',0,-.069,.789,.141,.022,.238)
        g.base('内院 · 纸张',0,-.081,.843,.110,.006,.134)
        for u in (-.054,.054):
            for h in (.811,1.004):g.rod(steel,(u,-.079,h),(u,-.084,h),.0045,7)
    else:
        # Paired telephone sets share one broad, low-profile, curved orange canopy.
        g.box(steel,0,0,1.993,1.361,.113,.076)
        g.box(bright,0,0,1.601,1.094,.102,.073)
        for u in (-.387,.387):
            g.base(steel,u,0,1.284,.302,.156,.713)
            for d in (-1,1):_phone(g,u,-d*.122,1.565,d)
            g.box(bright,u,0,1.295,.344,.227,.04)
        p=[(-.769,2.018),(.769,2.018),(.77,2.126)]
        p.extend([(.66+.11*cos(k*pi/16),2.126+.11*sin(k*pi/16)) for k in range(1,9)])
        p.extend([(-.66+.11*cos(k*pi/16),2.126+.11*sin(k*pi/16)) for k in range(8,17)])
        _profile(g,'内院 · 橘黄',-.336,.336,p)
        for d in (-1,1):
            g.box('内院 · 橘红',0,d*.339,2.102,1.537,.025,.159)
            g.box('内院 · 亮钢',0,d*.343,2.179,1.501,.019,.017)
            for u in (-.718,.718):g.rod(steel,(u,d*.346,2.105),(u,d*.355,2.105),.008,8)
            for u in (-.387,.387):
                g.rod(steel,(u,d*.016,1.874),(u,d*.204,2.019),.014,8)
                g.box('内院 · 橘红',u,d*.175,2.006,.482,.019,.049)
        for u in (-.667,.667):g.box(steel,u,0,2.015,.068,.619,.048)
    stem='蓝色拱顶' if blue else '橘色双机'
    o=g.finish('校园电话  /  '+stem,col)
    o['参考']='东内院照片 st9_045，照片无法确定电话机型号及背面布局。'
    return o


def _notice(col):
    """A double cabinet with a shallow curved roof. Posters are graphic blocks only."""
    g=Geo()
    bright='内院 · 亮钢'
    steel='内院 · 磨砂钢'
    for x in (-2.02,0,2.02):
        g.base(steel,x,0,0,.242,.258,.044)
        g.cyl(steel,x,0,1.192,.059,2.31,12)
        g.cyl(bright,x,0,2.337,.079,.071,12,.043)
        g.ball(bright,x,0,2.419,.046,.046,.054,10,5)
    g.box(steel,0,0,.627,4.254,.141,.068)
    g.box(bright,0,0,2.04,4.328,.217,.094)
    # A single bent aluminium sheet on three curved ribs. Side faces are closed
    # at the same profile so thin gaps do not show between overlapping strips.
    def roof(radius,step=.048):
        return [(radius*sin((k-15)*step),1.754+radius*cos((k-15)*step)) for k in range(31)]
    _yz(g,bright,-2.188,2.188,roof(.547)+roof(.526)[::-1])
    for x in (-2.02,0.,2.02):
        _yz(g,steel,x-.031,x+.031,roof(.568,.049)+roof(.494,.049)[::-1])
        for d in (-1,1):
            g.rod(steel,(x,0,2.062),(x,d*.254,2.203),.023,10)
            for s in (-1,1):
                u=x+s*.079
                g.cyl(bright,u,d*.085,.048,.017,.009,10)
                g.cyl(steel,u,d*.085,.058,.012,.012,6)
    for s in (-1,1):g.box(bright,0,s*.358,2.147,4.443,.057,.061)
    for x in (-1.011,1.011):
        g.box(steel,x,0,1.332,1.949,.154,1.319)
        g.box('内院 · 纸张',x,-.078,1.324,1.858,.016,1.226)
        g.box('内院 · 栏头',x,-.087,1.814,1.808,.006,.075)
        g.box('内院 · 栏脚',x,-.088,.819,1.831,.007,.133)
        for j in range(5):
            u=x+(j-2)*.354
            g.box('内院 · 底纹',u,-.089,1.394,.307,.01,.356)
            g.box('内院 · 图块',u,-.096,1.389,.273,.009,.312)
            g.box('内院 · 栏脚' if j%2 else '内院 · 栏头',u,-.103,1.445,.175,.01,.126)
            for k in range(3):
                g.box(steel,u,-.089,1.122-k*.058,.245-.051*(k%2),.009,.017)
        # Hinged shallow display doors. There is no readable copy in the reference image.
        g.box('内院 · 橱窗罩面',x,-.121,1.332,1.828,.005,1.209)
        for d in (-1,1):
            g.box(bright,x+d*.943,-.109,1.332,.065,.071,1.321)
            g.box(steel,x+d*.907,-.124,1.332,.012,.019,1.195)
            g.box(bright,x,-.107,1.332+d*.632,1.82,.069,.058)
            g.box(steel,x,-.119,1.332+d*.601,1.811,.022,.012)
            g.cyl(bright,x-.956,-.146,1.332+d*.457,.018,.119,10)
            g.cyl(steel,x-.956,-.146,1.332+d*.457,.019,.009,10)
            g.rod(bright,(x+.933,-.138,1.329+d*.085),(x+.933,-.188,1.329+d*.085),.012,9)
        g.cyl(bright,x+.933,-.188,1.329,.012,.198,10)
        g.rod(steel,(x+.933,-.141,1.157),(x+.933,-.153,1.157),.021,14)
        g.box('内院 · 线缆',x+.933,-.154,1.157,.003,.004,.015)
    return g.finish('双联宣传栏  /  圆檐与橱窗',col)


def _trees(col):
    g=Geo()
    rng=random.Random(3179)
    for d in (-1,1):
        # Keep clear of the inner faces of the low wings and the central beds.
        for low,high in ((35.13,57.05),(59.64,82.53)):
            width=high-low
            cx=d*(low+high)/2
            cy=53.778
            g.base('内院 · 树围',cx,cy,.001,width,2.864,.166)
            g.base('grass',cx,cy,.166,width-.267,2.603,.021)
            for s in (-1,1):
                g.base('cap',cx,cy+s*1.385,.167,width+.028,.124,.058)
                g.base('cap',cx+s*(width/2-.061),cy,.167,.131,2.646,.056)
            hedge(col,cx,54.683,width-.438,.711,.671,.187,'green')
            for i in range(5):
                u=low+(i+.50)*width/5+rng.uniform(-.332,.33)
                tree(col,d*u,53.623+rng.uniform(-.213,.217),rng.uniform(6.87,8.342),
                     'round' if (i%3) else 'broad',.187)
                tree(col,d*(u+rng.uniform(-.95,.95)),53.673,rng.uniform(1.12,1.75),'shrub',.187)
    g.finish('前排楼北  /  树池、石材压顶与通道',col,(0,53.78,0))


def build():
    _finishes()
    name='08 · 校园地面与绿化'
    root=bpy.data.collections.get(name) or collection(name)
    col=collection('08B · 教学内院、电话亭与橱窗',root)
    _trees(col)
    orange=_kiosk(col,False)
    blue=_kiosk(col,True)
    board=_notice(col)
    for d in (1,-1):
        for j,x in enumerate((36.422,45.79,49.831)):
            o=orange if j==0 and d==1 else dupe(orange,'校园电话  /  橘色双机',col)
            o.location=(d*x,55.824,.006)
            o.rotation_euler.z=pi
        for j,y in enumerate((56.947,61.111,65.276)):
            o=blue if j==0 and d==1 else dupe(blue,'校园电话  /  蓝色拱顶',col)
            o.location=(d*34.55,y,.006)
            o.rotation_euler.z=pi
        o=board if d==1 else dupe(board,'双联宣传栏  /  圆檐与橱窗',col)
        o.location=(d*40.83,55.805,.006)
        o.rotation_euler.z=pi
