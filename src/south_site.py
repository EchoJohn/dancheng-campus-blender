"""South campus real-world parcel, boundary fabric, bicycle shelters and service roads."""
from dc import *
from south_base import group,bind
import groundcover
from south_gate import EDGE_LEFT,EDGE_RIGHT,APRON_REAR
from construction import Wall
from craft import sweep,lathe,arch,capbox
import joints
from traffic import park
WEST=-109.51
EAST=109.694
NORTH=APRON_REAR
SOUTH=-373.46
BOUNDARY=[(-100.439,NORTH),(100.942,NORTH),(EAST,-45.32),(EAST,-370.912),(106.998,SOUTH),(-86.178,SOUTH),(WEST,-350.149),(WEST,-45.639)]
from south_rear_lib import ASPH,PATH,PATCH
from south_rear_edge import EAST_OPENINGS
from south_rear_yard import ENTRIES
from south_rear_dorm import Y as DORM_Y
from north_parts import bevel_box
import sitework
WHITE='一中·校界浅灰瓷砖'
DRIP='一中·校界花岗岩压顶'
BAR='一中·校界竖栅灰漆'
STEEL='一中·铁灰拉丝件'
GREEN='一中·墨绿桶体'
CLAY='一中·树池种植土'
SEAL='一中·冷接缝'
BLACK='一中·废旧橡胶'
FILL='一中·水洗石路垫'
# Continuous grades between the 4 boarding courts, the gate and the dining hall.
def palette():
    for k,co,r,mt,base in [
        (WHITE,'DEDEDA',.548,.018,'wall'),(DRIP,'ADACA7',.631,0,'stone'),
        (BAR,'8E9799',.481,.362,'enamel'),(STEEL,'555D5F',.46,.541,'steel'),
        (GREEN,'307562',.552,.061,'paint'),(CLAY,'635741',.892,0,'soil'),
        (SEAL,'4F514D',.81,0,'rubber'),(BLACK,'242626',.71,0,'rubber'),
        (FILL,'A8A6A0',.724,0,'concrete')]:
        mat(k,co,r,mt,.17);bind(k,base)
    if '地面 · 渗水槽' not in MATS:sitework.palette()
    if '树箅 · 墨绿' not in MATS:groundcover.palette()

def field(g,mat,x0,x1,y0,y1,z=.008):
    assert x1>x0 and y1>y0
    g.base(mat,(x0+x1)/2,(y0+y1)/2,-.047,x1-x0,y1-y0,z+.047)

def base(parent):
    c=group(parent,'一中地基',0,-200)
    g=Geo();g.slab('concrete',[(x*.999961,-202+(y+202)*.999961) for x,y in BOUNDARY],-.748,.748)
    g.finish('一中 · 按街角切线收边地基',c,(0,-200,0))

    c['校核说明']='校界为正射估读，西南角斜切，东门连餐厅南墙外横路。'
    for label,pts in (('西便道',[(-109.51,-53),(-106.15,-53),(-106.15,-154.75),(-108.55,-154.75),(-108.55,-348.472),(-85.981,-371.041),(-86.178,-373.46),(-109.51,-350.149)]),
                      ('东便道',[(106.3,-53),(109.694,-53),(109.694,-194.45),(104.239,-194.45),(104.239,-142.8),(106.3,-142.8)]),
                      ('公寓楼侧路',[(105.35,-203),(109.694,-203),(109.694,-369.66),(105.35,-369.66)]),
                      ('南侧铺面',[(-85.981,-371.041),(9.30,-371.041),(9.30,-369.66),(109.694,-369.66),(109.694,-370.912),(106.998,-373.46),(-86.178,-373.46)])):
        g.slab(FILL if label=='南侧铺面' else ASPH,pts,-.041,.049)
    g.finish('一中 · 边沿通道及南端铺面',c,(0,-209,0))
    c=group(parent,'一中生活区主路',15.78,-194.45)
        # Each section stops at an estimated transverse break, instead of stacking large flat sheets.
    field(g,ASPH,12.46,19.779,-194.45,-142.8)
    field(g,FILL,19.779,20.31,-194.45,-158.97)
    field(g,FILL,103.80,104.239,-194.45,-158.97)
    field(g,ASPH,12.46,109.694,-203,-194.45)
    field(g,ASPH,12.46,19.,-369.66,-203.)
    field(g,ASPH,9.30,12.46,-369.66,-334.)
    field(g,FILL,9.3,12.46,-334.,-154.75)
    g.finish('一中 · 餐厅南横路和生活区主干道',c,(35,-221,0))
    g=Geo()
    # A fine saw-cut along the edge, with recessed joints and break-outs at the four gates.
    intervals=[(-334.,EAST_OPENINGS[0][0]-EAST_OPENINGS[0][1]/2)]
    for i,(t,w) in enumerate(EAST_OPENINGS):
        end=EAST_OPENINGS[i+1][0]-EAST_OPENINGS[i+1][1]/2 if i+1<len(EAST_OPENINGS) else -154.75
        intervals.append((t+w/2,end))
    for i,(a,b) in enumerate(intervals):
        n=max(1,round((b-a)/1.021))
        for j in range(n):
            h=(b-a)/n
            g.box('道 · 缘石',12.391,a+h*(j+.5),.015,.138,h-.006,.049)
        n=max(1,round((b-a)/5.104))
        for j in range(n):
            g.box('seam',10.866,a+j*(b-a)/n,.0081,2.858,.016,.0028)
    for a,b in ((-369.66,-338.883),(-332.42,-295),(-288,-250.6),(-243.7,-211.14),(-194,-163.)):
        x0=19.721 if a>-200 else 18.936
        cuts=[(a,b)]
        for t in DORM_Y:
            if a+1.81<t<b-1.81:cuts=[(a,t-1.81),(t+1.81,b)]
        for lo,hi in cuts:
            n=round((hi-lo)/1.125)
            for j in range(n):
                h=(hi-lo)/n
                g.box('道 · 缘石',x0,lo+h*(j+.5),.015,.114,h-.006,.037)
    for j,y in enumerate((-168.821,-187.622,-212.16,-232.74,-255.641,-276.442,-300.815,-320.145,-343.094,-364.261)):
        sitework.grate(g,12.781,y,.009)
        sitework.grate(g,18.609 if j>1 else 19.286,y-.125*j,.009)
    for j in range(5):sitework.grate(g,26.856+j*18.959,-195.075,.009)
    for j in range(7):sitework.grate(g,105.926,-217.987-j*23.821,.009)
    g.finish('一中 · 分段路沿和雨水口',c,(19,-249,0))
    joints.detail(list(c.objects))
    return c


def lid(g,x,y,z=.008,r=.36,a=.2):
    # Cast frame with a rebate, ring of bolt heads, grip ribs and two oblong lifting recesses.
    lathe(g,STEEL,x,y,[(r+.035,z-.023),(r+.035,z-.001),(r+.027,z+.005),
         (r-.011,z+.005),(r-.016,z-.001),(r-.016,z-.022)],36,True)
    g.cyl(SEAL,x,y,z-.008,r-.009,.021,36)
    g.cyl('ironcover',x,y,z+.0012,r-.024,.0076,36)
    for rad in (r-.043,r*.624,r*.284):
        lathe(g,STEEL,x,y,[(rad-.005,z+.004),(rad+.005,z+.003),(rad+.005,z+.008),(rad-.005,z+.008)],36,True)
    for i in range(12):
        t=i*pi/6+a
        k,h=cos(t),sin(t)
        for j in range(2):
            d=.466*r+j*.279*r
            g.box(STEEL,x+d*k,y+d*h,z+.0053,r*.194,.014,.0048,t)
        if i%3==0:g.cyl('metal',x+(r+.009)*k,y+(r+.009)*h,z+.005,.009,.005,6)
        if i==0 or i==6:
            capbox(g,SEAL,x+(r-.087)*k,y+(r-.087)*h,z+.006,.021,.064,.004,.009,t)

def curb_bed(g,x,y,w,d,z=.008):
    g.base(CLAY,x,y,z-.003,w-.159,d-.158,.047)
    for s in (-1,1):
        bevel_box(g,DRIP,x+s*(w-.081)/2,y,z+.045,.083,d-.168,.095,.005)
        bevel_box(g,DRIP,x,y+s*(d-.081)/2,z+.045,w,.083,.095,.005)

def barrel(c):
    g=Geo()
    # A modest green waste bin hangs next to the pitch as in the high-angle photograph.
    lathe(g,GREEN,0,0,[(.183,0),(.196,.035),(.228,.493),(.24,.514),(.24,.565),
                         (.226,.576),(.206,.561),(.173,.061)],22)
    lathe(g,'bin_green',0,0,[(.213,.469),(.233,.472),(.235,.494),(.215,.505)],22,True)
    g.cyl(BLACK,0,0,.099,.178,.084,22)
    for s in (-1,1):
        g.box(GREEN,s*.237,0,.497,.064,.173,.037)
        g.box('steel',s*.218,0,.412,.009,.081,.108)
        g.rod('metal',(s*.221,-.017,.423),(s*.226,-.017,.423),.011,8)
    return g.finish('一中 · 绿色圆桶',c)

def walk(parent):
    c=group(parent,'操场东边悬铃木与树池',10.659,-244.81)
    c['影像说明']='主干刷白、圆桶、护网以南端俯视照片为依据，栽植株数和间距依据正射树冠估算。'
    g,v,p=Geo(),Geo(),Geo()
    R=random.Random(390218)
    trees=[]
    # Keep the walk flush with all gates. The grid follows the fence spacing with occasional skips.
    stops=[(-367.792,-329.375,7),(-320.844,-295.141,5),(-287.184,-251.507,7),
           (-242.703,-204.846,7),(-196.368,-160.086,7)]
    for a,b,n in stops:
        for j in range(n):
            x=10.598+R.uniform(-.074,.112)
            y=a+(b-a)*(j+.114)/(n-.796)+R.uniform(-.31,.31)
            assert all(abs(ym-y)>w/2+1.13 for ym,w in EAST_OPENINGS)
            h=R.uniform(8.761,10.854)
            trees.append((x,y,h))
            tree(c,x,y,h,'plane',.052)
            curb_bed(g,x,y,1.563,1.836)
            for k in range(R.randint(7,13)):
                t=tau*(k+R.random())/12
                u=x+.569*cos(t);w=y+.691*sin(t)
                if R.random()>.234:groundcover.cluster(c,R,u,w,.052,R.uniform(.334,.612),True)
            for k in range(R.randint(12,21)):
                u=R.uniform(.866,2.812)
                t=R.uniform(-1.242,1.242)
                px=x+cos(t)*u;py=y+sin(t)*u
                if px<x+.87 or abs(px-12.413)<.165:continue
                groundcover.drift(v,px,py,.008,R)
    c['悬铃木株数']=len(trees)
    g.finish('一中 · 操场东侧树池条石及土层',c,(10.664,-244,0))
    v.finish('一中 · 侧道及树池旁零星落叶',c,(11.04,-243,0))
    sub=group(parent,'运动场两侧绿桶',-39.26,-244.76)
    proto=None
    for x,y in ((8.84,-258.28),(8.74,-312.67),(8.72,-219.25),(-87.29,-226.12),(-87.46,-278.14)):
        if proto is None:proto=ob=barrel(sub)
        else:ob=dupe(proto,'一中 · 绿色圆桶',sub)
        ob.location=(x,y,.008)
        ob.rotation_euler[2]=R.random()*tau
    # Set the lamps between trunks. Avoid the three playing-field towers and keep the middle clear.
    for i in (0,5,10,15,20,25,30):
        x,y,h=trees[i]
        lamp(c,11.741,(y+trees[i+1][1])/2,0,R.uniform(6.94,7.463))
    loc=group(parent,'一中道路检修井及修补',16,-214)
    for i,(x,y) in enumerate([(16.438,-187.571),(14.37,-240.374),(16.906,-309.772),
                (16.824,-358.884),(32.857,-197.726),(78.282,-200.148),(105.886,-183.244),
                (107.249,-285.231),(-107.891,-97.177),(108.06,-121.173)]):
        lid(p,x,y,r=R.uniform(.319,.381),a=R.random()*.789)
    for x,y,dx,dy in [(16.727,-205.24,3.022,1.019),(14.828,-279.552,2.38,1.244),
                        (14.11,-145.895,1.123,.351),(61.728,-197.784,1.174,1.443)]:
        p.base(PATCH,x,y,-.0013,dx,dy,.0112)
    p.finish('一中 · 井圈提手和后补沥青',loc,(16,-216,0))
    joints.detail(list(loc.objects))


def fence(parent):
    """A low stone plinth and narrow steel pales between the tall, light piers in the field photo."""
    col=group(parent,'一中周界柱墙和竖栅',.423,-36.87)
    col['影像说明']='西界运动场长焦清晰可见白色方柱、立直杆与窄竖栅，其他面沿用该构造。东侧通道、南侧出口形制为估算。'
    p=Geo();g=Geo();w=Geo()
    for m,b,t,d,e in [('stone',-.068,.118,.718,.723),(DRIP,.116,.229,.696,.702),
                      (WHITE,.217,2.542,.604,.616),('cap',2.524,2.603,.641,.652),
                      ('seam',2.594,2.636,.677,.68),(DRIP,2.623,2.749,.789,.791)]:
        bevel_box(p,m,0,0,(b+t)*.5,d,e,t-b,.009)
    for j in range(8):
        for s in (-1,1):
            p.box('grey',0,s*.3078,.291+j*.295,.589,.0028,.006)
            p.box('grey',s*.302,0,.292+j*.295,.0029,.607,.006)
    p.cyl(STEEL,0,0,2.765,.059,.071,9)
    p.cyl('metal',0,0,3.092,.019,.596,8)
    p.cyl('metal',0,0,3.392,.023,.024,8)
    proto=p.finish('一中周界 · 白色方柱',col)
    dl=4.612
    g.base('stone',dl*.5,0,-.047,dl-.671,.305,.247)
    g.base('cap',dl*.5,0,.188,dl-.607,.281,.091)
    for z,h in ((.351,.063),(2.119,.041),(2.254,.082)):
        g.box(BAR,dl*.5,0,z,dl-.568,.078,h)
        for k in (-1,1):
            a=dl*.5+k*(dl*.5-.333)
            g.box(STEEL,a,0,z,.064,.087,h+.044)
            g.rod('trim',(a,-.052,z),(a,.052,z),.01,7)
    for i in range(32):
        x=(dl-.61)*(i+.5)/32+.305
        g.box(BAR,x,0,1.277,.027,.031,2.018)
        g.box('metal',x,0,2.292,.031,.043,.034)
    for k in (-1,1):g.box(BAR,dl*.5+k*(dl*.5-.414),0,1.274,.049,.061,2.063)
    # Thin wires crest the isolated pickets in the oblique photograph.
    for z in (2.973,3.153,3.355):g.rod(STEEL,(.007,0,z),(dl-.007,0,z),.0055,5)
    panel=g.finish('一中周界 · 浅色竖栅',col)
    npanel=npost=0
    def section(name,points):
        nonlocal npanel,npost
        c=collection('一中周界 · '+name,col)
        for (x1,y1),(x2,y2) in zip(points,points[1:]):
            dx=x2-x1;dy=y2-y1
            a=atan2(dy,dx);n=max(1,round(math.hypot(dx,dy)/dl))
            for j in range(n):
                for ob,name,q in ((proto,'一中周界 · 白色方柱',npost),(panel,'一中周界 · 浅色竖栅',npanel)):
                    if q==0:
                        col.objects.unlink(ob);c.objects.link(ob);t=ob
                    else:t=dupe(ob,name,c)
                    t.location=(x1+j*dx/n,y1+j*dy/n,0.)
                    t.rotation_euler[2]=a
                    if ob==panel:
                        t.scale=(math.hypot(dx,dy)/(n*dl),1,1);npanel+=1
                    else:npost+=1
        t=dupe(proto,'一中周界 · 白色端柱',c);t.location=(x2,y2,0.);t.rotation_euler[2]=a;npost+=1
    section('西北转角及运动场西侧',[(-25.196,-44.056),(-25.196,-36.882),(-100.34,-36.882),
            (-109.121,-45.811),(-109.121,-349.892),(-104.542,-354.48)])
    section('东北转角及餐厅东侧',[(25.596,-44.056),(25.596,-36.882),(100.749,-36.882),
            (109.29,-45.614),(109.29,-194.984)])
    section('寝楼东侧及南侧',[(109.29,-202.748),(109.29,-370.601),(106.761,-373.121),
            (19.31,-373.121)])
    section('南侧出口西翼',[(.111,-372.91),(9.207,-373.121)])
    col['分跨']=npanel;col['立柱']=npost
    # The east and south passages are read from aerial pavement breaks. Use quiet sliding rails.
    for label,x,y,a,width in [('东门',109.29,-198.866,-pi/2,7.764),('南门',14.259,-373.121,0,10.103)]:
        c=group(parent,'一中'+label+'（形式估算）',x,y)
        wall=Wall(w,x,y,a)
        t=width*.5
        for i in (-1,1):
            u=(t-.553)*i
            wall.box(STEEL,u,.017,1.082,.192,.219,2.17)
            wall.box('cap',u,.017,2.195,.229,.261,.092)
            wall.box('metal',u,.012,.102,.274,.287,.193)
            wall.box('trim',u,-.108,1.459,.178,.038,.457)
        # Retained partially retracted on the courtyard side of the gate.
        for i in range(2):
            v=.361+i*.127;cen=t-1.823-.463*i;sw=2.683
            for z in (.237,1.761):
                wall.box(BAR,cen,v,z,sw,.069,.074)
            for j in range(19):
                u=cen+(j-9)*(sw-.049)/18
                wall.box(STEEL,u,v,1.043,.029 if j%18 else .055,.032,1.723)
                if j in (0,18):
                    wall.rod(BLACK,(u,v-.055,.105),(u,v+.055,.105),.098,13)
                    wall.rod('metal',(u,v-.061,.105),(u,v+.061,.105),.036,9)
            wall.box('道 · 蓝棚',cen,v-.023,.893,sw-.036,.027,.259)
        for j in range(8):
            u=-3.47+.372*j if a==0 else -2.605+j*.331
            wall.box('steel',u,.117,.006,.235,.092,.015)
        w.finish('一中 · '+label+'门排和导向轮',c,(x,y,0))
        joints.detail(list(c.objects))
    return col

def yard(parent):
    # Summer aerials resolve a second, taller row of crowns just south of each dormitory.
    c=group(parent,'生活院南檐下绿岛及停车',62.1,-245.342)
    R=random.Random(291902)
    g,p=Geo(),Geo()
    for i in range(3):
        y=DORM_Y[i]-9.65-3.814
        for j,x in enumerate((33.037,49.731,56.686,64.909,73.975,94.431,100.08)):
            x+=R.uniform(-.624,.602)
            w=R.uniform(2.031,2.891)
            curb_bed(g,x,y,w,1.952)
            h=R.uniform(6.912,8.526)
            tree(c,x,y+.011,h,'plane' if j%3 else 'round',.052)
            for k in range(5):
                a=k*1.254+R.random()*.22
                groundcover.cluster(c,R,x+cos(a)*w*.303,y+.657*sin(a),.052,R.uniform(.61,.924),True)
            for k in range(14):
                groundcover.drift(p,x+R.uniform(-2.,2.),y-1.26-R.random()*1.124,.008,R)
        # Parked vehicles leave the six-metre paved through route open.
        for j,x in enumerate(((24.09,37.68,60.638,80.62),(27.76,45.467,90.153),(27.192,38.45,80.66))[i]):
            obj=park(c,x+.123*R.random(),y-.42,R.uniform(-.031,.048)+(pi if i%2==0 else 0.),
                     R.choice(('sedan','hatch','suv')),R.choice(('grey','silver','white','white','black')))
            obj.location.z=.008
        for j in range((4,3,5)[i]):
            obj=park(c,68.266+.895*j,y-.61,pi+R.uniform(-.28,.041),
                   R.choice(('bike','ebike','ebike')),R.choice(('white','grey','blue')))
            obj.location.z=.008
    g.finish('一中 · 公寓院树池',c,(62.25,-282.146,0))
    p.finish('一中 · 公寓院树下落叶',c,(62.25,-282.146,0))
    # Thin concrete margins shelter the plantings beside the dormitories' two outer ends.
    c=group(parent,'一中东侧树池',108,-200)
    g=Geo()
    for y in [-62.313,-76.255,-108.266,-136.562,-144.951,-159.561,-170.181,-178.378,
              -216.24,-233.918,-251.907,-272.666,-286.334,-306.732,-324.422,-341.686,-366.88]:
        x=108.274 if y>-142 else 108.012
        curb_bed(g,x,y,1.054,1.556)
        tree(c,x,y,R.uniform(6.08,8.279),'poplar',.052)
    g.finish('一中 · 东墙树池',c,(108,-220,0))

def build(parent):
    palette()
    base(parent)
    walk(parent)
    fence(parent)
    yard(parent)
