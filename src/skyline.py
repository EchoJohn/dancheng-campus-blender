"""Muted surrounding residential silhouettes. Approximate only.
Independently switchable, with deterministic levels of detail away from the two sites.
"""
from construction import *
import random
from context_city import WALL,CURB,BLUE,TRIM,MUTED,WIN,ROOF,reuse
FACADE=['城市 · 米黄面砖','城市 · 雪灰外墙','城市 · 青灰基座','城市 · 浅棕涂料']
SKIRT=['城市 · 青灰基座','城市 · 深褐面砖','城市 · 岩灰侧板']
GLASS=['城市 · 阳台窗','城市 · 蓝灰窗扇',WIN,WIN,'城市 · 窗帘']
SHOPS=['城市 · 硃红招牌','城市 · 孔雀蓝牌','城市 · 墨绿招牌','城市 · 灰黄招牌',BLUE,MUTED]
def palette():
    for k,h,r,m,s in [
        (FACADE[0],'BFAD93',.81,.02,.33),(FACADE[1],'C0C2BC',.81,.03,.31),
        (FACADE[2],'667382',.78,.02,.29),(FACADE[3],'AA9588',.76,.03,.33),
        (SKIRT[1],'775C50',.72,.01,.3),(SKIRT[2],'595E62',.76,.04,.31),
        (GLASS[0],'424D55',.249,.32,.11),(GLASS[1],'597481',.282,.34,.09),
        (GLASS[4],'8B9492',.34,.29,.18),
        (SHOPS[0],'873B30',.5,.141,.26),(SHOPS[1],'40617D',.53,.107,.22),
        (SHOPS[2],'465A49',.53,.102,.218),(SHOPS[3],'BD8E4A',.536,.151,.22)]:
        mat(k,h,r,m,s)

def residential(c,x,y,w,d,fl,a,far=False):
    # Limited families for mesh sharing, with local differences in setback and window rhythm.
    k=(round(29*x)+round(y*187)+2719)%4
    if far:k%=2
    if not far and fl<=8 and y>510:k=1+(1 if x>113 or x<-131 else 0)
    if fl>=13 and not far:k=3 if x>50 else 0
    def make(g):
        R=random.Random(67351+round(45*w+31*d)+fl*317+k*4501)
        wall=FACADE[k]; sk=SKIRT[(k+fl)%3]
        if k==2:wall,sk=FACADE[1],FACADE[2]
        pitch=2.994+k*.032;z=fl*pitch
        g.base(wall,0,0,-.155,w,d,z+.242)
        g.base(ROOF,0,0,z+.085,w-.21,d-.271,.135)
        g.base(sk,0,0,-.172,w+.36,d+.335,pitch*1.32)
        g.base(TRIM,0,0,pitch*1.32-.249,w+.432,d+.394,.196)
        g.base(TRIM,0,0,z-.194,w+.59,d+.64,.285)
        n=max(2,int((w+.6)/(4.831 if far else 3.837)))
        unit=(w-1.018)/n
        for s in (-1,1):
            # Spandrels, window groups, cantilevered sun porches, enclosed stair landings.
            f=Wall(g,0,-s*d*.5,0 if s>0 else pi)
            f.base(wall,0,.059,z+.07,w+.041,.197,.796)
            f.box(TRIM,0,.024,z+.888,w+.103,.268,.103)
            zones=[]
            for j in range(n):
                u=(j+.5-n*.5)*unit
                bay=((j+2*k)%5 in (0,1)) if s==1 else (j%6==2)
                narrow=(j%5==3 if s>0 else j%6==0)
                ext=.734 if bay else (.021 if narrow else .23)
                zones.append((u,ext,bay,narrow))
                if ext>.1:
                    f.base(sk if bay else wall,u,-ext*.48,.088,unit-.037,ext+.092,z-.061)
                    f.base(TRIM,u,-ext*.48,z-.011,unit+.088,ext+.176,.166 if not bay else .294)
                    if bay:
                        f.base(sk,u,-ext*.71,z+.121,unit-.091,.324,.629+(j%2)*.085)
                        if not far:
                            f.base(TRIM,u+unit*.438,-ext-.117,.071,.139,.211,z-.068)
                if narrow and not far:
                    f.base(sk,u+unit*.38,-.044,.032,.729,.323,z+.189)
                    f.base(TRIM,u+unit*.41,-.286,.08,.111,.104,z-.095)
            for l in range(fl):
                h=l*pitch
                if far:
                    f.box(R.choice(GLASS[:3]),0,-.134,h+pitch*.537,w-.892,.143,1.519)
                    if l%4==3:f.box(wall,0,-.156,h+.552,w-.286,.353,.134)
                for j,(u,ext,bay,narrow) in enumerate(zones):
                    if far and not bay:continue
                    width=unit*(.862 if bay else .502 if narrow else .681)
                    height=(1.782 if bay else 1.537 if narrow else 1.596)
                    side=-max(ext,.237 if l==0 else .063)-.094
                    tint=R.choice(GLASS)
                    f.box(tint,u,side,h+1.615,width,.091,height)
                    if not far:
                        f.box(TRIM,u,side-.087,h+.837-(.125 if bay else 0),width+.181,.215,.101)
                        f.box(TRIM if bay else sk,u+width*.112,side-.078,h+1.621,.079,.07,height+.025)
                        if bay:
                            f.box(sk,u-width*.227,side-.075,h+1.617,.077,.054,height+.021)
                            f.box(TRIM,u,side-.107,h+2.034,width+.031,.076,.089)
                            f.box(wall,u,side-.012,h+.359,unit-.019,.214,.54)
                        elif not narrow and R.random()<.55:
                            f.box(TRIM,u-width*.353,side-.16,h+.467,.76,.424,.492)
                        if narrow and l==0:
                            f.box(GLASS[0],u,side-.122,h+1.237,1.82,.165,2.511)
                            f.box(TRIM,u,side-.656,h+2.579,2.49,1.739,.207)
            if far:
                for j in range(n+1):
                    u=(j-n/2)*unit
                    f.base(wall,u,-.168,0,.856,.204,z-.235)
            # Gable and projecting lift core visible at each end.
            side=Wall(g,s*w*.5,0,s*pi/2)
            side.base(wall,0,.077,z+.112,d-.259,.192,.806)
            side.base(sk,-d*.192,-.037,.097,d*.199,.258,z+.069)
            for j in range(fl):
                side.box(GLASS[(j+fl+k)%4],-d*.192,-.173,j*pitch+1.529,1.269,.101,1.631)
                if not far:
                    side.box(WIN,d*.242,-.197,j*pitch+1.552,1.735,.139,1.584)
                    side.box(wall,d*.242,-.239,j*pitch+1.525,.121,.114,1.652)
            side.base(TRIM,0,-.037,z-.358,d+.298,.201,.203)
        # Shared stair machine rooms and restrained roof clutter.
        span=max(1,int((w+3)/22.41))
        for i in range(span):
            u=w*((i+.5)/span-.5)
            ext=R.uniform(2.187,3.183)+(1.329 if fl>13 else 0)
            g.base(wall,u,d*.273,z+.169,5.133,4.38,ext)
            g.base(TRIM,u,d*.273,z+ext+.151,5.548,4.697,.231)
            g.box(sk,u,d*.273-2.187,z+1.61,2.891,.121,.931)
            if not far:
                g.base(sk,u+1.324,d*.317,z+ext+.358,1.6,1.69,.951)
                for j in range(2):
                    v=u-2.025+j*2.684
                    g.base(TRIM,v,-d*.242,z+.184,1.31,1.29,1.039)
                    g.base(ROOF,v,-d*.242,z+1.203,1.443,1.476,.144)
                    g.base(GLASS[1],v+1.981,-d*.261,z+.210,1.561,1.262,.29)
        if not far and fl>9:
            for s in (-1,1):
                g.base(sk,s*(w*.5-.546),d*.19,z+.041,1.65,5.662,2.39)
                g.base(TRIM,s*(w*.5-.546),d*.19,z+2.409,1.842,5.866,.153)
    return reuse(c,('homes',w,d,fl,k,far),'远处建筑轮廓' if far else '校外住宅 · 凹窗、封阳台与梯间',
        (x,y,-.169 if far else -.099),make,a)

def storefront(c,x,y,w,d,n,a):
    variant=(round(x*134)+round(y*545))%3
    def make(g):
        h=n*3.574;R=random.Random(53817+round(38*w)+variant)
        g.base(WALL,0,0,-.14,w,d,h+.14)
        g.base(ROOF,0,0,h-.03,w+.283,d+.374,.138)
        for s in (-1,1):
            f=Wall(g,0,-s*d*.5,0 if s>0 else pi)
            f.base(TRIM,0,.088,h+.099,w,.234,.65)
            nc=max(2,round((w-1.)/4.74))
            unit=(w-.358)/nc
            for j in range(nc):
                u=(j+.5-nc/2)*unit
                panel=R.choice(SHOPS)
                f.box(R.choice(GLASS),u,-.063,1.39,unit-.281,.162,2.834)
                for t in (-1,1):
                    f.box(TRIM,u+t*unit*.162,-.166,1.378,.086,.103,2.769)
                f.box(panel,u,-.256,3.128,unit-.095,.592,.879)
                f.box(TRIM,u,-.254,3.608,unit-.052,.633,.092)
                f.box(R.choice(SHOPS),u,-.784,2.657,unit-.221,1.577,.138)
                if R.random()<.618:
                    f.box(panel,u,-1.509,2.513,unit-.186,.144,.322)
                f.box(CURB,u,-.46,.014,unit-.018,1.29,.126)
                for l in range(1,n):
                    z=l*3.574
                    f.box(R.choice(GLASS),u,-.073,z+1.811,unit-.797,.163,1.972)
                    f.box(TRIM,u,-.187,z+.78,unit-.709,.351,.123)
                    for t in (-1,1):f.box(TRIM,u+t*unit*.165,-.188,z+1.81,.088,.123,1.997)
                    if R.random()<.76:f.box(TRIM,u+unit*.292,-.236,z+.41,.862,.471,.555)
        for s in (-1,1):
            g.base(CURB,s*w*.36,d*.066,h+.1,2.19,2.213,1.587)
            g.base(ROOF,s*w*.36,d*.066,h+1.669,2.446,2.431,.144)
    return reuse(c,('shop',w,d,n,variant),'临街店铺 · 遮棚与店招（示意）',(x,y,-.106),make,a)
