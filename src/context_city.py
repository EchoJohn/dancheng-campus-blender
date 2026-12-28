"""Non-survey context. Surrounding blocks are subdued, simplified and kept separate."""
from construction import *
import random, math
R=random.Random(202904)
from math import atan2,hypot
templates={}
PARK='城市 · 滨湖绿草'
WATER='城市 · 湖面'
CONCRETE='城市 · 路面'
WALK='城市 · 砂石小径'
CURB='城市 · 石边'
WALL='城市 · 浅色面砖'
ROOF='城市 · 灰屋面'
WIN='城市 · 玻璃'
TRIM='城市 · 窗套'
BLUE='城市 · 蓝灰'
MUTED='城市 · 栗红'
LEAF='城市 · 背景树'

def palette():
    for k,co,r,metal,grain in [
         (WALL,'CCCBC2',.75,0,.35),(ROOF,'73777C',.74,0,.49),(WIN,'5D6B70',.29,.21,.21),
         (TRIM,'ACAFAE',.67,.05,.28),(BLUE,'718895',.56,.04,.29),(MUTED,'9B7062',.78,0,.27),
         (WALK,'BFA88C',.75,0,.56),(CONCRETE,'94948D',.71,0,.7),(CURB,'B6B6B0',.66,.05,.29),
         (PARK,'5A7443',.76,0,.73),(WATER,'325958',.26,.2,.13),
         ('city_lod_0','839076',.76,0,.37),('city_lod_1','A7A498',.76,0,.34),
         ('city_lod_2','797F81',.78,.02,.28),('city_lod_3','949386',.72,.04,.41),
         ('city_f1','475F37',.71,0,.62),('city_f2','657C48',.73,0,.62),
         ('city_f3','3B5539',.76,0,.52),('city_f4','768752',.73,0,.43),
         ('city_earth','868A74',.79,.0,.59),('city_mat','5F695C',.78,0,.56)]:
        mat(k,co,r,metal,grain)
    # Avoid identical concrete finishes on every street block, especially from high viewpoints.
    for key in (CURB,WALL,WIN,'city_lod_2',BLUE):
        m=MATS[key];nt=m.node_tree
        bs=bsdf(m)
        ob=node(nt,'ShaderNodeObjectInfo',-915,552)
        col=node(nt,'ShaderNodeValToRGB',-591,539)
        r=col.color_ramp
        r.elements[0].color=(.73,.73,.715,1)
        r.elements[1].color=(1.032,1.052,1.09,1)
        r.elements.new(.38).color=(1.02,.87,.77,1)
        r.elements.new(.68).color=(.935,.96,.96,1)
        mix=node(nt,'ShaderNodeMixRGB',-212,316,blend_type='MULTIPLY')
        mix.inputs[0].default_value=.97
        nt.links.new(ob.outputs['Random'],col.inputs['Fac'])
        nt.links.new(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
        nt.links.new(col.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    b=bsdf(WATER); nt=MATS[WATER].node_tree
    p=next(a for a in nt.nodes if a.type=='NEW_GEOMETRY')
    n=node(nt,'ShaderNodeTexNoise',-858,-161)
    n.inputs['Scale'].default_value=.86;n.inputs['Detail'].default_value=5.
    bump=node(nt,'ShaderNodeBump',-241,-115)
    bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.174
    nt.links.new(p.outputs['Position'],n.inputs['Vector']);nt.links.new(n.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],b.inputs['Normal'])

def reuse(c,key,name,xyz,fn,a=0,scale=None):
    if key not in templates:
        g=Geo()
        fn(g)
        ob=g.finish(name,c)
        templates[key]=ob.data
    else:
        ob=bpy.data.objects.new(name,templates[key]);c.objects.link(ob)
    ob.location=xyz;ob.rotation_euler.z=a
    if scale is not None:ob.scale=scale
    return ob

def lowtree(c,x,y,h,z=-.096):
    seed=R.randrange(7)
    def make(g):
        rc=random.Random(30001+seed)
        g.rod('soil',(0,0,0),(0,0,.681),.019,6,.015)
        for j in range(11):
            a=2.419*j+rc.uniform(-.27,.27)
            u=.215*rc.random() if j!=10 else 0.
            w=rc.uniform(.139,.237); zz=.546+.258*rc.random()
            m=rc.choice(['city_f1','city_f1','city_f2','city_f2','city_f3','city_f4'])
            cx,cy=u*cos(a),u*sin(a)
            start=len(g.v);sm=len(g.sm)
            g.ball(m,cx,cy,zz,w,1.04*w,w*1.071,7,4)
            del g.sm[sm:]
            for i in range(start,len(g.v)):
                k=rc.uniform(.73,1.19);x0,y0,z0=g.v[i]
                g.v[i]=(cx+(x0-cx)*k,cy+(y0-cy)*k,zz+(z0-zz)*k)
            for k in range(10):
                t=k*2.4;e=rc.uniform(-.64,1.32)
                p=Vector((cx+.75*w*cos(t)*cos(e),cy+.75*w*sin(t)*cos(e),zz+.75*w*sin(e)))
                u0=Vector((cos(t),sin(t),.86*sin(e)))*w*.54
                b=Vector((-sin(t),cos(t),0))*w*.26
                v=Vector((0,0,w*.4))
                g.mesh(rc.choice([m,'city_f1','city_f2','city_f3']),[tuple(q) for q in [p,p+u0*.33-b+v*.4,p+u0+v,p+u0*.33+b+v*.4,p+u0*.39+v*.524]],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
    return reuse(c,('tree',seed),'远景乔木',(x,y,z),make,R.random()*tau,(h,h,h))

def planting(c,x0,y0,x1,y1,spacing=6.28,h=8.45,real=False,variation=.78,z=-.088):
    n=max(1,round(hypot(x1-x0,y1-y0)/spacing))
    for j in range(n):
        v=(j+.5)/n; x=x0+(x1-x0)*v+R.uniform(-variation,variation)
        y=y0+(y1-y0)*v+R.uniform(-variation,variation)
        height=R.uniform(.83,1.224)*h
        if real:tree(c,x,y,height,R.choice(['round','broad','broad','poplar']),z)
        else:lowtree(c,x,y,height,z)

def path(g,points,width=3.,m=WALK,z=-.078):
    # One mitred ribbon following the centreline instead of coplanar overlapping blocks.
    a,b=[],[]
    for j,(x,y) in enumerate(points):
        lo=points[max(0,j-1)];hi=points[min(len(points)-1,j+1)]
        dx=hi[0]-lo[0];dy=hi[1]-lo[1]
        t=width*.5/hypot(dx,dy)
        a.append((x-dy*t,y+dx*t));b.append((x+dy*t,y-dx*t))
    g.slab(m,a+b[::-1],z-.027,.033)

def lake_edge(g,outline,c):
    count=len(outline)
    sign=1 if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(outline,outline[1:]+outline[:1]))<0 else -1
    p=[]
    for i,(x,y) in enumerate(outline):
        a=outline[i-1];b=outline[(i+1)%count];dx=b[0]-a[0];dy=b[1]-a[1]
        t=sign/hypot(dx,dy)
        p.append((-dy*t,dx*t))
    rng=random.Random(289341)
    # Low masonry revetment with site vegetation and a continuous curved walking trail.
    def ribbon(offsets,materials):
        v=[]
        for d,z in offsets:
            v.extend((x+u*d,y+w*d,z) for (x,y),(u,w) in zip(outline,p))
        n=len(offsets)
        for i in range(n):
            j=(i+1)%n
            for k in range(count):
                k2=(k+1)%count
                q=[v[i*count+k],v[i*count+k2],v[j*count+k2],v[j*count+k]]
                g.face(materials[i],q if sign==1 else q[::-1])
    ribbon([(-.15,-.151),(-.15,.184),(.3,.198),(.38,-.153)],[CURB,WALK,CURB,ROOF])
    ribbon([(1.43,-.121),(1.43,-.045),(3.94,-.045),(3.94,-.121)],[CURB,WALK,CURB,ROOF])
    for i,((x,y),(u,w)) in enumerate(zip(outline,p)):
        if i%6==0:continue
        for j in range(3):
            d=rng.uniform(.49,1.084) if j==0 else rng.uniform(4.6,7.6)
            if j==0 and i%4==2:continue
            x1=x+u*d-w*(j-1)*1.574;y1=y+w*d+u*(j-1)*1.574
            if j:
                if x1<-178:lowtree(c,x1,y1,rng.uniform(1.374,4.945),-.089)
            else:
                for b in range(26):
                    a=b*2.4;r=rng.uniform(.04,.4)
                    t=Vector((x1+cos(a)*r,y1+sin(a)*r,-.083))
                    v=Vector((cos(a)*.123,sin(a)*.123,rng.uniform(.31,.99)))
                    edge=Vector((-sin(a)*.045,cos(a)*.045,0))
                    g.face(rng.choice(['city_f1','city_f2','city_f3']),[t-edge,t+edge,t+v])

def slab_block(c,x,y,w,d,floors,style=1,a=0):
    """Simplified residential bars (1), neighbouring school wings (2), and shops (3)."""
    import skyline
    if style in (1,4):return skyline.residential(c,x,y,w,d,floors,a,style==4)
    if style==3:return skyline.storefront(c,x,y,w,d,floors,a)
    # Neighbouring teaching blocks are context only.
    def make(g):
        sh=3.735;top=floors*sh
        g.base(WALL,0,0,-.029,w,d,top+.317)
        g.base(ROOF,0,0,top+.294,w-.415,d-.469,.144)
        g.box(TRIM,0,0,top+.22,w+.517,d+.463,.316)
        n=max(3,round(w/4.34));pitch=(w-.897)/n
        for s in (-1,1):
            g.box(WALL,0,s*(d*.5-.085),top+.56,w+.097,.183,.693)
            g.box(WALL,s*(w*.5-.085),0,top+.56,.18,d-.368,.693)
            g.base(CURB,s*w*.335,d*.258,top+.276,4.31,4.56,2.122)
            g.base(ROOF,s*w*.335,d*.258,top+2.389,4.49,4.75,.165)
            f=Wall(g,0,-s*d*.5,0 if s>0 else pi)
            for j in range(floors):
                h=j*sh
                f.box(WIN,0,-.116,h+sh*.53,w-.864,.147,sh*.566)
                f.box(CURB,0,-.172,h+sh*.647,w-.941,.103,.074)
                if s==1 and j!=floors-1:f.box(MUTED,0,-.081,h+.531,w-1.038,.191,.756)
                f.base(TRIM,0,-.163,h+sh-.327,w-.218,.377,.268)
            for i in range(n+1):
                u=(i-n/2)*pitch
                f.base(WALL,u,-.051,.0,pitch*.169,.51,top-.012)
                if i<n:
                    for t in (.33,.667):
                        f.base(TRIM,u+pitch*t,-.188,.0,.118,.17,top)
            f=Wall(g,s*w*.5,0,s*pi/2)
            for j in range(floors):
                f.box(WIN,0,-.041,j*sh+sh*.544,1.889,.138,1.71)
                f.box(CURB,0,-.132,j*sh+sh*.533,.11,.071,1.737)
            f.box(TRIM,0,-.036,1.23,d-.064,.114,2.497)
    return reuse(c,('block',w,d,floors,style),'周围学校 · 教学体量',(x,y,-.109),make,a)

def land(c):
    g=Geo()
    g.base('city_earth',0,250,-1.741,4900,4900,1.404)
    for x,y,w,d in [(269.24,240.28,268.56,489.71),(-7.11,649.16,254.988,286.8),
                    (-288.55,119.31,273.063,257.6),
                    (-291.19,380.428,278.3,232.127),
                    (266.451,643.94,267.249,276.211),
                    (-288.24,645.03,276.334,277.977)]:
        g.base(CONCRETE,x,y,-.334,w,d,.211)
    # broad lawns and more detailed compounds are above this contextual base
    g.finish('环境地面 · 城市用地',c,(0,200,0))

def west(c):
    g=Geo()
    g.base(PARK,-287.18,384.58,-.17,260.73,237.61,.076)
    g.base(PARK,-179.93,118.743,-.165,44.5,254.7,.08)
    # West lake profile read from public imagery, smoothed with Chaikin corners
    outline=[(-372,459),(-346,472),(-312,466),(-285,449),(-272,431),(-251,446),(-223,471),
            (-191,474),(-185,449),(-189,412),(-193,382),(-199,357),(-209,320),(-236,315),
            (-272,324),(-287,344),(-335,353),(-346,368),(-334,409),(-374,414)]
    for _ in range(2):
        outline=[(a[0]*(1-v)+b[0]*v,a[1]*(1-v)+b[1]*v) for a,b in zip(outline,outline[1:]+outline[:1]) for v in [.22,.78]]
    g.slab(WATER,outline,-.112,.045)
    lake_edge(g,outline,c)
    path(g,[(-173.6+3.46*cos(j*.492),271+j*7.02) for j in range(32)],3.782)
    for k in range(2):
        path(g,[(-181.27+8.15*sin(j*.572+k*pi),-7.22+j*7.035) for j in range(37)],2.362,z=-.065+k*.003)
    for x in [-195.237,-166.66]:
        for y0,y1 in [(3,239),(269,478)]:
            if y0==269 and x<-190:continue
            planting(c,x,y0,x,y1,5.27,9.,True,2.38)
    # Clustered poplar groups, the path and a narrow shore border around the west park
    for j in range(1,len(outline),2):
        x,y=outline[j]
        u=-264+(x+264)*1.08;v=405+(y-405)*1.069
        if -393<u<-179 and 310<v<491:tree(c,u,v,R.uniform(6.273,11.891),R.choice(['poplar','broad','round']),-.085)
    for j in range(32):
        x=-181+R.uniform(-13.,13.);y=R.uniform(5.,241.)
        tree(c,x,y,R.uniform(4.,9.),R.choice(['round','conifer','red','broad']),-.088)
        for i in range(2):
            tree(c,x+R.uniform(-2.8,2.8),y+R.uniform(-1.7,1.7),R.uniform(1.26,2.33),'shrub',-.088)
    planting(c,-159,260,-159,474,5.819,9.6,True,1.61)
    for x in [-249,-343]:
        for y in [23,73,126,178,227]:
            slab_block(c,x,y,74,15.6,R.choice([6,8,10]),1)
            planting(c,x-34,y-15.1,x+35,y-15.1,6.791,8.85)
    for x in [-212,-271,-330]:
        slab_block(c,x,282,54.,17.,4,1)
        planting(c,x-27,305,x+27,305,6.891,10.626)
    g.finish('西侧滨湖绿地和公园步道',c,(-202,249,0))


def south(c):
    # Both campuses now consist of independent measured groups. Only neighbouring plots live here.
    import south_neighbours
    south_neighbours.build(c)


def east(c):
    g=Geo()
    g.base(PARK,189.48,54.286,-.122,98.16,134.02,.059)
    # east frontage at the driving school
    g.base(CONCRETE,174.2,53.12,-.107,48.52,117.12,.075)
    for j in range(5):g.base(CURB,156.42+j*7.691,61.137,-.035,.154,95.71,.01)
    g.base(WALK,295.33,53.74,-.125,112.254,146.4,.055)
    g.base(PARK,242.1,199.5,-.122,199.42,94.07,.061)
    g.base(CURB,266.49,248.12,-.117,201.422,41.58,.076)
    g.base(CURB,244.22,182.991,-.113,51.28,85.594,.081)
    g.base(PARK,258.77,386.594,-.128,53.28,213.84,.061)
    g.base(PARK,177.62,374.864,-.129,75.82,198.78,.04)
    slab_block(c,216.66,48.51,43.03,23.67,3,2)
    slab_block(c,216.74,67.17,75.545,18.19,3,2)
    slab_block(c,276.512,118.68,86.6,12.87,2,3)
    for k in range(3):
        slab_block(c,159.59+k*42.61,117.57,39.84,10.53,2,3)
    for k in range(3):slab_block(c,181.074,329.782+k*38.14,69.8,16.721,5,2)
    slab_block(c,201.059,459.412,71.833,31.386,5,2)
    slab_block(c,168.529,458.691,45.13,13.458,4,2,pi/2)
    slab_block(c,270.47,280.83,177.71,18.672,6,2)
    for j in range(2):
        slab_block(c,302.251,177.588+j*47.23,69.8,16.721,5,2)
    for x in [143.78,227.55,276.8]:
        planting(c,x,288,x,484,5.635,8.278,x<241.,.787)
    for x in [143.553,191.74,239.127]:
        planting(c,x,-2,x,104,5.93,8.955,x<225,1.015)
    for j in range(3):planting(c,147.,316.227+38.1*j,218.069,316.227+38.1*j,5.361,7.425)
    for j in range(3):
        planting(c,147,161.42+j*25.369,215.,161.42+j*25.369,5.128,7.826)
    # Neighbouring track visible beyond the east school, reduced colour and detail
    def track(x,y,r,l):
        return [(x+r*cos(i*pi/40),y+l*.5+r*sin(i*pi/40)) for i in range(41)]+[(x+r*cos(pi+i*pi/40),y-l*.5+r*sin(pi+i*pi/40)) for i in range(41)]
    g.slab(MUTED,track(344.87,389.876,38.481,75.81),-.136,.067)
    g.slab(PARK,track(344.87,389.876,29.18,75.81),-.103,.081)
    g.base(CURB,194.,220.85,-.09,72.194,31.38,.07)
    g.finish('东侧教学区与训练场 · 体量参考',c,(217,224.,0))

def north(c):
    g=Geo()
    g.base(PARK,1,650,-.157,224.5,227.5,.064)
    for j,(x,w,n) in enumerate([(-76.353,74.,7),(-5.181,58.,7),(72.823,62.,7),
                               (172.881,65.,7),(241.862,65.,7),(315.,72.,7),(-199,74.,7),(-278,74.,7)]):
        slab_block(c,x,524.838,w,14.5,n,1)
        slab_block(c,x,514.937,w-.414,8.252,2,3)
        slab_block(c,x,568.036,w-.842,15.212,n,1)
        planting(c,x-w*.496,542.467,x+w*.496,542.467,5.55,7.66,False,.64)
        planting(c,x-w*.49,552.771,x+w*.49,552.771,5.96,8.07,False,.79)
    for j in range(3):
        for k,x in enumerate([-246.,-169,-82,0,78.,172.,251.,327.]):
            h=[9,13,12,15,11,10,14,15][(k+3*j)%8]
            slab_block(c,x+[-1.66,5.11,-3.09][j],621.+58.181*j+(k%3)*3.1,49.757 if j==0 else 42.624,19.525,h,1)
            planting(c,x-25.3,602+58.181*j,x+25.3,602+58.181*j,6.534,10.122)
        g.base(CONCRETE,-2,590+j*58,-.098,233.5,8.198,.034)
    g.finish('北侧居住区 · 体量参考',c,(0,583.,0))

def distance(c):
    # A muted low-detail skyline for the perspective cameras
    g=Geo()
    for i in range(-9,10):
        for j in range(-8,12):
            x=i*82.14+R.uniform(-10.,10.)
            y=j*92.57+153.72+R.uniform(-13.,13.)
            if -439<x<454 and -910<y<790:continue
            if -726<x<-404 and y<-354:continue
            if R.random()<.21:continue
            f=R.choices([4,6,7,10,15,19],[15,30,18,19,14,4])[0]
            w,d=(47.24,21.28) if f>9 else (55.467,16.74)
            slab_block(c,x,y,w,d,f,4)
            if R.random()>.485:slab_block(c,x+R.uniform(-4,4),y+43.724,55.467,16.74,R.choice([4,6,7]),4)
    for i in range(-4,6):
        x=431.8+i*94.72
        if x<401:continue
        g.base('city_mat',x,205.,-.348,10.41,1587.3,.032)
        for k in range(13):
            y=-303.41+k*95.36
            g.base('city_lod_0',x-9.3,y,-.34,6.51,82.22,.041)
    for x in [-308,-181.77,-38.91,93.71,255.6,391.44,529.62,694.31]:
        for i in range(3):
            if x>401:planting(c,x,-96.+i*152,x,51.+i*152,9.22,10.72)
    # Distant neighbourhoods, beyond the detailed environmental blocks.
    r=random.Random(438725)
    for side in (-1,1):
        for i in range(15):
            x=side*(817+i*86.81)
            for j in range(18):
                y=-816+j*123.71
                if r.random()<.22:continue
                h=r.choices([6,14,19,31,44,56,73],[11,28,29,18,10,4,2])[0]
                w=r.uniform(21.47,59.68);d=r.uniform(14,29)
                g.base(r.choice(['city_lod_1','city_lod_2','city_lod_3']),x+r.uniform(-11.36,10.17),y+r.uniform(-26.17,21.3),-.37,w,d,h)
    for j in range(12):
        x=-905.+j*166.01
        for i in range(5):
            y=1101.+i*85.27+R.uniform(-31.3,42.1)
            h=R.uniform(10,34)
            g.base(R.choice(['city_lod_1','city_lod_2','city_lod_3']),x+R.uniform(-43,31),y,-.4,R.uniform(34,74),R.uniform(12,24),h)
    for i in range(22):
        x=-868+i*83.31
        for j in range(11):
            y=-590-j*92.93
            if -739<x<746 and j<6:continue
            if r.random()<.184:continue
            h=r.choices([4,9,21,38,53,72],[12,31,33,13,9,2])[0]
            g.base(r.choice(['city_lod_1','city_lod_2','city_lod_3']),x+r.uniform(-9.7,12.3),y+r.uniform(-22.4,31.7),-.38,r.uniform(32,63),r.uniform(15,31),h)
    g.finish('天际轮廓 · 远景' ,c,(0,1200,0))
    import south_horizon
    south_horizon.build(c)

def build(root):
    import skyline
    if WALL not in MATS:palette();skyline.palette()
    c=collection('近邻地块 · 示意体量',root)
    land(c)
    for key,name,fn in [('西','公园及湖面',west),('南','公园、林带与相邻街坊',south),('东','相邻学校',east),('北','沿街商铺与住宅',north)]:
        fn(collection('环境 · '+key+'侧'+name,c))
    distance(collection('环境 · 远景轮廓',root))
    haze(collection('环境 · 远处空气透视',root))


def haze(root):
    # Clean Rayleigh aerial perspective. Preserves crisp campus contrast while softening distant skyline.
    for name,density,areas in [
        ('远景 · 空气透视',.00112,[(-2380,-2160,-376,2260),(264,-2160,2380,2260),
                                    (-375.99,552.2,263.99,2260),(-375.99,-2160,263.99,-453)]),
        ('近景 · 天光',.000062,[(-375.99,-452.99,263.99,552.19)])]:
        m=mat(name,'C6DEEC',.918)
        nt=m.node_tree
        output=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        nt.nodes.remove(bsdf(m))
        sca=node(nt,'ShaderNodeVolumeScatter',-211,44)
        sca.inputs['Density'].default_value=density
        sca.inputs['Color'].default_value=(.631,.834,1.0,1)
        sca.inputs['Anisotropy'].default_value=.29
        nt.links.new(sca.outputs[0],output.inputs['Volume'])
        for x1,y1,x2,y2 in areas:
            g=Geo()
            g.base(name,(x1+x2)/2,(y1+y2)/2,-6.3,x2-x1,y2-y1,131.23)
            ob=g.finish(name,root,((x1+x2)/2,(y1+y2)/2,60.))
            ob.visible_shadow=False;ob.visible_diffuse=False
            ob.visible_glossy=False;ob.visible_transmission=False
            ob.display_type='WIRE';ob.hide_viewport=True
