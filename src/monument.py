"""未来 / FUTURE. Sculpture, flag terrace and seasonal flowers on the south axis."""
from construction import *
import json
from math import radians
from flora import leaf
import metalwork
from craft import lathe,sweep,capbox
Y=92.62
FLAGY=112.8
R=random.Random(534)
POTS={}

def materials():
    metalwork.palette()
    mat('future_chrome','D2CCBA',.253,.84)
    mat('future_steel','A6A7A3',.242,.93)
    mat('future_gold','EAC067',.33,.625)
    bsdf('future_gold').inputs['Emission Color'].default_value=lin('DFAD45')
    bsdf('future_gold').inputs['Emission Strength'].default_value=.078
    mat('future_pages','B7B3A7',.303,.695)
    mat('future_base','252525',.31,.19,.43)
    mat('future_plate','D5CDB8',.327,.33,.14)
    mat('flag_silk','D01817',.507,.04)
    mat('flag_stars','FFD03B',.52,.016)
    mat('flag_step','8D483E',.427,.06,.43)
    mat('pot_brown','655446',.721,0,.49)
    for i,c in enumerate(['E27936','BD3855','EAC844','F2E6BD','D95C87','BE1D29']):
        mat('flower'+str(i),c,.56)
        bsdf('flower'+str(i)).inputs['Subsurface Weight'].default_value=.036
        bsdf('flower'+str(i)).inputs['Subsurface Radius'].default_value=(.009,.004,.002)
    for i,c in enumerate(['42581B','2E4F21','657D2B','637C35','6D8429']):
        mat('cherry'+str(i),c,.66)

def globe(c):
    center=Vector((-.248,Y,5.346))
    # Tilted stainless armillary sphere, with geographic cutouts over the wire grid
    rot=Matrix.Rotation(radians(24),3,'Y') @ Matrix.Rotation(radians(1.5),3,'X') @ Matrix.Rotation(radians(-120),3,'Z')
    def pos(lon,lat,r):
        a,b=radians(lon),radians(lat)
        return tuple(center+rot@Vector((r*sin(a)*cos(b),-r*cos(a)*cos(b),r*sin(b))))
    g=Geo();land=Geo()
    for lon in range(-180,180,20):
        sweep(g,'future_chrome',[pos(lon,lat,1.036) for lat in range(-87,88,3)],.0126,8,cap=False)
    for lat in range(-75,76,15):
        sweep(g,'future_chrome',[pos(lon,lat,1.037) for lon in range(-180,181,3)],.0167 if not lat else .0119,8,cap=False)
    g.rod('future_steel',pos(0,-90,1.078),pos(0,90,1.073),.031,16)
    for pole in (-90,90):
        g.ball('未来 · 黄铜衬套',*pos(0,pole,1.041),.075,n=15,rings=7)
    sections=json.loads((HERE/'landcuts.json').read_text())
    for pts,tri in sections:
        # Inner and outer spherical skins with shared side quads at each coastline.
        edges=set(); n=len(pts)
        for a,b,h in tri:
            for u,v in [(a,b),(b,h),(h,a)]:
                if (v,u) in edges:edges.remove((v,u))
                else:edges.add((u,v))
        vs=[pos(lon,lat,r) for r in (1.051,1.069) for lon,lat in pts]
        fs=[(h,b,a) for a,b,h in tri]+[(a+n,b+n,h+n) for a,b,h in tri]
        fs+=[(u,v,v+n,u+n) for u,v in sorted(edges)]
        land.mesh('future_gold',vs,fs,True)
        # A small bracket welds each distinct island to its nearest meridian or parallel.
        def tie(pt):
            lo,la=pt
            return min(abs(lo-round(lo/20)*20)*cos(radians(la)),abs(la-round(la/15)*15))
        lo,la=min(pts,key=tie)
        if abs(lo-round(lo/20)*20)*cos(radians(la)) < abs(la-round(la/15)*15):q=pos(round(lo/20)*20,la,1.038)
        else:q=pos(lo,round(la/15)*15,1.038)
        g.rod('future_steel',pos(lo,la,1.060),q,.0048,7)
    g.finish('赤道与经纬环',c,center)
    o=land.finish('世界 · 黄铜大洲剪影',c,center)
    o['底图']='Natural Earth 1:110m Land · 大陆轮廓简化后贴合球面'

def star(g,x,y,z,r,a=0):
    v=[]
    for i in range(8):
        t=tau*i/8+a;r0=r if i%2==0 else r*.211
        v.append((x+cos(t)*r0,y,z+sin(t)*r0))
    v.extend([(x,y-r*.236,z),(x,y+r*.236,z)])
    f=[(i,(i+1)%8,8) for i in range(8)]+[((i+1)%8,i,9) for i in range(8)]
    g.mesh('future_chrome',v,f)

def ribbon(g,func,n=64):
    verts=[];faces=[]
    for k in range(n+1):
        t=k/n; x,y,z,w,d,b=func(t)
        side=Vector((cos(b),0,sin(b)))*w/2
        for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            verts.append(tuple(Vector((x,y+d*v/2,z))+u*side))
        if k:
            for i in range(4):
                a=4*(k-1)+i;j=4*(k-1)+(i+1)%4
                faces.append((a,j,j+4,a+4))
    faces.extend([(3,2,1,0),(n*4,n*4+1,n*4+2,n*4+3)])
    g.mesh('future_chrome',verts,faces)

def sculpture(root):
    c=collection('未来 · 书本 地球 星芒',root)
    b=Geo()
    b.base('stone',0,Y,.002,5.621,3.611,.159)
    b.base('future_base',0,Y,.159,5.331,3.38,1.678)
    b.base('future_base',0,Y,1.837,5.426,3.44,.149)
    for y0 in (-1.7,1.7):
        for i in range(-3,4):
            b.base('steel',i*.731,Y+y0,.242,.006,.009,1.541)
        for z in (.417,1.03):b.box('steel',0,Y+y0,z,5.34,.015,.008)
    b.box('future_plate',0,Y-1.746,1.307,1.162,.112,.934)
    b.finish('未来 · 黑石台座',c,(0,Y,0),bevel=.0032)
    metalwork.plinth(c,Y)
    label(c,'未来 · 铭刻','未 来',0,Y-1.812,1.457,.804,.263,'black',0,.021)
    label(c,'FUTURE','FUTURE',0,Y-1.812,1.15,.716,.141,'brick',0,.02,'latin')
    g=Geo()
    for i,(dx,dy,a,w,rev) in enumerate([(-.539,-.067,.022,3.242,False),(.538,.04,-.097,3.34,True),(-.171,.023,.029,3.174,False),(.443,.029,.056,3.165,False),(-.61,-.029,-.037,3.247,True)]):
        metalwork.book(g,dx,Y+dy,1.986+i*.49,w,2.258,.491,a,rev)
    g.finish('五册叠书 · 拉丝钢书脊',c,(0,Y,2))
    globe(c)
    g=Geo()
    def fin(t):
        x=-.915+1.003*(1-(1-t)**4.37)
        return (x,Y+.649,4.347+t*6.266,.246+.912*(1-t)**3,.226,0)
    ribbon(g,fin,50)
    metalwork.ribbon(g,Y,4.423)
    star(g,.09,Y+.594,10.61,.431,-.021)
    star(g,.533,Y+.326,8.214,.33,.01)
    g.rod('future_steel',(.37,Y+.326,8.214),(.535,Y+.326,8.214),.016,8)
    star(g,1.322,Y-.923,6.116,.298,.014)
    g.finish('飞扬钢带 · 三枚星芒',c,(0,Y,0))

def pot(c,x,y,z=0,s=1,kind=2):
    key=(kind,R.randrange(2))
    if key in POTS:
        ob=dupe(POTS[key],'金菊盆栽',c)
    else:
        g=Geo()
        lathe(g,'pot_brown',0,0,[(.09,.0),(.096,.016),(.096,.038),(.127,.16),(.13,.193),(.143,.195),(.143,.219),(.138,.225),(.127,.225),(.124,.201),(.117,.196)],14)
        g.cyl('soil',0,0,.206,.126,.014,16)
        for q in range(6):
            a=tau*q/6+.16;g.rod('cherry1',(.033*cos(a),.033*sin(a),.207),(.089*cos(a),.089*sin(a),.379),.0054,5)

        for i in range(87):
            a=tau*R.random();d=R.uniform(.011,.161);e=R.uniform(-.691,1.1)
            z1=.343+.125*R.uniform(-.3,1.2)-d*.251
            leaf(g,'cherry'+str(R.randrange(5)),d*cos(a),d*sin(a),z1,a,e,R.uniform(.108,.178),R.uniform(.053,.092),R.uniform(-.52,.55))
        g.ball('cherry1',0,0,.338,.135,.135,.143,n=9,rings=5)
        for j in range(21):
            a=2.39996*j;r=.161*sqrt(j/20)
            u,v=r*cos(a),r*sin(a);t=.506+R.uniform(-.035,.039)-r*.293
            m='flower'+str(kind)
            g.rod('cherry1',(.63*u,.63*v,.334),(u,v,t),.0041,5)
            sz=R.uniform(.74,1.16)
            g.ball(m,u,v,t,.031*sz,.031*sz,.023*sz,7,4)
            g.ball('flower2',u,v,t+.019*sz,.011*sz,.011*sz,.01*sz,6,3)
            for ring,count in enumerate((15,10)):
                for i in range(count):
                    t0=tau*i/count+j*.684
                    offset=sz*(.029 if not ring else .019)
                    leaf(g,m,u+offset*cos(t0),v+offset*sin(t0),t+(.011+.009*ring)*sz,t0,R.uniform(.079,.617)+.44*ring,(.044-.013*ring)*sz,.017*sz,R.uniform(-.34,.37))
        ob=POTS[key]=g.finish('金菊盆栽',c)
    ob.location=(x,y,z+.008);ob.scale=(s,s,s*R.uniform(.90,1.13));ob.rotation_euler.z=R.random()*tau

def floral(c):
    g=Geo()
    for j in range(6):
        z=j*.246;y=Y-3.711+j*.344
        for side in (-1,1):
            if j:
                g.base('future_base',side*1.791,y,.008,2.304,.343,z)
                g.box('future_steel',side*1.79,y-.172,.005+z,2.29,.012,.023)
            for i in range(7):
                x=(.817+.325*i)*side
                pot(c,x,y,z,1.056,[3,0,3,4,1,0][j])
        if j==0:
            for i in range(4):pot(c,(i-1.5)*.317,y,.0,1.031,0)
    g.finish('阶梯花台',c,(0,Y,0))
    for s in (-1,1):
        tree(c,s*3.007,Y-1.422,1.87,'shrub',.009)
        for a in range(13):pot(c,s*3.261,Y-1.915+a*.315,0,1.09,5)
    for i,(x,y,col) in enumerate([(0,86.23,2),(4.24,91.32,0),(-4.24,91.32,0),(-3.96,78.97,5),(0,78.67,4),(3.96,78.97,5)]):
        g=Geo()
        lathe(g,'pot_brown',x,y,[(.221,.008),(.252,.041),(.349,.417),(.374,.427),(.373,.494),(.354,.514),(.334,.508),(.331,.463)],20)
        g.cyl('soil',x,y,.469,.34,.036,18)
        for k in range(22):
            a=k*tau/22; ph=R.uniform(.83,1.34)
            def loc(t):
                return Vector((x+cos(a)*(.053+t*.587),y+sin(a)*(.053+t*.587),.461+ph*t-.746*t*t))
            sweep(g,'cherry2',[loc(j/11) for j in range(12)],[.014-.010*j/11 for j in range(12)],6)
            for j in range(2,23):
                p=loc(j/22)
                for side in (-1,1):
                    dir=a+side*1.127
                    ll=.192*(1.-.74*(j/22)**3)
                    leaf(g,'cherry'+str((k+j)%4),p.x+.425*ll*cos(dir),p.y+.425*ll*sin(dir),p.z+.27*ll,dir,.597,ll,.017,.03)
        g.finish('苏铁花环 %02d'%i,c,(x,y,0))
        for k in range(15):
            theta=k*tau/15;pot(c,x+.782*cos(theta),y+.782*sin(theta),0,1.072,col)
        for k in range(9):
            theta=k*tau/9;pot(c,x+.476*cos(theta),y+.476*sin(theta),0,.989,3 if i<=2 else 2)
        if i==0:
            for ring in (1,2):
                per=22 if ring==1 else 29
                for k in range(per):
                    theta=k*tau/per+.15*ring
                    r=.782+ring*.323
                    pot(c,x+r*cos(theta),y+r*sin(theta),0,1.087,4 if k%8<2 else 2)

def flag(root):
    c=collection('升旗台 · 校园中轴',root)
    g=Geo()
    for j in range(4):
        g.base('flag_step',0,FLAGY,.145*j,4.488-.37*j,3.15-.301*j,.145)
    g.base('metal',0,FLAGY,.58,.808,.808,.089)
    g.cyl('steel',0,FLAGY,.743,.247,.202,24,.168)
    g.rod('alum',(0,FLAGY,.78),(0,FLAGY,20.414),.127,24,.051)
    g.ball('brass',0,FLAGY,20.522,.119,n=16,rings=8)
    for s in (-1,1):
        g.rod('旗台 · 编绳',(.06*s,FLAGY-.175,1.359),(.04*s,FLAGY-.112,20.248),.0074,7)
        g.base('wall',s*2.244,FLAGY,.015,.191,3.163,.45)
        g.base('wall',s*2.246,FLAGY+1.396,.063,.334,.383,.968)
        g.base('white',s*2.246,FLAGY-1.396,.063,.334,.383,.968)
        g.rod('metal',(s*2.239,FLAGY-1.4,.977),(s*2.239,FLAGY+1.4,.977),.051)
        for k in range(11):
            g.rod('metal',(s*2.235,FLAGY-1.27+k*.25,.46),(s*2.235,FLAGY-1.27+k*.25,.976),.016,6)
        hedge(c,s*2.937,FLAGY,.964,3.787,.514)
        tree(c,s*2.946,FLAGY+.934,1.267,'shrub')
        tree(c,s*2.946,FLAGY-.905,1.222,'shrub')
    metalwork.flag_gear(g,FLAGY)
    g.finish('旗杆与石阶',c,(0,FLAGY,0))
    # Flowing silk panel, true five-pointed stars following the cloth surface
    def loc(u,v,dy=0):
        t=u/30; f=v/20
        a=t*tau*1.25+.86*f
        return (-.079-3.14*t,FLAGY+dy+.294*t*sin(a)+.123*t*sin(a*2.09+f*.75)+t*.305,20.363-2.26*f-.351*t*t+.163*t*sin(a+.45)-.056*t*cos(f*tau))
    nx,ny=96,64
    verts=[loc(i*30/nx,j*20/ny) for j in range(ny+1) for i in range(nx+1)]
    fs=[]
    for i in range(nx):
        for j in range(ny):
            k=j*(nx+1)+i;fs.append((k,k+1,k+nx+2,k+nx+1))
    f=Geo();f.mesh('flag_silk',verts,fs,True)
    for u,v,rr in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
        angle=atan2(5-v,5-u) if rr<2 else -pi/2
        for sign in (-1,1):
            def loc0(u,v): return loc(u,v,sign*.009)
            for i in range(5):
                a=angle+i*tau/5
                def pt(q,r):return (u+cos(q)*r,v+sin(q)*r)
                p1=pt(a,rr); p2=pt(a-pi/5,rr*.382);p3=pt(a+pi/5,rr*.382)
                for p,j in [(p1,p3),(p2,p1)]:
                    f.face('flag_stars',[loc0(u,v),loc0(*p),loc0(*j)])
    for u in (29.915,):
        for i in range(20):
            f.rod('旗台 · 压条',loc(u,i),loc(u,i+1),.0056,6)
    for v in (.114,19.887):
        sweep(f,'旗台 · 压条',[loc(i*.5,v) for i in range(61)],.0051,6)
    sweep(f,'旗台 · 衬边',[loc(.031,i) for i in range(21)],.017,8)
    for v in (.61,6.97,13.34,19.58):
        s0=loc(0,v)
        f.rod('旗台 · 编绳',s0,(-.044,FLAGY-.112,s0[2]),.0082,7)
        f.rod('brass',(-.042,FLAGY-.111,s0[2]-.037),(-.042,FLAGY-.111,s0[2]+.037),.015,9)
    f.finish('五星红旗 · 曲面旗幅',c,(0,FLAGY,19.3))

def build():
    materials()
    root=collection('02 · 广场与未来雕塑')
    sculpture(root)
    floral(collection('菊花与苏铁',root));flag(root)
