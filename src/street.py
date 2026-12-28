"""校园路街景。校内车辆在 08 区，周边为可独立关闭的环境示意。"""
from construction import *
import traffic, random, streetscape
from grounds import tiled
from math import radians as rad, hypot
R=random.Random(325421)
WEST, EAST, SOUTH, NORTH=-138.6,123.7,-21.47,498.3
ROAD=-.155
DECK=-.018
WHITE='道 · 热熔标线'
YELLOW='道 · 分隔线'
PAVE='道 · 透水砖'
TARMAC='道 · 沥青'
SIDE='道 · 缘石'

def palette():
    finishes()
    for key,co,r,mt,gr in [
        (WHITE,'E4E0D2',.7,0,.26),(YELLOW,'DFB446',.58,.08,.44),
        (TARMAC,'55595A',.74,0,.83),(SIDE,'9D9B94',.68,.0,.47),
        ('道 · 绿带','556840',.76,0,.77),('道 · 钢管','BAD0DC',.32,.62,.13),
        ('道 · 蓝棚','326794',.32,.27,.26),('道 · 板缝','5E8197',.34,.48,.15),
        ('道 · 盲道','C1A276',.72,0,.38),('道 · 护栏','E9E5D4',.45,.33,.14),
        ('道 · 站名蓝','235488',.37,.18,.1),('道 · 灯壳','697171',.37,.5,.17)]:
        mat(key,co,r,mt,gr)
    tiled(PAVE,'99938B','A19A92','6F6C64',.612,.351,.0046,.5)

def car(c,x,y,a=0,z=ROAD):
    kind=R.choices(('sedan','suv','hatch'),(52,34,14))[0]
    color=R.choices(('white','grey','black','silver','red','blue'),(45,10,24,12,4,5))[0]
    ob=traffic.park(c,x,y,a,kind,color)
    ob.location.z=z-.001
    return ob

def bike(c,x,y,a=0,z=.006):
    kind=R.choice(['bike','bike','ebike','ebike','ebike'])
    color=R.choices(('white','grey','black','silver','red','blue'),(16,13,24,12,16,19))[0]
    ob=traffic.park(c,x,y,a,kind,color)
    ob.location.z=z-.001
    return ob

def court(c):
    """Parking strips over the wide east-west service courts visible on winter orthophoto."""
    bays=collection('停车位和车辆 · 餐厅以北',c)
    g=Geo()
    for x0,y,n,prob,base,ang in [(-94.6,264.378,43,.80,0,pi),
                                 (-93.47,252.55,17,.62,.009,0),
                                 (49.81,252.55,21,.47,.009,0),
                                 (-28.21,252.55,19,.36,.009,0)]:
        pitch=2.578
        for i in range(n+1):
            x=x0+i*pitch
            g.base(WHITE,x,y,base+.002,.083,5.16,.005)
            if i==n:continue
            for s in (-1,1):
                g.base(WHITE,x+pitch*.5,y+s*2.51,base+.001,pitch-.073,.086,.004)
            if y>263 and min(abs(x+pitch*.5+63.5),abs(x+pitch*.5+12.5))<2.76:continue
            if R.random()<prob:
                car(bays,x+pitch*.5+R.uniform(-.063,.063),y+R.uniform(-.134,.131),ang+R.uniform(-.042,.042)+(pi if R.random()<.11 else 0),base)
    for y in [195.9,201.68,207.82,219.133,224.88,230.572,236.93]:
        car(bays,-39.647+R.uniform(-.13,.11),y,R.choice([0,pi]),.009)
    for x in (-92.374,-78.23,-72.52,-65.77,-44.87,44.91,56.254,79.322,92.712):
        car(bays,x,171.642,pi*.5,.0118)
    g.finish('地坪标线 · 停车位',bays,(0,258.,0))

def sheds(c):
    c=collection('前院 · 蓝色长棚（棚下陈设推测）',c)
    cc=collection('非机动车 · 链接副本',c)
    for side,sign in [(-1,'西'),(1,'东')]:
        g=Geo();h=Geo()
        # long, low blue canopy parallel to the front boundary
        n=10 if side<0 else 11;cx=-64.17 if side<0 else 70.214;cy=1.891;w=54.02 if side<0 else 60.32
        for k in range(n+1):
            x=cx-w*.5+w*k/n
            for z,y1,y2 in [(2.285,-2.791,2.791)]:
                for s in [-1,1]:
                    y=cy+2.218*s
                    g.base('stone',x,y,.011,.275,.277,.178)
                    g.base('trim',x,y,.133,.092,.098,2.301)
                    g.rod('trim',(x,y,1.824),(x+.006,cy+1.434*s,2.469),.039,7)
                    g.rod('trim',(x,cy,z+.32),(x,cy+s*2.811,z),.047,8)
                g.box('trim',x,cy,2.213,.084,5.693,.103)
        for s in [-1,1]:
            points=[]
            for j in range(7):
                u=2.85*j/6
                points.append((cy+s*u,2.692-.381*(u/2.85)**1.63))
            for i,((y1,z1),(y2,z2)) in enumerate(zip(points,points[1:])):
                vs=[(x,y,z+dz) for dz in (-.037,0.) for x,y,z in
                     [(cx-w*.5-.258,y1,z1),(cx+w*.5+.258,y1,z1),(cx+w*.5+.258,y2,z2),(cx-w*.5-.258,y2,z2)]]
                fs=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
                h.mesh('道 · 蓝棚',vs,fs if s>0 else [f[::-1] for f in fs])
                if i in [0,3,5]:g.box('trim',cx,y2,z2-.073,w+.599,.092,.11)
                for j in range(n*2+1):
                    x=cx-w*.5+w*j/(n*2)
                    h.rod('道 · 板缝',(x,y1,z1+.005),(x,y2,z2+.005),.028,6)
            h.box('道 · 板缝',cx,cy+s*2.86,2.264,w+.553,.064,.15)
        for j in range(n):
            t=cx+(j+.5-.5*n)*w/n
            if j in (0,1,n-1):
                for k in range(5):
                    if R.random()<.23:continue
                    bike(cc,t+(k-2)*.918,cy-.213,pi+R.uniform(-.109,.109),0)
            else:
                for s in [-1,1]:
                    if R.random()<.274:continue
                    car(cc,t+s*1.335,cy+R.uniform(-.128,.116),R.choice([0,0,0,pi])+R.uniform(-.026,.026),0)
        g.finish(sign+'车棚 · 钢架',c,(cx,cy,0))
        h.finish(sign+'车棚 · 弧面彩钢板',c,(cx,cy,0))

def roadbed(c):
    g=Geo()
    # Asphalt in the intersections extends under the paved sections and is lower than the sidewalks.
    g.base(TARMAC,-7.7,246.9105,-.639,288.1,519.801,.484)
    for lo,hi in ((-151.75,-111.33),(110.17,136.35)):
        g.base(TARMAC,(lo+hi)/2,SOUTH,-.638,hi-lo,16.96,.483)
    for x,y,w,d in [(-138.6,643.3,22.42,275.),
                    (123.7,643.3,15.41,275.82),
                    (-279.9,-21.47,259.7,16.96),(267.81,-21.47,265.31,16.96),
                    (-279.9,498.3,259.7,13.77),(267.81,498.3,265.31,13.77),
                    (-279.9,256.01,259.7,15.6),(267.81,137.51,265.31,13.46)]:
        g.base(TARMAC,x,y,-.551,w,d,.395)
    # campus-side kerb line. The polygon follows both clipped west corners.
    pts=[(-111.33,-12.99),(110.17,-12.99),(115.991,-7.17),(115.991,485.683),
         (110.26,491.414),(-107.06,491.414),(-127.4,470.47),(-127.4,5.58)]
    alpha=(-7.63-pts[0][1])/(pts[-1][1]-pts[0][1])
    A=(pts[0][0]+(pts[-1][0]-pts[0][0])*alpha,-7.63)
    B=(pts[1][0]+(pts[2][0]-pts[1][0])*5.36/5.82,-7.63)
    g.slab(PAVE,[A,B]+pts[2:],-.339,.321)
    for i,((x1,y1),(x2,y2)) in enumerate(zip(pts,pts[1:]+pts[:1])):
        if i==0:continue
        dx=x2-x1;dy=y2-y1;L=hypot(dx,dy);a=atan2(dy,dx)
        g.base(SIDE,(x1+x2)*.5,(y1+y2)*.5,-.192,L+.13,.201,.181,a)
    for x,y,w,d in [(-153.762,117.15,7.88,253.6),(-153.762,378.8,7.88,214.67),
                     (135.4,61.04,8,135.22),(135.4,318.06,8,343.9),(-6.12,509.54,228.66,8.68)]:
        g.base(PAVE,x,y,-.36,w,d,.341)
    g.finish('四周街巷 · 路缘与人行道',c,(0,239,0))

def stripes(c,link):
    g=Geo(); z=ROAD+.005
    # straight local centre lines. u runs along the roadway, v points left
    def section(x,y,a,lo,hi,width,style='avenue'):
        f=Wall(g,x,y,a)
        L=hi-lo; mid=(lo+hi)/2
        for s in (-1,1):
            f.box(YELLOW,mid,s*.145,z,L,.129,.007)
            f.box(WHITE,mid,s*(width*.5-.458),z,L,.128,.007)
            if style!='narrow':
                cnt=max(1,int(L/7.25))
                for j in range(cnt):
                    f.box(WHITE,lo+L*(j+.5)/cnt,s*3.814,z,min(3.034,L-.1),.139,.007)
            if style=='avenue':
                f.box(WHITE,mid,s*7.361,z,L,.099,.007)
            # straight arrow, oriented for right-hand traffic
            if L>44 and style!='narrow':
                cx=lo+11.4 if s>0 else hi-11.4
                for k in range(2):
                    cy=s*(1.981+k*3.594)
                    shape=[(-1.871,-.125),(.335,-.125),(.105,-.564),(2.215,0),(.105,.564),(.335,.125),(-1.871,.125)]
                    g.slab(WHITE,[f.p(cx-s*u,cy-s*v,0)[:2] for u,v in shape],z-.004,.009)
    for lo,hi in [(-109.72,-29.36),(28.21,103.16)]:section(0,SOUTH,0,lo,hi,16.96,'street')
    # White dashes reach the open section across the two gates. The missing yellow centre
    # paint and the paired transverse repairs are separately visible in t3_000 and t3_007.
    for y,x0 in ((-26.238,3.22),(-18.837,3.22)):
        for i in range(-4,5):
            x=x0+i*7.2
            if not -26.84<x<26.165:continue
            lo=x-1.251;hi=x+1.251
            for a,b in ((-28.,-8.804),(-8.396,8.396),(8.804,27.5)):
                u=max(a,lo);v=min(b,hi)
                if v>u+.178:g.box(WHITE,(u+v)/2,y,ROAD+.0028,v-u,.115,.0061)
    g.finish('校园路 · 行车分道标线',link,(0,SOUTH,0))
    for lo,hi in [(-310,-158),(138,325)]:section(0,SOUTH,0,lo,hi,16.96,'street')
    for lo,hi in [(-285,-159),(-113,14),(46,107),(142,338)]:section(0,NORTH,0,lo,hi,13.77,'narrow')
    for lo,hi in [(-370.58,-43),(1,237.96),(273.97,477.5),(516,702)]:section(WEST,0,pi/2,lo,hi,22.42)
    for lo,hi in [(-4,119.41),(153.25,476.78),(516,701)]:section(EAST,0,pi/2,lo,hi,15.415,'street')
    section(0,256.01,0,-314,-158,15.6,'street')
    section(0,137.51,0,138,311,13.46,'narrow')
    # paired pavement crossings at major road intersections
    def crossing(x,y,normal,span,depth=4.19):
        f=Wall(g,x,y,normal)
        n=max(1,round(span/.949))
        for j in range(n):
            f.box(WHITE,0,(j-(n-1)*.5)*span/n,z+.0007,depth,.463,.007)
        f.box(WHITE,-depth/2-1.03,-span*.257,z,.298,span*.463,.007)
    for x,d in [(WEST,21.524),(EAST,14.445)]:
        for y,dy,wx in [(SOUTH,16.35,16),(NORTH,13.106,14)]:
            for s in (-1,1):
                crossing(x+s*(d/2+7.25),y,pi if s>0 else 0,dy)
                crossing(x,y+s*(wx/2+7.25),-s*pi/2,d)
    for s in [-1,1]:crossing(WEST,256.03+s*12.35,-s*pi/2,21.57)
    g.finish('公园东路 · 校园路 · 标线与排水',c,(0,239,0))

def city_trees(c,link):
    g=Geo();q=Geo()
    for s in [-1,1]:
        for i in range(12):
            for y in [-11.573,-31.504]:
                x=s*(29.695+i*6.788)
                q.base(SIDE,x,y,-.026,1.715,1.688,.061)
                q.base('soil',x,y,-.031,1.53,1.51,.072)
                h=R.uniform(7.33,10.353)
                if y<-20:
                    h=min(h,7.934) if x in (-29.695,29.695) else min(8.92,h)
                    tree(link,x,y,h,'plane',.041)
                else:tree(link,x,y,h,'broad' if i%3 else 'round',.041)
        for x,lo,hi,break0,break1 in [(-125.298,8,469,239,271),(-152.14,1,481,239,271),
                                       (114.35,2,482,482,482),(133.05,1,479,123,148)]:
            if (s<0)!=(x<0): continue
            for i in range(int((hi-lo)/6.7)):
                y=lo+i*6.7+R.uniform(-.436,.436)
                if break0<y<break1:continue
                g.base('道 · 绿带',x,y,-.019,1.71,1.798,.042)
                tree(c,x,y,R.uniform(7.48,12.25),R.choice(['broad','round','broad','poplar']),.023)
        for i in range(14):
            x=s*(6.396+i*7.578)
            if 21<x<40:continue
            for y in [488.977,507.27]:
                g.base('道 · 绿带',x,y,-.028,1.5,1.534,.049)
                tree(c,x,y,R.uniform(6.456,10.77),'round',.023)
    # taller double-arm streetlights with a tapering, powder-coated column
    def lighting(g,x,y,a):
        f=Wall(g,x,y,a)
        g.cyl('道 · 灯壳',x,y,.394,.179,.822,9,.106)
        g.rod('道 · 钢管',(x,y,.719),(x,y,9.176),.096,9,.057)
        for s,l,h in [(-1,2.615,8.684),(1,1.447,7.673)]:
            pts=[(0,.003,h-.344),(0,.255*s,h+.112),(0,.57*s,h+.371),(0,l*s,h+.812)]
            for p,q in zip(pts,pts[1:]):f.rod('道 · 钢管',p,q,.043,7)
            f.box('道 · 灯壳',0,l*s,h+.789,.427,.922,.138)
            f.box('light',0,l*s,h+.714,.335,.838,.034)
    for s in [-1,1]:
        for i in range(3):
            lighting(q,s*(33.468+29.35*i),-12.201,0)
            lighting(q,s*(33.423+29.34*i),-30.926,pi)
    for x,a in [(-126.254,-pi/2),(115.309,pi/2)]:
        for j in range(15):lighting(g,x,17.86+31.51*j,a)
    q.finish('校园路 · 树池和分臂灯',link,(0,SOUTH,0))
    g.finish('行道树树池 · 双臂路灯',c,(0,193,0))

def transport(c,link):
    t=collection('校园路 · 临停与自行车（示意）',link)
    c=collection('路侧车辆 · 区位示意',c)
    for x in [-101,-84.8,-73.514,-65.01,-37.511,44.62,55.7,62.5,81.3,90.14]:
        car(t,x,-28.114,-pi/2+R.uniform(-.024,.024))
    # cyclists cluster under the trees opposite the school
    for sign in [-1,1]:
        for j in range(55):
            x=sign*(23.+j*1.458)
            if R.random()>.61:continue
            if any(abs(x-pos)<1.063 for pos in (-104.6,-65.5,-25.5,33.9,69.4,104.6)):continue
            bike(t,x,-33.621,pi*.932+R.uniform(-.192,.151),-.018)
    for x,y,a in [(-42.61,-15.676,pi/2),(76.88,-16.953,pi/2),(64.47,-24.021,-pi/2),
                  (-85.86,-25.932,-pi/2),(-144.3,53.6,pi),(-132.82,104.36,0),
                  (-133.74,317.93,0),(-141.22,339.31,pi),(-134.33,405.61,0),(-145.16,456.32,pi),
                  (121.18,247.23,pi),(125.68,347.07,0),(121.19,55.8,pi),(128.87,76.117,0),
                  (121.19,15.7,pi),(126.2,413.62,0),(-86.21,501.15,pi/2),(44.74,496.77,-pi/2)]:
        car(t if -30<y<-13 else c,x,y,a)
    for x in (117.89,129.28):
        for i in range(65):
            y=9.86+7.128*i
            if R.random()<.67 or 119.<y<150.:continue
            car(c,x+R.uniform(-.122,.122),y+R.uniform(-.612,.513),pi if x<121 else 0)
    for y in (493.348,503.215):
        for i in range(28):
            x=-101.13+7.329*i
            if R.random()<.48 or 17<x<41:continue
            car(c,x,y,pi/2 if y>498 else -pi/2)

def build():
    palette()
    inside=next((k for k in bpy.data.collections if k.name.startswith('08 ·')),None)
    if inside is None:inside=collection('08 · 校园地面与绿化')
    court(inside);sheds(inside)
    root=collection('09 · 街道和校外环境（示意）')
    import campus_road,south_streets
    link=campus_road.build()
    c=collection('外部道路 · 公园东路和周围街巷',root)
    roadbed(c);stripes(c,link);city_trees(c,link);transport(root,link)
    streetscape.build(link)
    south_streets.build(root)
    # Adjacent blocks are reference massing and are optional in a project containing only the school.
    try: import context_city
    except ModuleNotFoundError: return
    context_city.build(root)
