"""一中南端高层与西南附楼。北窗墙取自球场地面照片，屋顶由两季屋顶轮廓校正。
临公园北路一面及首层深处缺少正立面照片，按屋顶退进与贯通柱网进行推断。
"""
from dc import *
from south_base import group,bind
from construction import grouped,Wall as BasicWall
from faculty_facade import Wall,finishes,SEAL,FLASH,PVC
from faculty_services import Plant
from craft import sweep,lathe,capbox
import joints
E=-.214
W=-85.452
N=-349.075
S=-369.714
MID=(E+W)/2
WIDTH=E-W
MODULE=WIDTH/10
DEEP=N-S
H=3.679
LOBBY=4.853
REDLINE=10.039
PAR=REDLINE+9*H
CORNICE=PAR+1.292
STONE='一中·南端楼暖砂砾面'
WASH='一中·周转楼灰白分隔'
LIGHT='一中·周转楼浅色腰线'
RED='一中·周转楼赭红面砖'
DARK='一中·周转楼深陶色'
CORN='一中·周转楼石墨色檐口'
REVEAL='一中·周转楼洞口'
FLOOR='一中·南端楼人行地坪'
GLASS='一中·南端楼烟灰窗'
GL2='一中·周转楼帘后窗'
FLASHING='一中·高层落水'
TAR='一中·南端上人屋面'
SHADE='一中·南端楼百叶'
GRID='一中·南端楼内装铝格'
PANEL='一中·南端楼褐红檐板'
BASE='一中·底层深色石'
DECK='一中·楼前水泥路'
GLAZE='一中·沿街铺面玻璃'
PALE='一中·周转楼背光玻璃'
SEAM='一中·墙面伸缩缝'

def register():
    finishes()
    from south_school_parts import facing_brick
    for key,color,rough,metal,proto in [
       (STONE,'E3DDCE',.74,.02,'wall'),(WASH,'D3D1C6',.72,.0,'porcelain'),(LIGHT,'EEE9DD',.68,.02,'porcelain'),
       (RED,'974133',.69,.01,'red'),(DARK,'7E332B',.74,.02,'base'),(CORN,'4C4E51',.37,.32,'steel'),
       (REVEAL,'BEBBB3',.71,.01,'wall'),(FLOOR,'A4A4A2',.65,.01,'stone'),(GLASS,'506069',.23,.24,'ds_fog'),
       (GL2,'61797F',.27,.18,'ds_fog'),(FLASHING,'D4D3CA',.43,.12,'enamel'),(TAR,'999487',.74,.02,'roof'),
       (SHADE,'343A3C',.42,.43,'steel'),(GRID,'D6D4C9',.32,.61,'metal'),(PANEL,'713C35',.51,.28,'enamel'),
       (BASE,'4D4242',.44,.07,'gate_dark'),(DECK,'878583',.73,0.,'concrete'),
       (GLAZE,'334956',.24,.32,'teal'),(PALE,'737D7E',.29,.19,'glass'),(SEAM,'8C8680',.63,.03,'rubber')]:
        mat(key,color,rough,metal);bind(key,proto)
        if key in (RED,DARK):facing_brick(key,.233,.063,.0052,world=True)

def heading(g):return Wall(g,E,N,pi)

def zreg(level):return REDLINE+H*level

def grille(w,u,v,z,width,height):
    # Matte metal insert set behind an aluminium angle. Blades are individual strips.
    w.box('glass3',u,v+.034,z,width-.021,.054,height-.018)
    for sign in (-1,1):
        w.box('steel',u+sign*(width-.043)/2,v,z,.043,.077,height)
        w.box('steel',u,v,z+sign*(height-.039)/2,width-.085,.076,.039)
    n=round(height/.103)
    for j in range(n):
        h=z+height*((j+.5)/n-.5)
        w.box(SHADE,u,v-.014,h,width-.062,.066,.041)

def narrowband(w,u,v,z,width,cap=LIGHT):
    w.box(SEAM,u,v-.006,z-.046,width,.026,.044)
    w.box(cap,u,v-.015,z+.017,width+.009,.056,.076)

def windows(w,u,v,z,width,height,rng,n=3,large=False,gl=None):
    # Stagger the sliding leaves, without modelling varying indoor occupancy as characters.
    if gl is None:gl=rng.choices([GLASS,GL2,PALE,'wg_blue','wg_shadow'],[35,21,28,16,4])[0]
    centre=z+height*.5
    w.reveal(REVEAL,u,v+.002,centre,width,height,.165)
    w.panes(u,v+.151,centre,width-.034,height-.02,n,.288 if not large else .322,GRID,
            None if rng.random()<.195 else gl,apron=False,low=.216 if not large else .326)
    w.sill(u,v+.055,z,width-.01)
    w.box(FLASHING,u,v+.022,z+height-.008,width+.028,.117,.038)

def facing(parent):
    """Two distinct families of windows, nine occupied upper levels and three risers."""
    origin=(MID,N,REDLINE)
    c=group(parent,'南端楼 · 球场立面',*origin)
    c['可见依据']='2016 年操场照片与傍晚操场近照。面向操场一侧可辨十组分间，两层红色基座和九层浅色窗墙。'
    c['主檐标高_m']=CORNICE
    c['红色竖带说明']='37 条采样行，九条竖带拟合，第四条加宽。短梯间向西偏置约 0.2 个开间。'
    rng=random.Random(2831)
    for portion in range(2):
        sub=collection(('东' if portion==0 else '西')+'五跨 · 分体窗墙',c)
        body,join,metal,lines=Geo(),Geo(),Geo(),Geo()
        b,win,m,l=map(heading,[body,join,metal,lines])
        for j in range(5*portion,5*portion+5):
            u=(j+.5)*MODULE
            # Red vertical fins remain in the same axis over the two-storey podium.
            if j:
                width=(0,1.372,1.142,1.291,2.134,1.056,1.047,1.303,1.098,1.236)[j]
                m.base(RED,j*MODULE,-.13,REDLINE-.112,width,.326,9*H+.309)
                m.box(DARK,j*MODULE,-.304,REDLINE+.014,width+.04,.065,.152)
                for side in (-1,1):
                    l.base(PANEL,j*MODULE+side*(width/2-.021),-.282,REDLINE+.157,.035,.031,H*9-.081)
            elif not j:
                m.base(LIGHT,.243,-.101,REDLINE,.49,.268,9*H+.095)
            if j==9:m.base(LIGHT,WIDTH-.24,-.124,REDLINE,.48,.31,9*H+.099)
            for storey in range(9):
                z=zreg(storey)
                sill=.705;height=2.212
                apertures=[]
                if j==5:
                    # Broad, blank central stair return. One three-light stair window per landing.
                    apertures=[(u-2.112,z+sill,2.489,height)]
                    win.box(REVEAL,u+1.479,.018,z+H/2,4.175,.068,H-.017)
                else:
                    for side in (-1,1):
                        stair=(j==2 and side<0) or (j==8 and side<0)
                        ww=1.942 if stair else 2.637
                        du=side*(2.112 if stair else 1.995)
                        # Extra reveal beside the wider fourth brick pier.
                        if j==3 and side>0:du-=.154;ww-=.296
                        if j==4 and side<0:du+=.163;ww-=.268
                        apertures.append((u+du,z+sill,ww,height))
                    ul=u+.019
                    apertures.append((ul,z+sill-.041,1.065,height+.086))
                b.infill(STONE,u,.0,z,MODULE,H,apertures,.371)
                for pos,base,width,height0 in apertures:
                    if width<1.1:
                        grille(m,pos,.107,base+height0/2,width-.008,height0)
                        l.box('drip',pos,-.017,base-.013,width+.056,.151,.053)
                    else:windows(win,pos,0,base,width,height0,rng,3 if width>2.2 else 2)
                if j==5:
                    l.box('trim',u-2.12,.099,z+sill+height-.422,.977,.038,.025)
                narrowband(l,u,0,z+sill-.035,MODULE-.035,WASH)
                if j!=5:
                    l.box(WASH,u,-.012,z+sill+height+.043,MODULE-.014,.055,.074)
            b.base(STONE,u,.109,PAR,MODULE,.418,1.045)
            if j not in (5,6):
                l.box(SEAM,u,-.201,PAR+.427,MODULE,.178,.089)
                b.box(CORN,u,-.128,PAR+.78,MODULE+.014,.393,.629)
                l.box(SHADE,u,-.34,PAR+.583,MODULE-.013,.035,.091)
                b.box(CORN,u,-.231,PAR+1.149,MODULE+.018,.933,.144)
                l.box('trim',u,-.696,PAR+1.23,MODULE+.004,.056,.044)
                l.box('steel',u,-.258,PAR+1.261,MODULE+.013,1.029,.064)
            else:l.box(LIGHT,u,-.081,PAR+.176,MODULE,.176,.29)
        grouped(sub,'北立面 · '+('东' if not portion else '西')+'部',origin,
          [('实心窗间墙与檐口',body),('错层推拉窗、窗台坡口',join),('红色竖带与百叶',metal),('收边、腰线和回复缝',lines)])
        joints.detail(list(sub.objects))

def archway(w,u,w0,z=4.0):
    """Visible beam and returns at the deep shadowed ground-floor opening."""
    for sign in (-1,1):
        w.box(DARK,u+sign*(w0-.081)/2,.132,z/2,.126,.626,z)
        w.box(BASE,u+sign*(w0-.093)/2,.133,.224,.136,.631,.43)
    w.box(PANEL,u,.074,z-.102,w0-.208,.592,.245)
    w.box('trim',u,-.224,z-.204,w0+.092,.139,.037)
    for i in range(5):w.box(LOCK,u,-.172,z-.111+i*.021,w0-.223,.136,.018)

LOCK='steel'

def podium(parent):
    c=group(parent,'南端楼 · 深红基座',MID,N,0)
    c['说明']='向北面底层开敞跨根据老照片估读。内部按柱网分隔到院内可见深度。'
    body,frames,pylons,trim,utility=Geo(),Geo(),Geo(),Geo(),Geo()
    b,w,m,l,t=map(heading,(body,frames,pylons,trim,utility))
    rng=random.Random(60480)
    units=Plant(c,'南侧红墙裙')
    for j in range(10):
        u=(j+.5)*MODULE
        for qq in (0,1):
            offset=u+(qq-.5)*MODULE*.5
            narrow=j in (2,8) and qq==0
            # Second-storey three-by-three lights and a narrower stair light.
            ww=1.72 if narrow else 2.47
            h=3.113 if not narrow else 3.036
            if j==5 and qq==1:
                b.base(RED,offset,-.116,LOBBY,MODULE*.5,.553,REDLINE-LOBBY)
                continue
            hole=(offset,LOBBY+.94,ww,h)
            b.infill(RED,offset,-.116,LOBBY,MODULE*.5,REDLINE-LOBBY,[hole],.457)
            windows(w,offset,-.116,hole[1],ww,h,rng,n=2 if narrow else 3,large=True)
            if (j,qq) in ((0,1),(1,0),(3,0),(5,0),(7,1),(8,1),(9,0),(9,1)):
                pos=offset+(.813 if qq else -.77)
                units.place(t,pos,-.162,LOBBY+.195)
                t.box('cap',pos,-.379,LOBBY+.148,1.089,.564,.091)
        openwidth={0:3.802,1:6.876,3:5.705,4:6.906,5:3.69,6:6.9,7:6.772,9:3.942}.get(j,0.)
        du={0:1.633,3:0.,5:-1.651,9:-1.819}.get(j,0.)
        holes=[]
        if openwidth:
            holes.append((u+du,.026,openwidth,4.091))
            archway(m,u+du,openwidth,4.117)
        for s in (-1,1):
            pos=u+s*2.137
            if openwidth and abs(pos-u-du)<openwidth*.5+1.233:continue
            holes.append((pos,.976,2.225,2.482))
            windows(w,pos,-.149,.976,2.225,2.482,rng,n=3,large=True)
            l.box(RED,pos,-.159,.625,3.079,.129,.568)
        b.infill(RED,u,-.149,.015,MODULE,LOBBY-.015,holes,.475)
        # Second-depth support line, unlit back wall and occasional service doors.
        m.base(DARK,u,7.955,.014,MODULE,.316,4.571)
        if j in (0,3,4,6,7,9):
            w.panes(u-.667,7.817,2.072,4.532,2.148,4,.321,GRID,'glass3',False,False)
            w.door(u+2.581,7.835,.103,1.139,2.731)
        m.base(STONE,u,4.016,4.248,MODULE-.014,7.91,.411)
        if openwidth:
            for row in range(2):
                t.box('ivory',u+du,1.799+row*4.,4.195,1.282,.322,.153)
                t.box('light',u+du,1.798+row*4.,4.118,1.162,.264,.023)
        for k in (0,1):
            if k and j!=9:continue
            xx=(j+k)*MODULE
            for yy in (.218,4.321,7.836):
                m.base(RED if yy<2 else WASH,xx,yy,.008,.627,.735,4.444)
                m.base(BASE,xx,yy,.008,.687,.819,.383)
        l.box(DARK,u,-.201,LOBBY-.059,MODULE-.006,.245,.166)
        l.box(PANEL,u,-.37,REDLINE-.075,MODULE-.004,.721,.243)
        l.box(DARK,u,-.236,REDLINE-.303,MODULE-.013,.282,.198)
        l.box('cap',u,-.628,REDLINE+.018,MODULE-.009,.306,.064)
    # A through walkway behind the openings. It is visible from the basketball courts and road.
    body.base(DECK,MID,N-4.075,-.056,WIDTH,8.403,.085)
    for s in (-1,1):
        q=Wall(utility,MID+s*(WIDTH/2-.16),N-4.09,s*pi/2)
        for k in (1.7,1.96):
            q.rod(FLASHING,(-k,.954,.128),(-k,.954,4.305),.071,10)
        q.box(DARK,0,0,4.413,8.101,.542,.446)
    grouped(c,'南端楼 · 底部两层',(MID,N,0),[('底层窗间墙',body),('底层格窗',frames),('进深和承重框架',pylons),('勒脚和陶色线脚',trim),('机电与顶灯',utility)])
    joints.detail(list(c.objects))


def rear(parent):
    c=group(parent,'南端楼 · 公园北路立面',MID,S)
    c['核对状态']='南侧依据屋顶轮廓、道路停车带和北立面开间推演。窗型、裙房和玻璃分格不是逐窗调查结果。'
    g,f,p,r,t=Geo(),Geo(),Geo(),Geo(),Geo()
    b,shop,m,rib,l=(Wall(a,W,S) for a in [g,f,p,r,t])
    # Rear courtyard on the upper floor, approx. 4 m deep for the central three modules.
    for j in range(10):
        u=(j+.5)*MODULE
        b.base(DARK,u,.15,.015,MODULE,.35,REDLINE-.009)
        m.base(BASE,u,-.05,.021,MODULE-.036,.09,.312)
        for q in (-1,1):
            v=u+q*MODULE*.25
            m.box(RED,v+q*(MODULE*.25-.222),-.049,4.619,.523,.31,9.116)
            shop.panes(v,-.094,7.081,3.644,3.016,4,.275,GRID,GL2,False,False,low=.222)
            if (j+q)%3==0:
                shop.panes(v,-.077,2.076,3.636,3.353,4,.251,'steel',GLAZE,False,False)
                for d in (-1,1):
                    rib.box(BRUSH,v+.084*d,-.207,1.516,.028,.034,.456)
                    for e in (-1,1):rib.rod(BRUSH,(v+.084*d,-.125,1.516+e*.215),(v+.084*d,-.211,1.516+e*.215),.013,8)
                m.base('cap',v,-.376,.008,3.782,.74,.181)
            elif (j+q)%4==0:
                grille(shop,v,-.163,1.978,3.665,3.474)
                shop.box('trim',v,-.224,.375,3.636,.116,.083)
            else:
                shop.panes(v,-.082,2.04,3.603,3.336,3,.249,'steel',GLAZE,False,False,low=.13)
            # Unlettered fascia panels instead of invented shops.
            m.box(CORN,v,-.135,4.539,4.211,.261,1.222)
            m.box([PANEL,SHADE,RED,CORN][(j+1)%4],v,-.282,4.52,4.135,.044,1.091)
            l.box(BRUSH,v,-.308,4.004,4.12,.031,.044)
        m.box(PANEL,u,-.182,REDLINE-.191,MODULE-.004,.718,.419)
        l.box('trim',u,-.527,REDLINE+.037,MODULE-.014,.105,.06)
        l.box(CORN,u,-.298,5.261,MODULE-.019,.801,.163)
        l.box('cap',u,-.494,5.367,MODULE-.011,.401,.052)
        m.base(TAR,u,2.533,REDLINE-.059,MODULE-.012,5.078,.11)
        if j in (1,4,7,9):
            rib.pipe(u+2.134,-.313,.291,REDLINE-.5,.044,3.6)
    grouped(c,'公园北路首二层',(MID,S,0),[('实墙',g),('下层橱窗和卷帘',f),('柱脚钢楣',p),('立管和锁舌',r),('檐口压边',t)])
    plant=Plant(c,'南街高层')
    rng=random.Random(527)
    for j in range(10):
        section=collection('临街开间 %02d'%(j+1),c)
        x=W+(j+.5)*MODULE;yy=S+(.941 if j not in (3,4,5) else 5.124)
        g,f,p,r,t=Geo(),Geo(),Geo(),Geo(),Geo()
        b,w,m,v,l=(Wall(a,x,yy) for a in (g,f,p,r,t))
        for a in (-1,1):
            v.base(RED,a*(MODULE*.5-.339),-.102,REDLINE,.651,.362,H*9+.074)
            l.base(PANEL,a*(MODULE*.5-.056),-.265,REDLINE+.061,.046,.061,H*9-.062)
        b.base(WASH,0,.442,REDLINE,MODULE,.169,H*9)
        for k in range(9):
            z=zreg(k)
            apertures=[(2.041*q,z+.612,2.941,2.344) for q in [-1,1]]
            b.infill(STONE,0,0,z,MODULE,H,apertures,.347)
            for u,height,width,high in apertures:
                windows(w,u,0,height,width,high,rng)
                # Shallow rails, weathering ledges and an actual parapet return.
                if j in (0,2,6,7,9):
                    l.box('cap',u,-.195,z+.493,width+.177,.574,.096)
                    l.box(SHADE,u,-.391,z+.616,width+.022,.039,.043)
                    for q in [-1,1]:
                        l.rod('steel',(u+q*(width*.5-.017),-.372,z+.552),(u+q*(width*.5-.017),-.372,z+1.232),.015,7)
                    l.box(BRUSH,u,-.363,z+1.224,width+.014,.036,.035)
                    for n in range(17):l.box('metal',u+width*(n-8)/18,-.383,z+.923,.016,.019,.602)
            if rng.random()<.58:
                m.box('cap',0,-.241,z+.234,1.101,.611,.096)
                plant.place(l,-.039,-.017,z+.298)
            narrowband(v,0,.003,z+.431,MODULE-.054)
        # Returns in the two set-backs.
        if j in (2,6):
            sign=1 if j==2 else -1
            q=Wall(p,x+sign*(MODULE*.5-.039),yy+2.142,sign*pi/2)
            q.base(WASH,0,.145,REDLINE-.118,4.329,.338,PAR-REDLINE+1.312)
            q.pipe(-.623,-.091,REDLINE,PAR-REDLINE+.823,.155,H)
            for i in range(9):narrowband(q,0,-.035,zreg(i)+.422,4.187)
        b.base(WASH,0,.153,PAR,MODULE,.409,1.032)
        v.box(CORN,0,-.128,PAR+.763,MODULE-.009,.366,.621)
        v.box(CORN,0,-.207,PAR+1.137,MODULE-.009,.774,.156)
        v.box('trim',0,-.106,PAR+1.241,MODULE-.023,.84,.064)
        grouped(section,'南端楼南面 %02d'%(j+1),(x,yy,REDLINE),[('窗墙',g),('分格窗',f),('排水和托板',p),('红色肋与挑檐',r),('栏杆',t)])
        joints.detail(list(section.objects))
    joints.detail(list(c.objects))

BRUSH='clearrail'

def returns(parent):
    c=group(parent,'南端楼 · 山墙和雨管',MID,(N+S)/2)
    for sign in (-1,1):
        g,f,p,l=Geo(),Geo(),Geo(),Geo()
        x=W if sign<0 else E
        y=(N+S)*.5
        b,w,v,m=[Wall(a,x,y,sign*pi/2) for a in [g,f,p,l]]
        b.base(RED,0,.199,.008,DEEP,.429,REDLINE-.012)
        # The podium and upper facade do not share the same depth at the street.
        b.base(STONE,sign*.47,.122,REDLINE,DEEP-.925,.312,PAR+1.016-REDLINE)
        m.box(CORN,sign*.415,-.128,PAR+.77,DEEP-.79,.388,.646)
        m.box(CORN,sign*.421,-.199,PAR+1.136,DEEP+.31,.883,.169)
        m.box('steel',sign*.398,-.217,PAR+1.25,DEEP+.356,.941,.067)
        m.box(PANEL,0,-.195,REDLINE-.16,DEEP+.544,.545,.274)
        m.box('cap',0,-.312,REDLINE+.018,DEEP+.616,.416,.082)
        for d in [-6.931,1.527,7.412]:
            t=sign*d
            m.base(WASH,t,-.066,REDLINE,.401,.173,PAR-REDLINE+.42)
            v.pipe(t+.33,-.173,.016,PAR+.369,.138,H)
        for i in range(9):
            z=zreg(i)
            narrowband(m,sign*.478,-.019,z+.669,DEEP-.991)
            for t in [-4.06,3.811]:
                u=sign*t
                w.panes(u,-.069,z+1.797,1.431,1.925,2,.318,GRID,GL2,True,False)
        for j in range(4):
            u=sign*(-7.2+j*4.95)
            w.panes(u,-.092,7.352,2.525,2.948,3,.322,GRID,GLASS,True,False,low=.311)
            if j==1:w.door(u,-.039,.073,1.75,2.764)
            else:grille(w,u,-.093,2.219,1.93,1.944)
        grouped(c,'南端楼'+('东' if sign>0 else '西')+'端',(x,y,0),[('山墙',g),('侧窗',f),('雨管',p),('勒脚和挑檐',l)])
    joints.detail(list(c.objects))

def roof_tops(c,screen,x1,x2,y1,y2,z,edge='高层'):
    """Individual caps protrude above the roof. The sizes of the returns are read from winter shadows."""
    x=(x1+x2)*.5;y=(y1+y2)*.5
    w=x2-x1;d=y2-y1
    b,frames,roof=Geo(),Geo(),Geo()
    b.base(STONE,x,y,PAR-.319,w,d,z-PAR+.318)
    for side in (-1,1):
        q=Wall(frames,x,y+d*side/2,pi if side>0 else 0)
        n=3 if screen else 1
        for j in range(n):
            u=(-5.737,.332,4.596)[j] if screen and side>0 else (j-(n-1)/2)*w/n
            q.panes(u,-.093,z-1.744,2.456 if screen else 1.756,1.965,3 if screen else 2,.327,GRID,GL2,True,False,low=.248 if screen else 0)
        q.box(LIGHT,0,-.02,z-.479,w+.045,.116,.182)
        r=Wall(frames,x+w*side/2,y,side*pi/2)
        if side>0:
            r.door(-.32,-.055,PAR+.158,1.218,2.376)
            r.base(REVEAL,-.321,-.658,PAR-.069,1.476,1.544,.224)
        else:grille(r,.515,-.064,z-1.564,1.647,.947)
        r.pipe(-d/2+.675,-.052,PAR+.043,z-PAR-.091)
    roof.box(CORN,x,y,z-.081,w+.814,d+.669,.228)
    roof.box('steel',x,y,z+.058,w+.848,d+.724,.061)
    roof.base(TAR,x,y,z+.083,w+.414,d+.383,.035)
    for s in (-1,1):
        roof.box(CORN,x,y+s*(d*.5+.256),z+.109,w+.686,.179,.067)
        roof.box(CORN,x+s*(w*.5+.308),y,z+.103,.146,d+.327,.068)
    if screen:
        xx,yy=x+.639,y-.631
        roof.base('stone',xx,yy,z+.103,.971,.98,.733)
        for s in (-1,1):
            a=Wall(roof,xx,yy+s*.49,pi if s>0 else 0)
            grille(a,0,-.05,z+.515,.705,.441)
        roof.box(CORN,xx,yy,z+.846,1.172,1.186,.106)
    grouped(c,'南端楼 · '+edge,(x,y,PAR),[('梯间出屋面',b),('防火门和格窗',frames),('屋顶边梁',roof)])

def roof(parent):
    c=group(parent,'南端楼 · 屋面及三座屋顶间',MID,N-11.,PAR)
    g,m,v,p=Geo(),Geo(),Geo(),Geo()
    outline=[(W,N),(E,N),(E,S+.941),(W+MODULE*6,S+.941),(W+MODULE*6,S+5.124),(W+MODULE*3,S+5.124),(W+MODULE*3,S+.941),(W,S+.941)]
    g.slab('concrete',outline,PAR-.427,.439)
    g.slab(TAR,[(MID+(x-MID)*.9992,N-8.+(y-N+8.)*.997) for x,y in outline],PAR+.009,.058)
    for j,(a,b) in enumerate(zip(outline,outline[1:]+outline[:1])):
        dx=b[0]-a[0];dy=b[1]-a[1]
        length=math.hypot(dx,dy);angle=atan2(dy,dx)
        s,t=dy/length,-dx/length
        x=(a[0]+b[0])*.5;y=(a[1]+b[1])*.5
        m.box(WASH,x+s*.264,y+t*.264,PAR+.55,length-.272,.207,1.078,angle)
        m.box(FLASH,x+s*.248,y+t*.248,PAR+1.144,length-.214,.342,.136,angle)
        v.box('vent',x+s*.671,y+t*.671,PAR+.073,length-1.405,.194,.016,angle)
        v.box(CORN,x+s*.695,y+t*.695,PAR+.077,length-1.573,.077,.014,angle)
    for j in range(30):
        x=W+(j+.61)*WIDTH/30
        lo=S+(5.54 if W+MODULE*3<x<W+MODULE*6 else 1.349)
        v.box(SEAM,x,(N-.478+lo)*.5,PAR+.068,.016,N-lo-.478,.008)
    # A repeated stack over each service duct visible on both map dates.
    for i in range(10):
        for j,y in enumerate((-356.309,-362.229,-367.176)):
            if (i in (4,5,6) and j==0) or (j==2 and 4<=i<=6) or (j==0 and i in (1,7)):continue
            x=E-MODULE*(i+.513)-(1.038 if j==0 and i in (2,8) else 0.)
            z=PAR+.068
            w=.665 if j==1 else .638
            v.base('gate_grey',x,y,z-.012,w+.297,w+.224,.226)
            p.base(WASH,x,y,z+.203,w,w-.056,1.131)
            for q in (-1,1):
                v.box(CORN,x,y+q*(w/2-.019),z+1.047,w-.187,.044,.327)
                for n in range(4):
                    v.box(FLASH,x,y+q*(w/2+.007),z+.907+n*.078,w-.154,.059,.023)
            p.box('cap',x,y,z+1.368,w+.194,w+.14,.135)
            p.box(FLASH,x,y,z+1.432,w+.242,w+.167,.039)
            v.cyl('trim',x+.522,y,z+.431,.069,.873,12)
            v.cyl(CORN,x+.522,y,z+.867,.096,.067,12)
            v.cyl(BRUSH,x+.522,y,z+.921,.147,.063,12,.081)
    # Bonding ring with short stand-offs.
    for j in range(2):
        y=N-.261 if j==0 else S+1.19
        for i in range(26):
            if j and 8<=i<=15:continue
            x=W+.5+(WIDTH-.966)*i/25
            v.cyl(LOCK,x,y,PAR+1.294,.018,.169,7)
            if i<25 and not (j and i==7):v.rod(BRUSH,(x,y,PAR+1.349),(x+(WIDTH-.966)/25,y,PAR+1.349),.015,8)
    grouped(c,'周转楼屋面',(MID,N-9,PAR),[('屋面与找坡',g),('收口',m),('分缝、铝格和接闪带',v),('风道和压顶',p)])
    # Both short penthouses are centred over the stair window just west of the pillar.
    for side,half,name in ((2.198,2.033,'东梯间'),(8.201,2.133,'西梯间')):
        x=E-MODULE*side
        roof_tops(c,False,x-half,x+half,N-9.682,N+.174,CORNICE+1.608,name)
    roof_tops(c,True,E-7*MODULE,E-5*MODULE,N-10.398,N+.166,CORNICE+3.504,'中央凸台')
    joints.detail(list(c.objects))


def annex(parent):
    """Two lower volumes at the cut corner of the plot. The northern canopy can be seen past the track."""
    c=group(parent,'西南切角附楼',-94.4,-352.)
    c['资料等级']='屋面范围、北立面红墙和顶上框架可见。低处门洞、斜面与窗墙分格按影像推测。'
    body,join,trim,roof=Geo(),Geo(),Geo(),Geo()
    H1=9.684
    roofline=[(-103.21,-344.822),(-85.398,-344.822),(-85.398,-363.949),(-89.837,-363.949),(-103.21,-350.184)]
    # The shell leaves the openings to the yard unobstructed for the first few metres.
    body.slab(RED,roofline,4.213,H1-4.315)
    body.slab(DARK,[(a,b-4.116 if i<=1 else b) for i,(a,b) in enumerate(roofline)],.008,4.309)
    north=Wall(body,-85.395,-344.822,pi)
    north.infill(RED,8.908,.035,.008,17.816,4.247,[(2.072,.025,2.881,3.989),(9.542,.025,4.349,3.762)],.511)
    front=Wall(join,-85.395,-344.822,pi)
    for u,width,h in [(2.072,2.881,3.989),(9.542,4.349,3.762)]:
        archway(front,u,width,h+.02)
        front.box(BASE,u,3.992,h*.5,width+.117,.212,h)
        front.base('stone',u,2.076,.004,width+.018,4.213,.027)
        front.box(WASH,u,1.991,h+.076,width+.048,4.116,.195)
        for s in (-1,1):
            front.base(DARK,u+s*(width/2+.112),2.173,.025,.239,3.761,h)
    for u in (4.281,13.538):
        front.door(u,-.089,.091,1.584,2.577)
        front.box(PANEL,u,.023,2.685,1.625,.309,.16)
    for j,(a,b) in enumerate(zip(roofline,roofline[1:]+roofline[:1])):
        dx,dy=b[0]-a[0],b[1]-a[1]
        ln=math.hypot(dx,dy)
        x,y=(a[0]+b[0])*.5,(a[1]+b[1])*.5
        ang=math.atan2(-dy,-dx)
        m=Wall(trim,x,y,ang)
        m.box('cap',0,-.014,H1,ln+.096,.381,.191)
        m.box(LIGHT,0,-.023,H1-.416,ln+.058,.184,.677)
        m.box(PANEL,0,-.069,H1-.892,ln+.034,.257,.198)
        m.box(DARK,0,-.082,4.434,ln+.077,.258,.181)
        if j==1:continue
        q=Wall(join,x,y,ang)
        n=round(ln/4.11)
        if j==4:
            m.base(DARK,0,.179,.016,ln,.388,4.237)
            q.door(-.417,-.081,.104,1.416,2.826)
        elif j==1:pass
        elif j==0:
            for u in (-6.776,7.153):q.pipe(u,-.131,.065,H1-.175)
            for u in (.73,6.994):grille(q,u,-.068,8.166,2.09,.762)
        else:
            for j2 in range(n):
                u=ln*((j2+.5)/n-.5)
                q.panes(u,-.086,6.64,2.37,2.863,3,.305,GRID,GL2,True,False,low=.195)
                if j2==0 and j==3:q.door(u,-.061,.064,1.433,2.975)
                else:grille(q,u,-.061,2.08,2.644,2.966)
            for d in (-ln*.418,ln*.428):q.pipe(d,-.083,.012,H1-.132)
    body.base(RED,-85.555,-346.79,.012,.383,4.108,4.268)
    roof.slab(TAR,[(x*.995-.473,y*.995-1.764) for x,y in roofline],H1-.132,.228)
    x,y=-92.111,-349.413
    roof.base('cap',x,y,H1+.076,5.942,4.117,.234)
    for s in (-1,1):
        for k in (-1,1):roof.base(RED,x+s*2.634,y+k*1.814,H1+.287,.397,.416,2.031)
        roof.box(CORN,x,y+1.85*s,H1+2.16,6.367,.535,.382)
    roof.base(DARK,x,y,H1+2.276,6.834,4.864,.28)
    roof.base('cap',x,y,H1+2.527,6.926,4.944,.112)
    for j in range(2):
        u=-89.415-1.736*j;v=-358.129
        roof.base('stone',u,v,H1+.07,1.157,1.581,.384)
        roof.cyl(LOCK,u,v,H1+.531,.454,.16,24)
        for i in range(-5,6):roof.box('trim',u,v+i*.074,H1+.619,.691,.022,.038)
    grouped(c,'西南角低楼',(-93,-353,0),[('切角红砖墙',body),('门窗与格栅',join),('檐下收边',trim),('上人屋面与方形顶架',roof)])
    joints.detail(list(c.objects))

def paved_area(g,k,a,b,c,d,z=.008):
    assert b>a and d>c
    g.base(k,(a+b)*.5,(c+d)*.5,-.077,b-a,d-c,z+.077)

def forecourt(parent):
    from traffic import park
    c=group(parent,'南端楼 · 车位与楼前场地',-42,-342.)
    g,m=Geo(),Geo()
    # The cut at the far southwest follows the same angle as the annex.
    g.slab(DECK,[(-108.55,-334.0),(9.30,-334.),(9.3,-371.041),(-85.981,-371.041),(-108.55,-348.472)],-.086,.094)
    for x in (-72.944,-49.304,-26.035,-4.113):
        g.box('seam',x,-341.522,.0082,.018,15.005,.0024)
    # Inspection covers and the long strip where the basketball court meets the tower forecourt.
    for j in range(28):
        x=4.816-j*3.386
        g.box('stone',x,-334.209,.008,3.377,.372,.009)
        g.box('seam',x,-334.406,.009,3.37,.018,.008)
        if j%5==1:
            g.box(LOCK,x,-334.204,.013,.912,.325,.008)
            for a in range(17):g.box('trim',x+(a-8)*.052,-334.208,.017,.026,.307,.012)
    # Cars visible beyond the south bend, without blocking the through bays.
    cars=collection('南端楼 · 车辆位置为近似',c)
    rng=random.Random(844)
    for j in range(10):
        x=E-(j+.5)*MODULE
        if j in (0,2,5,8,9):
            for a in (-1,1):
                u=x+a*1.393
                for sign in (-1,1):
                    m.box('paint',u+sign*1.264,-345.557,.009,.082,4.741,.007)
                    m.box('paint',u,-345.557+sign*2.328,.009,2.437,.083,.007)
                    m.box('gate_dark',u+sign*.654,-347.406,.038,.638,.192,.071)
                    m.box('南门 · 减速带黄',u+sign*.654,-347.405,.071,.218,.197,.029)
                if (j,a) in ((0,-1),(5,-1),(8,1)):continue
                ob=park(cars,u,-345.288+rng.uniform(-.12,.12),rng.uniform(-.025,.025),
                    rng.choice(['sedan','hatch','suv']),rng.choice(['white','white','grey','silver','black']))
                ob.location.z=.008
        elif j in (1,4,7):
            ob=park(cars,x+.43,-352.28,0.,'sedan','grey')
            ob.location.z=.029
    for j in range(4):
        ob=park(cars,-100.071+j*1.087,-343.279,-.11+j*.036,'ebike' if j%2 else 'bike','grey' if j%2 else 'blue')
        ob.location.z=.008
    # Two shallow planting beds flank the low building. Keep the main oval fully open.
    for x,y,h in [(-106.84,-343.229,6.015),(-106.51,-337.919,6.471)]:
        base=1.653
        g.base('soil',x,y,.002,base+.031,base+.031,.137)
        for s in (-1,1):
            m.base('gate_grey',x,y+s*base/2,.006,base+.146,.157,.18)
            m.base('gate_grey',x+s*base/2,y,.008,.159,base-.151,.176)
        tree(c,x,y,h,'broad',.139)
    grouped(c,'南端楼前',(-42,-342,0),[('接坡和排水',g),('停车止挡及树池',m)])
    joints.detail(list(c.objects))

def build(parent):
    register()
    c=group(parent,'南端高层与切角附楼',MID,N)
    c['楼名说明']='南端高层，推测为学校资料所提的师生周转楼。用途缺少定位实证。'
    for fn in (facing,podium,rear,returns,roof,annex,forecourt):fn(c)
    return c
