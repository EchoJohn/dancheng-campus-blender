"""Inside the two wings of the north gate at Dancheng No. 1 Middle School.

Two leaf-on/leaf-off plan views fix the different lengths of the blue runs.
A photograph facing the gate shows open parking and constrains the planting
bed at the east booth and the rear bumpers of six white cars.
"""
from dc import *
from south_base import group,bind
from south_public_parts import slab,drain,light
from south_public_clips import clipped
from courtyard_tools import _tube,_yz
import groundcover,traffic

Z=.008
Y=-53.
N=-36.567
REAR=-46.854
RIM=-52.837
YPOST=-49.715
H = '一中·门内钢构'
EDGE = '一中·门内卷边'
PANEL = '一中·门内彩钢'
SEAM = '一中·门内板缝'
GUTTER = '一中·门内排槽'
FLOOR = '一中·门前混凝土地'
PATH='一中·红砖铺地'
TITLE={1:'北门东翼',-1:'北门西翼'}


def finishes():
    # The isolated check does not require building either of the abutting modules.
    if PATH not in MATS:
        from south_public_parts import finishes as apron
        apron()
    if FLOOR not in MATS:mat(FLOOR,'93918C',.77,.03)
    groundcover.palette()
    for k,c,rough,metal,ref in (
        (H,'B7BABC',.452,.492,'metal'),(EDGE,'657E8C',.408,.517,'steel'),
        (PANEL,'35729A',.411,.344,'enamel'),(SEAM,'4F88A8',.386,.312,'enamel'),
        (GUTTER,'768187',.451,.408,'steel'),
        ('一中·门内分界','D4D0B9',.689,.0,'paint'),
        ('一中·门内脚柱','B8B0A0',.75,.0,'concrete'),
        ('一中·门内反光片','CE9842',.56,.01,'paint')):
        mat(k,c,rough,metal);bind(k,ref)


def _side(g,m,s,a,b,y0,y1,z0,z1):
    slab(g,m,*sorted((s*a,s*b)),y0,y1,z0,z1)


def _paving(g,c,s,edge,outer,cut,p,q):
    # The inner slab ends exactly at the gate apron and at the teaching court.
    # Keep the chamfer equation of the external parcel, with no secondary perimeter wall.
    g.slab(FLOOR,[(s*edge,REAR),(s*outer,REAR),(s*outer,N-(outer-cut)),
                  (s*cut,N),(s*edge,N)],-.007,.015)
    _side(g,FLOOR,s,edge,p,Y,REAR,-.007,Z)
    _side(g,PATH,s,p,q,RIM,REAR,-.007,Z)
    _side(g,'一中·广场边',s,p,q,Y,RIM,-.007,Z)
    _side(g,FLOOR,s,q,outer,Y,REAR,-.007,Z)
    for y in (-40.132,-43.522,-47.733,-51.542):
        _side(g,'seam',s,edge+.008,edge+1.11,y-.006,y+.006,.0067,.0096)
    for i in range(16):
        u=edge+4.275*(i+.42)
        if u>cut-.34:break
        _side(g,'seam',s,u-.005,u+.005,-40.875,N-.31,.0069,.0097)
    _side(g,'seam',s,edge+1.19,cut-.166,-40.143,-40.129,.007,.0091)
    g.finish(TITLE[s]+'  /  内车道与车位透水砖、切角接缝',c,(s*68.,-45.33,0))


def _contour(a,b,p,q,off=0):
    # Inner and outer curves have a common centre at each corner. Offset increases
    # the two re-entrant radii and reduces the six convex radii.
    south=-52.373+off;north=-40.824-off;back=REAR+.109+off
    a+=off;b-=off;p-=off;q+=off
    path=[]
    def quarter(x,y,r,start,d):
        for i in range(9):
            t=start+d*i*pi/16
            path.append((x+r*cos(t),y+r*sin(t)))
    r=.777-off
    quarter(a+r,south+r,r,pi,1)
    r=1.151-off
    quarter(p-r,south+r,r,-pi/2,1)
    r=.567+off
    quarter(p+r,back-r,r,pi,-1)
    quarter(q-r,back-r,r,pi/2,-1)
    r=.869-off
    quarter(q+r,south+r,r,pi,1)
    r=1.419-off
    quarter(b-r,south+r,r,-pi/2,1)
    r=1.153-off
    quarter(b-r,north-r,r,0.,1)
    r=.741-off
    quarter(a+r,north-r,r,pi/2,1)
    return path


def _bed(g,c,s,a,b,p,q):
    rims=[[(s*x,y) for x,y in _contour(a,b,p,q,d)] for d in (0.,.165)]
    outer,inner=rims
    g.slab('soil',inner,Z,.094)
    for j,(u,v) in enumerate(zip(outer,inner)):
        prev=outer[j-1];last=inner[j-1]
        n=round(math.dist(u,prev)/1.13) if j%9==0 else 1
        n=max(1,n)
        def blend(p1,p2,f):return (p1[0]+f*(p2[0]-p1[0]),p1[1]+f*(p2[1]-p1[1]))
        for k in range(n):
            f0=k/n;f1=(k+1)/n
            g.slab('cap' if k%5 else '一中·广场边',
                   [blend(prev,u,f0),blend(prev,u,f1),blend(last,v,f1),blend(last,v,f0)],Z,.134)
    g.finish(TITLE[s]+'  /  树池弧角、凹形路缘与种植土',c,(s*67.,-44.,0))


def _plant(c,s,a,b,p,q):
    rng=random.Random(27567+1267*s)
    # A row of clipped crowns follows the sheltered parking; the much taller
    # deciduous row beyond the fence belongs to Campus Road.
    span=b-a
    hedge(c,s*(a+b)*.5,-41.428,span-2.256,.714,.561,.098,'green')
    hedge(c,s*(a+b)*.5,-46.121,span-2.979,.633,.517,.097,'green')
    for i in range(10):
        u=40.398+i*5.934+rng.uniform(-.218,.302)
        y=-43.764+rng.uniform(-.238,.255)
        if i in (2,5,8):
            tree(c,s*u,y+.097,rng.uniform(5.967,6.496),'round' if i==5 else 'broad',.092)
        else:
            clipped(c,s*u,y,rng.uniform(6.28,7.589),.091,True,1.067)
        if i%3==0:
            clipped(c,s*(u+2.597),-42.922,2.163,.098,False,1.024)
        elif i%3==1:
            tree(c,s*(u+2.887),-43.224,3.068,'red',.098)
    for u in (a+2.202,b-1.953):
        tree(c,s*u,-43.459,6.023,'broad',.092)
    # Photograph u23_009 resolves a low burgundy front to the east gate bed,
    # a lime interior, domed and narrow tall shrubs and the clean-stemmed trees.
    hedge(c,s*(a+p)*.5,-51.608,p-a-1.421,.796,.537,.096,'red')
    hedge(c,s*(a+.882),-49.114,.838,4.571,.62,.097,'red')
    hedge(c,s*(p-.922),-49.112,.679,4.478,.626,.094,'red')
    hedge(c,s*(a+p)*.5,-48.946,p-a-2.281,.749,.664,.092,'lime')
    clipped(c,s*(a+1.798),-49.693,2.257,.099,False,1.19)
    clipped(c,s*(a+1.319),-51.174,.971,.101)
    if s>0:
        # Keep the material override on this instance. The shared green source
        # also serves the previously placed court planting and the other wing.
        ob=dupe(c.objects[-1],'一中修剪  /  门旁红叶灌木',c)
        ob.location=(p-1.565,-48.974,.096)
        ob.scale=(2.12,1.974,4.108)
        for slot in ob.material_slots:
            if ' LEAF ' in slot.material.name:
                index=slot.material.name.split(' LEAF ')[1]
                slot.link='OBJECT';slot.material=MATS['photinia LEAF '+index]
    else:
        clipped(c,s*(p-1.659),-48.974,3.414,.096,False,.659)
    clipped(c,s*(a+(p-a)*.499),-47.764,6.127,.096,True,1.026)
    tree(c,s*(p-1.59),-46.752,3.294,'red',.091)
    hedge(c,s*(b+q)*.5,-51.53,b-q-1.711,.812,.64,.092,'red')
    hedge(c,s*(b-.861),-48.074,.768,6.321,.635,.097,'green')
    tree(c,s*(q+(b-q)*.47),-48.877,7.416,'round',.093)
    clipped(c,s*(q+1.069),-48.671,1.511,.1)
    for i in range(88):
        u=a+1.034+(b-a-2.086)*(i+rng.uniform(.09,.879))/88
        if i%5:
            groundcover.cluster(c,rng,s*u,-45.531+rng.uniform(-.192,.19),.102,
                                rng.uniform(.69,1.088),True)
        if i%3:
            groundcover.cluster(c,rng,s*u,-42.049+rng.uniform(-.076,.25),.102,
                                rng.uniform(.897,1.43))
    for i in range(85):
        u=a+1.062+(b-a-2.136)*(i+rng.uniform(.093,.947))/85
        y=rng.uniform(-45.027,-42.49)
        groundcover.cluster(c,rng,s*u,y,.102,rng.uniform(1.112,1.752))
    for i in range(14):
        u=rng.uniform(a+1.055,p-1.168)
        groundcover.cluster(c,rng,s*u,rng.uniform(-51.213,-49.827),.102,rng.uniform(.712,1.134))

def _height(y):
    # Centre ridge, falling towards both long eaves.
    return 3.116-.474*((y-YPOST)/2.676)**2


def _skin(g,m,x0,x1,lo,hi,lift,thick,count=20):
    # Closed bent metal section extruded across the width of a bay.
    ys=[lo+(hi-lo)*i/count for i in range(count+1)]
    _yz(g,m,x0,x1,[(y,_height(y)+lift-thick) for y in ys]+
        [(y,_height(y)+lift) for y in reversed(ys)])


def _support(g,x,j):
    for d in (-1,1):
        y=YPOST+d*2.271
        g.base('一中·门内脚柱',x,y,Z,.282,.306,.159)
        g.base(EDGE,x,y,.167,.237,.235,.022)
        for a in (-1,1):
            for b in (-1,1):
                g.cyl('steel',x+.091*a,y+.089*b,.201,.011,.031,6)
        g.base(H,x,y,.189,.119,.121,_height(y)-.336)
        g.rod(H,(x,y,2.475),(x,YPOST+d*1.854,_height(YPOST+d*1.854)-.155),.02,6)
        g.box(EDGE,x,y,.234,.128,.131,.069)
        g.box('一中·门内反光片',x,y,.647,.123,.125,.052)
        g.box('一中·门内反光片',x,y,.728,.123,.125,.027)
        # Small knee brace leaves over 2.14 m at the edges. Cars pass between posts.
        g.rod(H,(x,y,2.137),(x,y-.768*d,2.475),.048,8)
        for dx in (-.064,.064):
            g.rod(EDGE,(x+.832*dx,y,2.151),(x+1.127*dx,y,2.151),.023,9)
    _skin(g,H,x-.063,x+.063,YPOST-2.694,YPOST+2.694,-.102,.084)
    g.box(H,x,YPOST,2.443,.101,4.662,.113)
    for k in range(-3,4):
        y=YPOST+.618*k
        top=_height(y)-.162
        g.rod(H,(x,y,2.469),(x,y,top),.024,6)
        if k<3:
            q=YPOST+(k+1)*.618
            a,b=(y,q) if k<0 else (q,y)
            g.rod(H,(x,a,2.472),(x,b,_height(b)-.158),.021,6)
    if j%2==0:
        g.base(GUTTER,x,YPOST,2.337,.152,1.146,.06)
        g.base('light',x,YPOST,2.317,.126,1.103,.023)
        for f in (-.513,.513):
            g.box('steel',x,YPOST+f,2.339,.161,.033,.054)


def _drip(g,x,d):
    y=YPOST+2.721*d
    p=YPOST+2.401*d
    path=[(x,p+.126*d,.153),(x,p+.017*d,.216),(x,p,.271),
          (x,p,2.261),(x,p+.021*d,2.32),(x,y-.039*d,2.417),(x,y,2.494)]
    _tube(g,GUTTER,path,[.051]*len(path),10)
    g.cyl('metal',x,y,2.509,.055,.023,10)
    g.cyl('一中·排水',x,y,2.52,.043,.004,10)
    v=(Vector(path[0])-Vector(path[1])).normalized()
    end=Vector(path[0])
    g.rod(EDGE,end-.009*v,end+.005*v,.054,10)
    g.rod('一中·排水',end+.004*v,end+.006*v,.044,10)
    for z in (.277,1.663,2.086):
        g.cyl(EDGE,x,p,z,.056,.038,10)
        g.rod(H,(x,p,z),(x,p-.136*d,z),.013,7)


def _shed(c,s,u0,u1,n):
    span=(u1-u0)/n
    x0,x1=sorted((s*u0,s*u1))
    center=(s*(u0+u1)*.5,YPOST,0.)
    g=Geo()
    for i in range(n+1):
        x=s*(u0+span*i)
        _support(g,x,i)
        if i%3==0 or i==n:
            for d in (-1,1):_drip(g,x,d)
    for k in range(-3,4):
        y=YPOST+k*.881
        g.base(EDGE,center[0],y,_height(y)-.105,u1-u0+.317,.076,.072)
    # Up-turned internal gutter with a separate hem on both sides.
    for d in (-1,1):
        y=YPOST+d*2.721
        g.base(GUTTER,center[0],y,2.482,u1-u0+.428,.176,.021)
        for sign in (-1,1):
            g.base(SEAM,center[0],y+sign*.078,2.503,u1-u0+.417,.018,.124)
            # End stops close the gap between the return hems without extending
            # outside the side flashing.
            x=center[0]+sign*((x1-x0)*.5+.203)
            g.base(EDGE,x,y,2.501,.015,.149,.124)
    g.finish(TITLE[s]+'  /  双跨钢构、斜撑、灯槽、下水和脚板',c,center)
    for i in range(n):
        a=x0+span*i;b=a+span
        _skin(g,PANEL,a-.183 if i==0 else a,b+.183 if i==n-1 else b,
              YPOST-2.676,YPOST+2.676,0.,.036)
        for k in range(8):
            x=a+span*k/8
            _skin(g,SEAM,x-.014,x+.014,YPOST-2.672,YPOST+2.672,.022,.027)
    for x in (x0-.184,x1+.184):
        _skin(g,EDGE,x-.038,x+.038,YPOST-2.711,YPOST+2.711,.018,.169)
    _skin(g,SEAM,x1-.014,x1+.014,YPOST-2.672,YPOST+2.672,.022,.027)
    _skin(g,SEAM,x0-.148,x1+.149,YPOST-.121,YPOST+.121,.029,.034,2)
    ob=g.finish(TITLE[s]+'  /  弧面蓝顶、纵向压条、通长脊盖和端部包边',c,center)
    ob['参考']='Google、Esri 两期图。长度依影像，蓝色薄板、弧度、檩条及雨水槽按同街棚架近似。'


def _car(c,s,u,style,colour,rng):
    ob=traffic.park(c,s*(u+rng.uniform(-.038,.04)),YPOST+rng.uniform(-.145,.161),
                  rng.uniform(-.024,.023),style,colour)
    ob.location.z=Z
    ob['说明']='按门内返拍车位朝向近似摆放，可单独隐藏。'
    return ob


def _stalls(g,c,s,start,stop,number,parking,rng,covered=True):
    du=(stop-start)/number
    for i in range(number+1):
        x=s*(start+i*du)
        # Short T ends rather than a new unverified lane of signage.
        d=.383 if covered and i%2==0 else .891
        g.base('一中·门内分界',x,-52.6625+d*.5,Z,.056,d,.0027)
        if i==number:continue
        u=start+(i+.5)*du
        for j in (-1,1):
            g.base('一中·门内分界',s*u+j*(du*.5-.18),-52.631,Z,.304,.056,.0027)
        if i in parking:
            style,colour=parking[i]
            _car(c,s,u,style,colour,rng)
    label='棚内车位分隔端线' if covered else '露天车位分隔端线'
    g.finish(TITLE[s]+'  /  '+label,c,(s*(start+stop)*.5,YPOST,0.))


def _bikes(g,c):
    # A separate rack keeps the two-wheelers well clear of the covered car bays.
    first=-62.207
    pitch=.882
    n=10
    y=-48.688;cx=first-(n-1)*pitch*.5
    for v in (y-.186,y+.207):
        g.base(GUTTER,cx,v,Z,n*pitch,.063,.014)
    for i in range(n):
        x=first-i*pitch
        for u in (-.107,.107):
            for v in (y-.186,y+.207):
                g.base(EDGE,x+u,v,.021,.074,.079,.023)
                g.cyl(H,x+u,v,.05,.025,.033,10)
            _tube(g,H,[(x+u,y-.182,.033),(x+u,y-.182,.389),
                  (x+u,y-.125,.444),(x+u,y+.159,.444),
                  (x+u,y+.216,.389),(x+u,y+.216,.033)],[.017]*6,7)
    # Retain gaps in the rack. Actual occupants and paint schemes vary by day.
    for i,kind,colour in ((0,'ebike','white'),(2,'bike','grey'),(3,'bike','black'),
                          (5,'ebike','blue'),(7,'bike','silver'),(8,'ebike','red')):
        o=traffic.park(c,first-i*pitch,y-.58,0,kind,colour)
        o.location.z=Z
    g.finish('北门西翼  /  两轮车位、落地架与间隔弯管',c,(cx,y,0))


def build(parent):
    finishes()
    # Positive local u on each wing increases with distance from the gate centre.
    # The extra west strip is pale in the aerials. It remains uncovered here.
    west={0:('hatch','white'),1:('suv','grey'),4:('sedan','silver'),6:('sedan','white')}
    east={i:(kind,'white') for i,kind in enumerate(('suv','sedan','sedan','sedan','sedan','hatch'))}
    east.update({8:('suv','grey'),11:('sedan','silver'),12:('hatch','black'),16:('sedan','white')})
    for s,edge,outer,cut,p,q,u0,u1,n,parking in (
            (-1,32.24,106.15,100.439,39.126,91.503,39.693,60.756,4,west),
            ( 1,32.64,106.30,100.942,41.816,91.769,42.428,89.545,9,east)):
        root=group(parent,TITLE[s]+'棚架与树池',s*68.77,-45.26)
        c=group(root,TITLE[s]+'树带',s*66.43,-43.74)
        g=Geo()
        _paving(g,root,s,edge,outer,cut,p,q)
        _bed(g,c,s,edge+1.206,98.367,p,q)
        _plant(c,s,edge+1.206,98.367,p,q)
        for u in (p-1.054,q+1.252):
            drain(g,s*u,-52.689)
        for u in (43.24,90.868):
            light(g,s*u,-40.525,z=Z,a=pi/2)
        g.finish(TITLE[s]+'  /  侧道双臂灯与路缘泄水箅子',root,(s*68.77,-45.26,0))
        center=s*(u0+u1)*.5
        _shed(group(root,TITLE[s]+'蓝棚',center,YPOST),s,u0,u1,n)
        row=group(root,TITLE[s]+'泊位',s*65.47,YPOST)
        rng=random.Random(37299+s)
        _stalls(g,row,s,u0,u1,2*n,parking,rng)
        if s<0:
            _stalls(g,row,s,71.26,89.745,7,{0:('sedan','grey'),3:('suv','white'),6:('sedan','silver')},rng,False)
            _bikes(g,group(root,'北门西翼两轮车',-66.2,-48.92))
