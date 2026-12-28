"""郸城县第一中学，面向校园路的北门。门墙平面来自三组视点反算，钢件截面为估计。"""
from construction import *
from craft import arch,capbox,panel,lathe,sweep,roundrect
import gate, gate_detail as gd
from south_base import group,bind
from faculty_services import Plant
import faculty_facade
import bmesh,json

X=.423
Y=-43.698
WIDTH=16.162
Z=.008
TOP=2.072
BAT=.422
TILT=math.atan(BAT/(TOP-Z))
FACE=Y-BAT
BACKGROUND=Y-1.073
RAIL_Y=-32.5715
DOOR_Y=-44.47
MOTTLE=['一中·绛红石','一中·深绛红石','一中·赤茶石']
FACESEAL='一中·细灰胶缝'
GOLD='一中·校名金字'
BLUE='一中·岗亭蓝楣'
DBLUE='一中·蓝灰反射幕墙'
JOINT='一中·岗亭灰缝'
MARBLE='一中·岗亭银灰石材'
PLINTH='一中·黑花岗石踢脚'
GREY='一中·门前混凝土地'
WHITE='南门 · 铭牌白字'
YELLOW='安全 · 反光黄'
DARK='安全 · 弹性黑'
BRUSH='南门 · 门头拉丝银'
LOCK='南门 · 锁边'
FIX='南门 · 紧固螺帽'
CONERED='一中·路锥红套'
SHEET='一中·旧黄漆铁架'
LEAD='一中·导向栏座'
COPPER='一中·棕红压顶'
LIP='一中·橡胶槽口'
SHELL='一中·浅灰背板'

def palette():
    gate.stone_finish();faculty_facade.finishes()
    for k,c in zip(MOTTLE+['一中·替换面板'],['70312A','692D27','74332C','612826']):mat(k,c,.278,.021)
    mat(GOLD,'FFD887',.245,.81)
    for k,c,r,m,proto in [
        (FACESEAL,'B49C8E',.61,.03,'rubber'),(BLUE,'173C81',.31,.19,'enamel'),
        (DBLUE,'183962',.18,.36,'teal'),(JOINT,'55575A',.52,.03,'rubber'),
        (MARBLE,'ACAEB2',.39,.06,'stone'),(PLINTH,'373438',.3,.07,'gate_dark'),
        (GREY,'93918C',.77,.03,None),(CONERED,'A12728',.54,.04,'fabric'),
        (SHEET,'D0AB42',.42,.31,'enamel'),(LEAD,'59616A',.57,.46,'steel'),
        (COPPER,'693430',.43,.13,'metal'),(LIP,'342F2D',.73,.02,'rubber'),
        (SHELL,'ADB0AD',.33,.32,'metal')]:
        mat(k,c,r,m)
        if proto:bind(k,proto)

def raised_text(c):
    contours=json.loads((HERE/'south_inscription.json').read_text('utf-8'))
    hardware=Geo()
    n=Vector((0,cos(TILT),sin(TILT)))
    for k,(word,loops) in enumerate(zip(list('郸城县第一中学')+['沈鹏款'],contours)):
        cu=bpy.data.curves.new('门墙笔画 · '+word,'CURVE')
        cu.dimensions='2D';cu.fill_mode='BOTH';cu.resolution_u=1
        cu.extrude=.024 if k!=7 else .019
        cu.bevel_depth=.0032 if k not in (1,3,7) else .0021
        cu.bevel_resolution=2;cu.use_fill_caps=True
        p=np.vstack(loops)
        u,v=(p.min(0)+p.max(0))*.5
        for loop in loops:
            spline=cu.splines.new('POLY')
            pp=[]
            for i,pt in enumerate(loop):
                for k2 in (i-1,(i+1)%len(loop)):
                    a=.849*np.asarray(pt)+.151*np.asarray(loop[k2])
                    pp.append((float(a[0]-u),float(a[1]-v),0.,1.))
            spline.points.add(len(pp)-1)
            for q,t in zip(spline.points,pp):q.co=t
            spline.use_cyclic_u=True
        tmp=bpy.data.objects.new('形',cu)
        me=bpy.data.meshes.new_from_object(tmp);me.materials.append(MATS[GOLD])
        me.name='门墙 · 金字 '+word
        bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.curves.remove(cu)
        ob=bpy.data.objects.new('一中校名 · '+word,me)
        c.objects.link(ob)
        ob.rotation_euler=(pi/2-TILT,0,pi)
        ob.location=Vector((X-u,FACE-v*sin(TILT),TOP+v*cos(TILT)))+(.037 if k!=7 else .033)*n
        ob['外形依据']='一中近照笔触拟合' if k<=4 else '按一中正照定宽高，比照两校共有笔迹补足反光区域'
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.000001)
        bm.normal_update()
        for p0 in bm.verts:p0.tag=False
        for p0 in bm.verts:
            if p0.tag:continue
            stack=[p0];p0.tag=True;caps=set()
            while stack:
                q=stack.pop()
                caps.update(f for f in q.link_faces if f.normal.z<-.84)
                for e in q.link_edges:
                    v1=e.other_vert(q)
                    if not v1.tag:v1.tag=True;stack.append(v1)
            used=[]
            for f in sorted(caps,key=lambda t:(-t.calc_area(),t.index))[:22]:
                cp=ob.matrix_basis@f.calc_center_median()
                if any((cp-on).length<.124 for on in used):continue
                radius=min(.009,.215*sqrt(f.calc_area()))
                hardware.rod('bronze',cp-.031*n,cp+.009*n,radius,8)
                hardware.rod('南门 · 褐色挡条',cp-.009*n,cp-.003*n,radius*1.2,9)
                used.append(cp)
                if len(used)>=3:break
        bm.to_mesh(me);bm.free();me.update()
    hardware.finish('门墙 · 金字背脚和垫圈',c,origin=(X,Y,1.1))

def plaque(parent):
    c=group(parent,'北门校名墙',X,Y-.522)
    g,gr,rear,trims=Geo(),Geo(),Geo(),Geo()
    c['影像拟合_m']=[WIDTH,TOP,BAT]
    c['立面分缝']='27 列 3 皮，顶皮为非整高石板。背面板缝及墙芯为构造推定。'
    origin=(X,Y-.5,1.)
    def yface(z):return Y-(z-Z)*BAT/(TOP-Z)
    def hexa(gg,m,u1,u2,z1,z2,fore,back):
        verts=[(X-u,fn(z),z) for fn in (fore,back) for u,z in ((u1,z1),(u2,z1),(u2,z2),(u1,z2))]
        gg.mesh(m,verts,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    hexa(gr,FACESEAL,-WIDTH/2+.018,WIDTH/2-.018,Z+.006,TOP-.012,
         lambda z:yface(z)-.004,lambda z:BACKGROUND+.029)
    # Three visible courses, 27 distinct panels in each course. The repaired
    # panel in the bottom course has a slightly wider perimeter of adhesive.
    bounds=[Z-.004,.797,1.588,TOP-.001]
    rng=random.Random(1692)
    for i in range(27):
        u1=WIDTH*(i/27-.5);u2=WIDTH*((i+1)/27-.5)
        for j in range(3):
            special=(i==11 and j==0)
            seam=.009 if special else .00345
            z0,z1=bounds[j]+seam,bounds[j+1]-seam
            k='一中·替换面板' if special else rng.choices(MOTTLE,weights=(12,3,3))[0]
            cont=rng.uniform(-.0013,.0013)-(.0015 if special else 0.)
            hexa(g,k,u1+seam,u2-seam,z0,z1,lambda z:yface(z)+cont,lambda z:yface(z)-.032)
            rear.box(rng.choice(MOTTLE),X-(u1+u2)/2,BACKGROUND+.016,(z0+z1)*.5,u2-u1-.006,.035,z1-z0)
        capd=TOP-(TOP-.036)
        rear.box(rng.choice(MOTTLE),X-(u1+u2)/2,(FACE+BACKGROUND)*.5,TOP-.015,u2-u1-.005,FACE-BACKGROUND-.004,capd)
    for s in (-1,1):
        for j in range(3):
            z0,z1=bounds[j]+.004,bounds[j+1]-.004
            u=WIDTH*.5*s
            hexa(trims,MOTTLE[1],u-.0175,u+.0175,z0,z1,lambda z:yface(z)-.003,lambda z:BACKGROUND-.002)
    # Repair seal and bottom drip at the junction to the concrete apron.
    for i in range(27):
        x=X+(13-i)*WIDTH/27
        trims.box(LIP,x,Y+.002,Z+.008,WIDTH/27-.007,.018,.014)
        trims.box(COPPER,x,BACKGROUND-.003,Z+.023,WIDTH/27-.005,.023,.032)
    gr.finish('门墙 · 斜背墙芯和嵌缝',c,origin)
    g.finish('绛红石正面 · 三皮二十七列',c,origin,.0016)
    rear.finish('校名墙 · 背面石板与磨边压顶',c,origin,.00185)
    trims.finish('校名墙 · 侧封板和底收口',c,origin,.0012)
    raised_text(c)
    return c


def tiled(w,length,height,cols=None,n=None,z0=.198,cut=None):
    """Individually set stone sheets. Omit complete rectangles at openings."""
    n=n or max(1,round((height-z0)/.604));cols=cols or max(1,round(length/.805))
    dz=(height-z0)/n;du=length/cols
    def rect(j,i):
        x=(j-cols/2)*du
        return x,x+du,z0+i*dz,z0+(i+1)*dz
    for i in range(n):
        for j in range(cols):
            if cut and cut(j,i):continue
            a,b,d,e=rect(j,i)
            w.box(MARBLE,(a+b)/2,-.025,(d+e)/2,b-a-.007,.054,e-d-.006)
    return rect

def cornice(w,L,z):
    w.box(BRUSH,0,-.012,z,L+.064,.168,.071)
    w.box(LOCK,0,-.088,z-.041,L+.087,.021,.023)
    w.box(MARBLE,0,-.071,.174,L-.01,.077,.306)
    w.box(PLINTH,0,-.102,.105,L-.013,.048,.194)

def front_name(c,w,u,ww,h,west):
    """A blue name strip and a modest relief disk. Small distant text stays uninscribed."""
    w.box(LOCK,u,-.104,h,ww+.088,.126,.903)
    panel(w,BLUE,u,-.175,h,ww,.878,.048,.037)
    for sign in (-1,1):w.box(WHITE,u,-.201,h+sign*.376,ww-.018,.009,.018)
    if west:
        w.tag(c,'郸城县公安局',u-ww*.328,-.208,h+.025,ww*.233,.215,WHITE,.019,'hei')
        cc=u-ww*.134
        for r,k,v in ((.273,'brass',-.208),(.232,BLUE,-.217),(.186,'南门 · 勋带红',-.226)):
            w.rod(k,(cc,v+.018,h),(cc,v-.005,h),r,30)
        for q in (-1,1):
            for i in range(7):
                a=.17+i*.307
                w.g.ball('brass',*w.p(cc+q*.222*sin(a),-.223,h-.222*cos(a)),.022,.017,.014,9,4)
        for j in range(4):w.box('brass',cc,-.234,h-.05+j*.036,.161-.024*j,.014,.019)
        w.tag(c,'郸城县第一中学警务室',u+ww*.19,-.211,h,ww*.529,.331,WHITE,.022,'hei')
    else:
        w.tag(c,'郸城县第一中学',u,-.212,h,ww*.67,.378,WHITE,.021,'hei')

def eave_light(w,u,h,dy=.212):
    w.box(BRUSH,u,-.069,h,.097,.051,.123)
    w.rod('trim',(u,-.073,h),(u,-dy,h),.017)
    w.rod('steel',(u,-dy,h),(u,-dy,h-.064),.023)
    x,y,z=w.p(u,-dy,h-.177)
    lathe(w.g,'casing',x,y,[(.103,z+.006),(.106,z+.044),(.089,z+.085),(.049,z+.111),(.031,z+.131)],14)
    w.g.ball('gate_glass',x,y,z+.006,.083,.083,.081,16,8)
    w.g.cyl(LOCK,x,y,z+.007,.105,.017,18)

def louver(w,u,v,z,width,height):
    w.box('vent',u,v,z,width,.061,height)
    nn=round(height/.052)
    for j in range(nn):w.box('trim',u,v-.035,z+height*((j+.5)/nn-.5),width-.041,.055,.013)
    for s in (-1,1):w.box(BRUSH,u+s*(width*.5-.013),v-.032,z,.032,.071,height)



# South faces seen across the plaza, from the independently solved camera in
# u23_009. There is a full-depth opening next to each gate office.
NY,SY=-44.53,-51.116
CY=(NY+SY)*.5
LENGTH=NY-SY
HEIGHT=5.093
TOWER=11.456
SILL=7.393
SQ=3.234
PORT=3.063
WALLW=15.072

def booth_door(c,w,u,width=1.25,ac=False):
    v=.032;bottom=.322
    w.box('door',u,.028,1.536,width+.105,.154,2.434)
    w.box(LOCK,u,-.047,1.523,width+.118,.041,2.428)
    for i in (-1,1):
        d=u+i*(width*.245)
        w.box('darkbid',d,-.069,1.514,width*.491,.039,2.357)
        w.box('glass3',d,-.097,1.877,width*.491-.102,.019,.946)
        for q in (-1,1):
            w.box(LOCK,d+q*(width*.245-.043),-.103,1.52,.039,.029,2.26)
            w.box(LOCK,d,-.105,1.877+q*.469,width*.491-.071,.027,.031)
        arch_h=1.184
        sweep(w.g,'metal',[w.p(u+i*.083,-.072,arch_h+t) for t in (-.144,)]+[
            w.p(u+i*.083,a,arch_h+b) for a,b in ((-.17,-.144),(-.183,-.131),(-.183,.135),(-.171,.148),(-.079,.148))],.012,9)
    for i in range(2):
        w.base('gate_grey',u,-.57+.19*i,Z-.005,width+.445-.056*i,1.212-.389*i,.155*(i+1))
        w.box('cap',u,-1.15+.389*i,.162+.155*i,width+.448-.057*i,.099,.021)
        for j in range(3):w.box(LOCK,u,-1.124+.389*i+.024*j,.1585+.155*i,width+.384-.057*i,.006,.021)
    w.box(MARBLE,u,-.374,2.806,width+.381,.869,.102)
    w.box('trim',u,-.793,2.838,width+.367,.035,.077)
    w.box('light',u,-.447,2.748,.512,.046,.026)
    if ac:Plant(c,'一中 · 门岗').place(w,u,-.039,2.859)

def blue_tower(g,w,xe,sgn,depth,axis):
    """Glazing on the four sides with the bottom course cut to the diagonal stone junction."""
    span=depth
    low=SILL
    def cutoff(u):
        return low+1.341*max(0,min(1,(w.p(u,0,0)[0]-xe)/SQ))
    n=round(span/.824)
    rise=TOWER-SILL
    for j in range(n):
        a=(j/n-.5)*span+.0055;b=((j+1)/n-.5)*span-.0055
        for i in range(3):
            # The first course is triangular at the outer return.
            z1=low+i*rise/3+.011;z2=low+(i+1)*rise/3-.011
            if min(cutoff(a),cutoff(b))>z2-.002:continue
            la=min(z2-.008,max(z1,cutoff(a)));lb=min(z2-.008,max(z1,cutoff(b)))
            vertices=[w.p(u,v,z) for v in (-.083,-.044) for u,z in [(a,la),(b,lb),(b,z2),(a,z2)]]
            g.mesh(DBLUE,vertices,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
        zz=cutoff(a)
        w.base(LOCK,a-.004,-.078,zz,.014,.036,TOWER-zz+.018)
    # Narrow stainless horizontal joints divide the corner glass into three rows.
    for i in range(1,4):w.box(BRUSH,0,-.091,low+rise*i/3,span+.163,.027,.042)
    w.rod(LOCK,(-span/2,-.081,cutoff(-span/2)),(span/2,-.081,cutoff(span/2)),.021,9)
    for k in (-1,1):w.base(LOCK,k*(span/2+.023),-.037,cutoff(k*span/2),.109,.102,TOWER-cutoff(k*span/2)+.034)

def tower(c,g,f,trim,xe):
    x=xe+SQ*.5
    g.base(JOINT,x,CY,HEIGHT-.075,SQ,LENGTH,TOWER-HEIGHT+.049)
    for side in (-1,1):
        for yy in (False,True):
            if yy:
                w=Wall(f,x,NY if side>0 else SY,pi if side>0 else 0)
                span=SQ
            else:
                w=Wall(f,x+side*SQ*.5,CY,side*pi/2)
                span=LENGTH
            n=round(span/.812)
            # Set individual sheets up to the diagonal change from stone to glazing.
            for j in range(n):
                u1=span*(j/n-.5)+.0035;u2=span*((j+1)/n-.5)-.0035
                def height(q):return SILL+(w.p(q,0,0)[0]-xe)*1.341/SQ
                for i in range(7):
                    z0=HEIGHT+.003+i*.574;z1=z0+.568
                    if min(height(u1),height(u2))>=z1:
                        w.box(MARBLE,(u1+u2)*.5,-.025,(z0+z1)*.5,u2-u1,.054,z1-z0)
                    elif max(height(u1),height(u2))>z0:
                        vs=[w.p(u,v,z) for v in (-.052,.002) for u,z in [
                           (u1,z0),(u2,z0),(u2,min(z1,max(z0+.007,height(u2)))),(u1,min(z1,max(z0+.007,height(u1))))]]
                        f.mesh(MARBLE,vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
            blue_tower(trim,w,xe,side,span,yy)
    g.base('roof',x,CY,TOWER-.035,SQ-.121,LENGTH-.108,.05)
    for i in range(4):g.box(LOCK,x+(i-1.5)*SQ/4,CY,TOWER+.017,.018,LENGTH-.124,.009)
    for side in [-1,1]:
        g.base(BRUSH,x+side*(SQ*.5-.051),CY,TOWER-.017,.208,LENGTH+.147,.071)
        g.base(BRUSH,x,CY+side*(LENGTH*.5-.051),TOWER-.018,SQ-.233,.193,.066)
    # Small vents on the roof surface behind the perimeter flashing.
    for k in [-1,1]:
        x0=x+.854;y0=CY+1.827*k
        g.cyl('trim',x0,y0,TOWER+.072,.074,.148,14)
        g.cyl(LOCK,x0,y0,TOWER+.147,.055,.013,14)
        g.cyl(BRUSH,x0,y0,TOWER+.168,.1,.044,14,.051)

def roof_return(g,trim,x,s,inner):
    # Both flanking volumes have a low white roof, capped in russet on their outer part.
    inside=(SQ if s<0 else 0.)
    ww=WALLW-(SQ if s>0 else 0.)
    x0=x+(SQ*.5 if s>0 else 0.)
    g.base('roofedge',x0,CY,HEIGHT-.149,ww-.026,LENGTH-.041,.102)
    g.base('cap',x0,CY,HEIGHT-.061,ww-.031,LENGTH-.1,.045)
    for i in range(1,round(ww/.95)):
        u=x0+ww*(i/round(ww/.95)-.5)
        trim.box('drip',u,CY,HEIGHT-.014,.008,LENGTH-.232,.006)
    for i in (-1,1):
        g.box(MARBLE,x0,CY+i*(LENGTH/2-.075),HEIGHT-.041,ww,.186,.092)
        trim.box(LOCK,x0,CY+i*(LENGTH/2+.036),HEIGHT-.072,ww-.006,.028,.038)
    # Stepped, not pitched. Outer cheek projects beyond the stone facade.
    cap_end=inner+s*(WALLW+.39);cap_width=7.28
    ax=cap_end-s*cap_width/2
    g.base(COPPER,ax,CY,HEIGHT-.027,cap_width,LENGTH+.029,.563)
    g.base('gate_grey',ax,CY,HEIGHT+.532,cap_width-.075,LENGTH-.042,.035)
    g.base(COPPER,cap_end-s*.211,CY,.03,.418,LENGTH+.036,HEIGHT-.039)
    for j in range(8):
        trim.box('seam',ax+(j-3.5)*.849,CY,HEIGHT+.568,.006,LENGTH-.092,.004)
    for k in (-1,1):
        g.box(COPPER,ax,CY+k*LENGTH*.5,HEIGHT+.519,cap_width+.051,.084,.082)
        trim.box(LOCK,ax,CY+k*(LENGTH*.5+.032),HEIGHT+.015,cap_width-.031,.027,.024)
    for k in range(2):
        x1=inner+s*(3.38+k*2.267)
        v=CY+(-1 if k else 1)*1.08
        trim.box('trim',x1,v,HEIGHT+.026,.416,.497,.052)
        trim.box(LOCK,x1,v,HEIGHT+.06,.374,.386,.032)
        for j in range(6):trim.box('steel',x1,v+(j-2.5)*.061,HEIGHT+.084,.37,.025,.021)


def wicket(c,s,inner):
    # Two vertical leaves meeting in the middle, viewed from the campus.
    u=inner+s*(SQ+PORT*.5);v=SY+.187
    g=Geo()
    for k in (-1,1):
        x0=u+k*PORT*.25
        if s>0:
            # East opening has its gates folded back against the returns.
            w=Wall(g,u+k*(PORT/2-.094),v+PORT*.25,k*pi/2)
        else:w=Wall(g,x0,v)
        for j in (-1,1):
            w.base('metal',j*(PORT*.25-.039),0,.044,.063,.07,3.784)
            for h in (.53,2.893):w.rod(LOCK,(j*(PORT*.25-.028),.048,h),(j*(PORT*.25-.028),.048,h+.103),.018,8)
        for z in (.092,1.263,1.434,2.55,3.794):w.box('gate_matte',0,-.001,z,PORT*.5-.084,.059,.048)
        for i in range(9):
            w.base('clearrail',(i-4)*.149,.002,.091,.028,.032,3.70)
        w.box(LOCK,-k*.672,-.045,1.355,.158,.043,.138)
        w.rod('metal',(-k*.67,-.062,1.342),(-k*.67,-.103,1.343),.017)
        w.rod('metal',(-k*.67,-.101,1.343),(-k*.569,-.101,1.343),.013)
        if s<0:
            for h in (.34,2.22,3.38):w.rod('steel',(k*.732,-.044,h),(k*.732,-.044,h+.172),.027)
    g.finish(('东' if s>0 else '西')+'值班房 · 门扇与插销',c,(u,v,1.44))

def booth(parent,s):
    title=('东门房与蓝玻璃塔' if s>0 else '西门房与警务室')
    inner=16.773 if s>0 else -16.357
    x=inner+s*WALLW*.5
    c=group(parent,title,x,CY)
    c['影像依据']='院内反向照片及校园路近照。两侧各有一处约三米宽的透空通道。'
    g,f,mt,trim,r=Geo(),Geo(),Geo(),Geo(),Geo()
    origin=(x,CY,0.)
    arr=inner+s*(SQ+PORT)
    outline=inner+s*WALLW
    # Structural volumes separated by an accessible and lit through-opening.
    for a,b in ((0.,SQ),(SQ+PORT,WALLW)):
        x0=inner+s*(a+b)*.5
        g.base(JOINT,x0,CY,-.023,b-a,LENGTH,HEIGHT-.029)
        g.base(PLINTH,x0,CY,.013,b-a+.093,LENGTH+.106,.277)
    tunnel=inner+s*(SQ+PORT*.5)
    g.base('gate_grey',tunnel,CY,.003,PORT-.036,LENGTH+.061,.058)
    for a0 in (SY,NY):
        g.box('cap',tunnel,a0,.048,PORT-.065,.122,.034)
    g.base(JOINT,tunnel,CY,3.856,PORT+.014,LENGTH-.007,1.195)
    f.base('porcelain',tunnel,CY,3.828,PORT+.036,LENGTH,.057)
    for k in [-1,1]:
        edge=tunnel+k*PORT*.5
        tw=Wall(f,edge,CY,-k*pi/2)
        if s>0:
            tw.box(LOCK,0,-.031,1.98,LENGTH,.052,3.734)
            for j in range(6):
                for h in range(3):
                    tw.box(DBLUE,(j-2.5)*LENGTH/6,-.055,1.966+(h-1)*1.214,LENGTH/6-.015,.017,1.197)
                tw.box('steel',(j-2.5)*LENGTH/6,-.069,3.585,LENGTH/6-.013,.029,.064)
            for q in (1.35,2.589):tw.box('alum',0,-.069,q,LENGTH,.024,.018)
        else:
            tiled(tw,LENGTH,3.834,8,6)
            Wall(mt,edge,CY,-k*pi/2).panes(0,-.103,1.767,2.32,1.341,3,.25,gl='gate_glass')
        trim.box('casing',tunnel,CY+1.52*k,3.79,1.12,.288,.068)
        for a in (-.078,.078):trim.box('light',tunnel,CY+1.52*k+a,3.754,1.046,.086,.012)
        trim.box(LOCK,tunnel+k*(PORT/2-.107),CY,.064,.084,LENGTH-.128,.025)
    # Rear facade. Two metal doors, canopies, condensing unit and different windows.
    for y,a,main in ((SY,0,False),(NY,pi,True)):
        rot=1 if not main else -1
        for aa,bb in ((0,SQ),(SQ,SQ+PORT),(SQ+PORT,WALLW)):
            xx=inner+s*(aa+bb)*.5
            b=bb-aa
            q=Wall(f,xx,y,a)
            if aa==SQ:
                tiled(q,b,HEIGHT,4,2,3.852)
                continue
            if main and s<0 and aa==0:
                tiled(q,b,HEIGHT,4,8)
                q0=Wall(trim,xx,y,a)
                q0.box(BLUE,-1.08,-.085,2.84,.605,.061,.317)
                q0.tag(c,'校园路',-1.08,-.119,2.894,.431,.106,WHITE,.012,'hei')
                q0.tag(c,'9 号',-1.08,-.119,2.774,.277,.096,WHITE,.013,'hei')
                q0.box(BLUE,-1.04,-.088,1.542,.281,.064,1.983)
                q0.tag(c,'警\n务\n室',-1.04,-.127,1.644,.175,.903,WHITE,.018,'hei')
            else:
                tiled(q,b,HEIGHT,4 if aa==0 else 11,8)
            cornice(q,b-.023,HEIGHT-.012)
        w=Wall(mt,inner,y,a);p=Wall(trim,inner,y,a)
        side=rot*s
        if not main:
            booth_door(c,p,s*1.626,1.088,True)
            booth_door(c,p,s*8.205,1.406,False)
            for d,z,width,h in [(10.366,1.833,1.439,1.468),(13.78,2.88,.979,.625)]:
                w.panes(s*d,-.127,z,width,h,2,.31 if h>1 else 0,'trim','gate_glass',True)
            for d in (.159,14.837):eave_light(p,s*d,4.747)
            # Rain return from the low roof including a shoe at paving level.
            p.pipe(s*14.988,-.126,.086,4.927)
            p.box(LOCK,s*14.929,-.119,4.98,.162,.172,.109)
            if s<0:
                p.box(WHITE,-.535,-.119,1.441,.663,.11,2.113)
                p.box('signblue',-.532,-.192,1.328,.551,.049,1.556)
                p.rod('brass',(-.536,-.171,2.216),(-.536,-.211,2.216),.166,18)
                for j in range(8):p.box(WHITE,-.522,-.217,1.75-j*.066,.371-.026*(j%3),.007,.007)
        else:
            if s<0:
                # Blue sign bridges the passage, the outer room has silver mullions.
                front_name(c,p,side*5.815,7.622,4.579,True)
                for d in (1.952,5.219,8.093,12.524):eave_light(p,side*d,4.104)
                w.panes(side*9.021,-.096,2.123,5.264,3.413,5,.281,'steel','gate_glass',False)
                louver(w,side*13.14,-.081,2.177,1.525,1.182)
            else:
                w.panes(side*1.639,-.093,2.00,1.85,1.76,2,.204,gl='gate_glass')
                w.panes(side*9.429,-.104,2.039,5.911,3.534,5,.282,'steel','gate_glass',False)
                eave_light(p,side*.361,4.564)
                eave_light(p,side*10.771,4.274)
                p.box(BLUE,side*.473,-.083,2.81,.753,.065,.41)
                p.tag(c,'校园路',side*.473,-.123,2.907,.541,.112,WHITE,.018,'hei')
                p.tag(c,'9 号',side*.473,-.124,2.729,.33,.132,WHITE,.019,'hei')
            w.door(side*13.877,-.104,.132,1.337,2.698)
            p.base('gate_grey',side*13.877,-.419,Z-.002,1.674,.798,.13)
    # The wall facing the drive. Each side has its own opening and services.
    q=Wall(f,inner,CY,-s*pi/2)
    side=Wall(mt,inner,CY,-s*pi/2)
    p=Wall(trim,inner,CY,-s*pi/2)
    tiled(q,LENGTH,HEIGHT,8,8)
    if s<0:
        side.panes(1.403,-.129,2.236,1.668,2.072,2,.262,'trim','gate_glass')
        p.box('gate_grey',1.391,-.219,1.659,1.596,.51,.087)
        Plant(c,'一中 · 西门岗').place(p,1.364,-.087,1.722)
        sweep(trim,'trim',[p.p(u,v,z) for u,v,z in [(1.87,-.31,2.09),(2.17,-.16,2.27),(2.247,-.094,3.484),(2.342,-.092,4.45),(2.918,-.067,4.876)]],.012,7)
        eave_light(p,-2.879,4.38);eave_light(p,2.816,3.76)
    else:
        side.panes(-1.645,-.118,1.975,1.523,1.823,2,.187,'trim','gate_glass')
        # Framed information board; thin stripes stand for lines too distant to transcribe.
        p.box('trim',1.238,-.092,1.899,2.407,.099,2.299)
        p.box('porcelain',1.238,-.15,1.897,2.345,.034,2.231)
        for r0 in range(3):
            z0=2.694-r0*.68
            p.box(SHEET,1.237,-.168,z0+.106,2.24,.011,.053)
            for k in range(3):
                u=.523+.7*k
                p.box('gate_dark',u,-.169,z0,.34,.012,.046)
                for j in range(7):p.box('vent',u,-.167,z0-.063*(j+1),.566-.021*((2*k+j)%5),.006,.009)
        for u in [-2.85,2.934]:eave_light(p,u,4.474)
        tower(c,g,f,mt,inner)
    out=Wall(mt,outline+s*.409,CY,s*pi/2)
    out.panes(0,-.037,2.085,2.349,1.236,3,.29,'trim','gate_glass')
    out.pipe(2.709,-.068,.051,5.328)
    roof_return(r,trim,x,s,inner)
    grouped(c,title,origin,[('墙体与过洞',g),('银灰石分板',f),('铝合金窗和镜面转角',mt),('标识、门套及机电',trim),('红色翻边平屋面',r)])
    wicket(c,s,inner)
    return c


APRON_W=21.921
APRON_REAR=-36.567
ROAD=-.155
EDGE_LEFT=-32.24
EDGE_RIGHT=32.64
TOPSIDE=-29.948
SLOPE=-32.246

def ramp_height(y):
    return Z if y<=SLOPE else ROAD if y>=TOPSIDE else Z+(ROAD-Z)*(y-SLOPE)/(TOPSIDE-SLOPE)

def apron(parent):
    c=group(parent,'北门 · 前场地坪和排水带',X,-40)
    g,p,liners=Geo(),Geo(),Geo()
    g.base(GREY,(EDGE_LEFT+EDGE_RIGHT)*.5,(APRON_REAR-53)/2,-.262,EDGE_RIGHT-EDGE_LEFT,53+APRON_REAR,.27)
    g.base(GREY,0,(APRON_REAR+SLOPE)/2,-.26,APRON_W*2,SLOPE-APRON_REAR,.268)
    # A genuine step-free dive to the asphalt, with a thinner, inset strip at the toe.
    g.base(LIP,0,(SLOPE+TOPSIDE)/2,-.246,APRON_W*2-.012,TOPSIDE-SLOPE-.015,.057)
    for i in range(28):
        u=APRON_W*(2*i/28-1);v=APRON_W*((2*i+2)/28-1)
        vertices=[(x,y,ramp_height(y) if upper else -.234)
            for upper in (False,True) for x,y in [(u+.002,SLOPE),(v-.002,SLOPE),(v-.002,TOPSIDE),(u+.002,TOPSIDE)]]
        g.mesh(GREY,vertices,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    # Stained poured expansion joints under the passenger barriers.
    for y in (-33.338,-36.538,-40.132,-43.522,-47.733,-51.542):
        ext=APRON_W if y>APRON_REAR else 32.18
        p.box('seam',0,y,.0083,ext*2,.012,.0027)
    for i in range(-7,8):
        xc=X+4.275*i
        y2=SLOPE if abs(xc)<APRON_W else APRON_REAR
        p.box('seam',xc,(y2-52.993)/2,.0086,.009,52.993+y2,.0029)
    # Narrow crossfall and transverse, grey replacement course, visible just behind the barrier.
    for i in range(56):
        xc=-21.42+i*.775
        p.base('grey',xc,-35.836,.005,.771,.203,.01)
        p.box('gate_grey',xc,-35.709,.010,.771,.047,.009)
    for s in (-1,1):
        for j in range(20):
            y=-32.623-j*.579
            x=X+s*8.736
            p.box('gate_grey',x,y,.0086,.282,.572,.007)
            for side in (-1,1):p.box('drip',x+side*.143,y,.011,.011,.572,.0075)
            if j%5==3:
                liners.box('vent',x,y,.0121,.241,.419,.0026)
                for k in range(9):liners.box('metal',x,y+(k-4)*.045,.014,.232,.017,.004)
    # Two cast iron inspection wells. Cast-in lugs, rings, and lifting slots.
    for x,y,rad in ((7.54,-36.411,.354),(4.589,-35.716,.321),(-12.47,-40.994,.353)):
        lathe(liners,'stone',x,y,[(rad+.075,Z-.012),(rad+.072,Z+.004),(rad+.057,Z+.007),(rad-.011,Z+.006),(rad-.024,Z-.014)],38,True)
        lathe(liners,LEAD,x,y,[(rad,Z+.002),(rad,Z+.009),(rad-.014,Z+.016),(rad-.039,Z+.016),(rad-.039,Z+.002)],40,True)
        liners.cyl(LIP,x,y,Z+.007,rad-.018,.011,40)
        liners.cyl('vent',x,y,Z+.012,rad-.046,.007,40)
        for rr in (.096,.16,.239):
            lathe(liners,LEAD,x,y,[(rr,Z+.014),(rr,Z+.019),(rr-.007,Z+.019),(rr-.007,Z+.014)],32,True)
        for k in range(28):
            a=tau*k/28
            for rr in (.193,.253):
                liners.box(LEAD,x+rr*cos(a),y+rr*sin(a),Z+.016,.026,.008,.004,a+.63)
        for d in (-1,1):capbox(liners,'black',x+.122*d,y,Z+.014,.024,.056,.004,.01)
    g.finish('一中门前 · 车行缓坡和整浇面层',c,(0,-40,0))
    p.finish('一中门前 · 锯切缝和浅灰铺装带',c,(0,-38,0))
    liners.finish('一中门前 · 方格雨箅与圆井盖',c,(0,-38,0))

def hoop(g,a,b,side=False):
    arch(g,(YELLOW,DARK),a,b,.443,Z-.002,.042,.105,7,12,5)
    for x,y in [a,b]:
        g.cyl('南门 · 减速带黄',x,y,Z+.008,.065,.023,16)
        for k in (-1,1):
            g.cyl(LOCK,x+k*(.05 if side else 0),y+k*(0 if side else .05),.029,.008,.009,6)

def low_post(g,x,y):
    capbox(g,LEAD,x,y,Z-.002,.379,.412,.054,.051)
    capbox(g,'steel',x,y,Z+.046,.241,.31,.129,.04)
    capbox(g,LEAD,x,y,Z+.156,.149,.187,.656,.025)
    capbox(g,'steel',x,y,Z+.809,.173,.216,.047,.029)
    for a in (-1,1):
        g.box(MARBLE,x+a*.072,y,.501,.018,.114,.446)
        for b in (-1,1):
            g.cyl(LOCK,x+.142*a,y+.153*b,.067,.016,.034,6)

def crowd_lines(g,s):
    x=s*(15.23 if s<0 else 15.617)
    a=-33.348
    for i in range(5):
        y=a-2.666*i
        low_post(g,x,y)
        if i==0:continue
        if i>2:
            points=[(x,y+2.666*j/22,.737+.102*sin(pi*j/22)**2) for j in range(23)]
            sweep(g,BRUSH,points,.022,10)
            for j in range(6):
                t=y+.214+j*.397
                arch(g,'metal',(x,t),(x,t+.365),.711+.087*sin(pi*(t-y)/2.666)**2,.236,.014,.116,6,8)
            g.rod(BRUSH,(x,y,.238),(x,y+2.666,.238),.022,9)
        else:
            for z in (.344,.692):
                g.rod(BRUSH,(x,y,z),(x,y+2.666,z),.041,12)
                for dy in (.124,2.542):
                    g.rod('trim',(x,y+dy-.035,z),(x,y+dy+.035,z),.053,12)
    if s<0:
        # Short accessible rails towards the west side door.
        for i in range(3):
            xx=x-2.643*(i+1);yy=-43.739
            low_post(g,xx,yy)
            for z in (.335,.671):
                g.rod(BRUSH,(xx,yy,z),(xx+2.65,yy,z),.022,10)
            for j in range(7):
                q=xx+.126+.343*j
                arch(g,'metal',(q,yy),(q+.308,yy),.721,.334,.012,.095,5,7)
        for i in range(3):
            xx=x-3.217;yy=-33.575-i*3.066
            low_post(g,xx,yy)
            for z in (.315,.635):g.rod(BRUSH,(xx,yy,z),(xx,yy-3.077,z),.039,10)
        low_post(g,x-3.217,-42.77)
        for z in (.315,.635):g.rod(BRUSH,(x-3.217,-42.77,z),(x-3.217,-43.739,z),.038,9)

def barricade(parent):
    c=group(parent,'北门 · 导向栏和路锥',0,-36)
    g,b=Geo(),Geo()
    for j in range(10):
        x=X+(j-4.5)*1.59163
        hoop(g,(x-.6405,RAIL_Y),(x+.6405,RAIL_Y))
    for s in (-1,1):
        for i in range(7):
            y=-33.453-i*1.577
            xn=X+s*7.976
            hoop(g,(xn,y+.646),(xn,y-.646),True)
        crowd_lines(b,s)
    g.finish('一中 · 黑黄相间防撞弯管及锚栓',c,(X,-34,0))
    b.finish('一中 · 双排低杆及弓形护笼',c,(X,-36,0))
    for i,(x,y,color,a) in enumerate([(7.841,-36.975,DARK,.093),(7.151,-36.698,DARK,.158),(7.643,-35.954,CONERED,-.183),(2.162,-36.202,'ivory',.13)]):
        q=Geo()
        capbox(q,DARK,0,0,0,.361,.361,.039,.045)
        lathe(q,DARK,0,0,[(.161,.03),(.157,.067),(.145,.097),(.049,.671),(.046,.709),(.028,.721),(.016,.716),(.015,.687),(.027,.674),(.122,.081),(.137,.055)],20,True)
        if color!=DARK:
            lathe(q,color,0,0,[(.142,.122),(.059,.614),(.053,.625),(.045,.617),(.134,.119)],24,True)
            for z1 in (.129,.559):
                r1=.1418-(z1-.122)*.169
                lathe(q,WHITE,0,0,[(r1+.002,z1),(r1-.003,z1+.028),(r1-.009,z1+.027),(r1-.003,z1-.005)],20,True)
        sweep(q,DARK,[(.03*cos(pi*j/12),0,.702+.062*sin(pi*j/12)) for j in range(13)],.011,9)
        ob=q.finish('北门 · '+('橡胶路锥' if color==DARK else '反光路锥'),c)
        ob.location=(x,y,Z);ob.rotation_euler.z=a

def folding_yellow(parent):
    c=group(parent,'北门 · 东侧活动拦架',10,-36)
    for i in range(3):
        g=Geo();L=2.965+.374*i
        # Measured A-shaped feet and wheels support an expandable lattice.
        for j in range(5):
            y=L*(j/4-.5)
            for d in (-1,1):
                g.rod(SHEET,(d*.478,y,.114),(d*.039,y,1.492),.0283,9)
                g.box(SHEET,d*.251,y,.136,.492,.042,.043)
                if j in (0,2,4):
                    g.rod(DARK,(d*.462,y-.023,.062),(d*.462,y+.023,.062),.054,13)
                    g.rod(SHEET,(d*.462,y-.032,.062),(d*.462,y+.033,.062),.022,10)
                    g.box(LOCK,d*.462,y-.027,.094,.026,.017,.085)
            g.rod(SHEET,(-.057,y,1.48),(.057,y,1.48),.053,10)
            if j==4:continue
            for k in (0,1):
                t=y+k*L/8
                for s in (-1,1):
                    g.rod(SHEET,(s*.029,t,.171),(s*.029,t+L/8,1.455),.0185,8)
                    g.rod(SHEET,(s*.074,t,1.455),(s*.074,t+L/8,.171),.0185,8)
                for z in (.171,1.453):g.rod(SHEET,(-.081,t,z),(.081,t,z),.027,8)
                g.rod(LOCK,(-.092,t+L/16,.813),(.092,t+L/16,.813),.022,10)
        for z1 in (.17,1.456):g.rod(SHEET,(0,-L/2,z1),(0,L/2,z1),.022,9)
        obj=g.finish('一中 · 移动黄漆伸缩架 %02d'%(i+1),c)
        obj.location=(9.38+1.175*i,-36.393-.351*i,0.)
        obj.rotation_euler.z=(.013,-.027,.041)[i]

def build(parent):
    import joints
    palette();finishes()
    apron(parent);plaque(parent)
    for s in (-1,1):
        booth(parent,s)
        start=(X+WIDTH*.5+.06) if s>0 else (-X+WIDTH*.5+.059)
        end=(16.773 if s>0 else 16.357)-.747
        c=group(parent,('东' if s>0 else '西')+'不锈钢伸缩门',s*(start+end)*.5,DOOR_Y)
        gd.folding(c,s,y=DOOR_Y,start=start,end=end,n=round((end-start)/.431),prefix='一中 · ')
    barricade(parent)
    folding_yellow(parent)
    count=sum(joints.detail(list(c.objects)) for c in parent.children)
    print('一中北门 · 安装定位微调',count,flush=True)
