"""Understorey planting and footway tree grilles. Reused patches retain editable roots."""
from dc import *
from craft import lathe,capbox
import botany

lib={}
brown=['木叶 · 蜂蜜','木叶 · 草褐','木叶 · 赭石','木叶 · 浅茶','木叶 · 灰绿']

def palette():
    for key,col in zip(brown,['B38643','84602F','71442C','CAB079','7F793C']):
        mat(key,col,.72,.0,.316)
    for k,co,r,m,v in [('树箅 · 墨绿','454A3E',.636,.258,.284),
                       ('树箅 · 锁扣','747264',.51,.396,.248)]:
        mat(k,co,r,m,v)
    import flora
    flora.material_pool()

def drift(g,x,y,z,R):
    # Cupped but very close to the pavement. Place the lowest part of every curled leaf
    # directly on the deck. The origin is the tip of the petiole.
    a=R.uniform(0,tau);L=R.uniform(.042,.121);w=L*R.uniform(.363,.741)
    i=len(g.v)
    botany.blade(g,R.choice(brown),(x,y,z),a,R.uniform(-.18,.16),L,w,
        R.uniform(-.68,.68),R.uniform(-.181,.217),True)
    low=min(p[2] for p in g.v[i:])
    for j in range(i,len(g.v)):
        u,v,t=g.v[j];g.v[j]=(u,v,t-low+z+.00015)
    rx,ry,rz=g.v[i]
    g.rod('植栽 · 嫩枝',(rx-.013*cos(a),ry-.013*sin(a),z+.0002),(rx,ry,rz+.0002),.00074,4,.0012)

def tuft(g,x,y,z,R,N=37,l=.254):
    for i in range(N):
        t=i/N
        a=i*2.39996+R.uniform(-.35,.35)
        b=Vector((cos(a),sin(a),0))
        c=Vector((-sin(a),cos(a),0))
        origin=Vector((x,y,z-.009))+b*(.017+.037*t)
        up=Vector((0.,0.,1.))
        length=R.uniform(.64,1.17)*l
        side=c*R.uniform(.0038,.0091)
        tip=b*length*(.212+.77*t)
        curl=R.uniform(.4,1.12)
        v=[]
        for h in (0.,.35,.72):
            mid=origin+tip*(h**1.337)+up*length*(h-t*curl*h**2)+c*.014*h
            v.extend((mid-side*(1.-h*.566),mid+side*(1.-h*.566)))
        v.append(origin+tip+up*(max(.019,length*(1.-t*curl)))+c*.032)
        key='green LEAF '+str(R.choice([1,2,2,3,3,3,4,4,5,5,6]))
        if not hasattr(g,'_lamina'):g._lamina=[[],[],[]]
        g._lamina[2].append(len(g.v))
        g.mesh(key,v,[(0,2,3,1),(2,4,5,3),(4,6,5)],True)

def cluster(c,R,x,y,z,size=1,edge=False):
    seed=R.randrange(4);key=('mound',seed,edge)
    if key not in lib:
        g=Geo();rc=random.Random(8223+seed)
        for j in range(4 if edge else 7):
            a=tau*j/6.+rc.uniform(-.231,.18); r=rc.uniform(.045,.213) if j!=6 else .02
            tuft(g,r*cos(a),r*sin(a),0.,rc,rc.randint(22,37),.212 if edge else rc.uniform(.194,.326))
        name='沿阶草 · 边缘' if edge else '沿阶草 · 组团'
        ob=lib[key]=botany.finish_blades(g,name,c)
    else:ob=dupe(lib[key],lib[key].name,c)
    ob.location=(x,y,z);ob.rotation_euler.z=R.uniform(-pi,pi)
    ob.scale=(size*R.uniform(.85,1.163),size*R.uniform(.91,1.09),size*R.uniform(.934,1.134))

def campus(root):
    c=collection('铺装细节 · 绿地边缘和少量落叶',root)
    palette();R=random.Random(8652185);g=Geo()
    for s in (-1,1):
        for x0,x1,y,z,n in [(29.13,100.36,-3.01,.16,93),(29.31,100.44,15.191,.168,83),
                              (33.38,69.83,131.737,.168,39),(13.12,28.617,133.082,.168,23),
                              (22.516,38.459,78.281,.168,19)]:
            for i in range(n):
                if R.random()<.195:continue
                t=(i+R.uniform(.12,.893))/n
                cluster(c,R,s*(x0+t*(x1-x0)),y+R.uniform(-.29,.165),z,R.uniform(.627,1.189))
        for x,y0,y1 in [(25.412,14.21,29.85),(22.873,14.23,28.25),
                       (28.716,52.398,74.39),(32.072,52.315,74.278)]:
            n=round((y1-y0)*1.93)
            for i in range(n):
                if R.random()<.213:continue
                cluster(c,R,s*(x+R.uniform(-.385,.319)),y0+(y1-y0)*(i+.4)/n,.168,R.uniform(.524,1.184))
        for j in range(8):
            for k in range(6):
                a=tau*(k+.164)/6
                cluster(c,R,s*(39.7+8.81*j+.637*cos(a)),102.512+.522*sin(a),.093,R.uniform(.384,.682),True)
        for i in range(289):
            a=R.uniform(-.34,.41);k=i%5
            if k==0:x,y,z=R.uniform(30,99),15.798+abs(a)*1.813,.00635
            if k==1:x,y,z=26.786-abs(a)*1.71,R.uniform(52.1,74.446),.0063
            if k==2:x,y,z=20.803-abs(a)*1.08,R.uniform(13.884,29.9),.0063
            if k==3:x,y,z=R.uniform(36,68),127.921-abs(a)*2.01,.0064
            if k==4:x,y,z=R.uniform(31,96),-2.466+abs(a)*3.01,0.
            drift(g,s*x,y,z,R)
        for i in range(34):
            x=R.uniform(2.,9.76);y=R.uniform(-3.811,-2.082)
            drift(g,s*x,y,.0085,R)
    g.finish('近地景观 · 卷边枯叶',c,(0,39,0))

def protector(c):
    g=Geo()
    metal='树箅 · 墨绿'
    # Four cast grating panels. Two crossmembers and a half-opening protect the root crown.
    for s in (-1,1):
        for y in (.729,.438):
            g.base(metal,0,s*y,.040,1.5,.044,.024)
        for x in (.729,.438):
            g.base(metal,s*x,0,.040,.044,.829,.024)
        for j in range(34):
            x=(j-16.5)*.0434
            g.base(metal,x,s*.5835,.039,.018,.248,.023)
        for j in range(19):
            y=(j-9)*.043
            g.base(metal,s*.5835,y,.039,.248,.018,.023)
        for j in (-1,1):
            for x1,y1 in [(.728,.728),(.438,.438),(.673,.438),(.438,.667)]:
                g.cyl('树箅 · 锁扣',x1*j,y1*s,.065,.012,.008,6)
    for a in (.638,.558):
        for s in (-1,1):
            g.base(metal,s*a,0,.038,.021,.829,.021)
            g.base(metal,0,s*a,.038,1.413,.021,.021)
    return g.finish('树池 · 四片铸铁护箅',c)

def footway(c):
    R=random.Random(445261);g=Geo();palette()
    for s in (-1,1):
        for i in range(12):
            x=s*(29.695+i*6.788)
            for y in [-11.573,-31.504]:
                if i%5 in (0,2,3):
                    if 'grate' in lib:o=dupe(lib['grate'],'树池 · 四片铸铁护箅',c)
                    else:o=lib['grate']=protector(c)
                    o.location=(x,y,0)
                    for j in range(R.randrange(1,4)):
                        a=R.uniform(0,tau)
                        tuft(g,x+.336*cos(a),y+.337*sin(a),.041,R,16,.074)
                else:
                    for j in range(10):
                        t=tau*j/10+R.uniform(-.19,.19)
                        cluster(c,R,x+.54*cos(t),y+.533*sin(t),.041,R.uniform(.281,.53),True)
                    for j in range(16):
                        a=R.uniform(0,tau);r=R.uniform(.242,.673)
                        drift(g,x+r*cos(a),y+r*sin(a),.041,R)
                for j in range(R.randrange(15,35)):
                    t=R.uniform(0,tau);r=R.uniform(1.29,2.27)
                    u=x+r*cos(t);v=y+r*sin(t)
                    if (-12.84<v<-8.116 and abs(v+9.531)>.275) or (-34.589<v<-30.27):
                        drift(g,u,v,-.018 if y>-20 else -.019,R)
            for j in range(R.randrange(7,27)):
                drift(g,x+R.uniform(-3.2,3.11),-13.226-R.uniform(.015,.524),-.155,R)
    botany.finish_blades(g,'沿街 · 树下地被与路缘落叶',c)