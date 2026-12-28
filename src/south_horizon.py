"""低层街坊和南面的林地、湖岸。只服务于街景的远处背景，除道路走向和地块类型外均为示意。"""
from math import sin,cos,pi,atan2,hypot,tau
from random import Random
from dc import Geo,collection,mat
import context_city as ctx
from south_neighbours import _rect as rect,TURF,ORCHARD,PLOT,EARTH,LANE,TILES,COURT,SAND,DRIVE,MARGIN
BLUE='远景 · 灰蓝金属板'
SLATE='远景 · 灰瓦'
LAKE='远景 · 湖水'
UNPAVED='远景 · 土巷'
r=Random(238953)
def plot(g,m,a,b,l,t,z=-.188):
    rect(g,m,a,b,l,t,z,.046)
def grove(c,a,b,l,t,step,h=9.,drop=.15,z=-.189):
    # Scatter within measured belts. Trees share seven low-detail mesh templates.
    x=a+step*.45
    while x<b:
        y=l+step*.45
        while y<t:
            if r.random()>drop:
                ctx.lowtree(c,x+r.uniform(-.4,.4)*step,y+r.uniform(-.4,.4)*step,r.uniform(.7,1.33)*h,z)
            y+=step
        x+=step

def park(c,g):
    plot(g,ORCHARD,-721,-405,-492,-372)
    plot(g,ORCHARD,-721,-152,-965,-492)
    # Park just to the south-west of the school, sports courts and wooded northern bank.
    plot(g,LANE,-251,-165,-641,-540,-.159)
    for x0,x1 in [(-247.,-228.),(-220.,-184.)]:
        for y in [-576.,-617.]:
            plot(g,r.choice((COURT,TURF,SAND)),x0,x1,y-17.32,y+17.32,-.132)
            plot(g,MARGIN,x0+.96,x1-.96,y-.072,y+.072,-.123)
    plot(g,COURT,-230,-164,-531,-508,-.14)
    plot(g,LANE,-203,-196,-535,-505,-.128)
    grove(c,-402,-258,-563,-492,8.87)
    grove(c,-255,-152,-538,-492,8.,7.4)
    grove(c,-188,-153,-676,-535,7.7,9.42,.25)
    grove(c,-282,-241,-713,-567,9.,8.2)
    grove(c,-717,-408,-589,-373,11.,11.,.23)
    grove(c,-719,-620,-721,-584,10.,10.)
    grove(c,-237,-153,-886,-769,8.88,9.,.24)
    # Use an open bank polyline. The rest of the lake is outside the campus study area.
    bank=[(-720,-888),(-671,-742),(-608,-676),(-547,-624),(-461,-632),(-376,-652),
          (-328,-677),(-306,-729),(-277,-719),(-289,-774),(-270,-839),(-274,-882),
          (-315,-925),(-307,-960)]
    for _ in range(2):
        bank=[bank[0]]+[(x*.76+u*.24,y*.76+v*.24) if i==0 else (x*.24+u*.76,y*.24+v*.76)
                       for ((x,y),(u,v)) in zip(bank,bank[1:]) for i in range(2)]+[bank[-1]]
    g.slab(LAKE,bank+[(-720.,-960.)],-.23,.078)
    rim=[(x+6.74,y+10.18) for x,y in bank]
    ctx.path(g,rim,7.482,LANE,-.158)
    ctx.path(g,[(x-6.8,y-16.24) for x,y in bank[3:28]],3.673,ctx.WALK,.223)
    for i,(x,y) in enumerate(rim[1:-1]):
        if i%4!=1:ctx.lowtree(c,x+6.588,y+8.61,r.uniform(7.,12.4),-.18)
    plot(g,ctx.CONCRETE,-247,-160,-742,-678,-.161)
    ctx.slab_block(c,-210.3,-710.,70.,21.13,2,2)
    ctx.slab_block(c,-191.,-816.7,56.,15.36,3,2)
    ctx.path(g,[(-491,-585),(-393,-550),(-347,-570),(-311,-622),(-303,-690),(-263,-719),(-238,-789)],4.92,LANE,-.164)

def southeast(c,g):
    # The asphalt edge at Y -492 coincides with the end of the more detailed neighbourhood.
    for a,b in [(-149.81,-127.39),(117.802,129.017),(402.63,445.82)]:
        plot(g,DRIVE,a,b,-959,-492 if b<400 else -371,-.155)
        for x in (a-3.01,b+3.004):ctx.planting(c,x,-953,x,-491,9.42,9.57,variation=1.337,z=-.22)
        if a>400:plot(g,TURF,421.51,427.84,-959,-378,-.119)
    plot(g,ORCHARD,-125.,117.,-632,-492)
    plot(g,EARTH,-126.,117.,-703,-639)
    plot(g,PLOT,19.6,66.,-700,-649,-.147)
    plot(g,ctx.CONCRETE,-126.,116.,-640,-630,-.153)
    plot(g,ctx.CONCRETE,8.4,89.,-627,-553,-.145)
    grove(c,-124,-33,-624,-539,8.,9.)
    grove(c,-122,-87,-540,-492,7.74)
    grove(c,1.,103.,-545,-492,9.11,8.8,.39)
    ctx.slab_block(c,41.,-567.,62.136,14.12,3,2)
    ctx.slab_block(c,56.,-651.,77.23,14.77,2,4,-.173)
    plot(g,ctx.CONCRETE,-112.,-8.11,-531.5,-492.,-.144)
    plot(g,TURF,-86.33,-32.14,-527.73,-492,-.11)
    plot(g,ctx.WALK,-60.64,-60.43,-527.73,-492,-.092)
    ctx.slab_block(c,-12.,-509.,34.,13.93,2,2,pi/2)
    plot(g,ctx.CONCRETE,132.,400.,-624.,-492.)
    for i,x in enumerate([165.75,165.95]):
        ctx.slab_block(c,x,-516.-43.87*i,62.4,15.91,4,2)
    plot(g,ctx.WALK,138.42,199.99,-613.63,-576,-.155)
    plot(g,ctx.WALK,319.91,385.11,-607.1,-507,-.152)
    plot(g,LANE,298.77,319.83,-618.13,-492.,-.164)
    def lap(rr):
        return [(248.+rr*cos(i*pi/30),-534.+rr*sin(i*pi/30)) for i in range(31)]+[(248.+rr*cos(pi+i*pi/30),-576.+rr*sin(pi+i*pi/30)) for i in range(31)]
    g.slab(ctx.MUTED,lap(39.02),-.192,.045)
    g.slab(TURF,lap(31.082),-.155,.048)
    for x in (228.,268.):g.box(ctx.TRIM,x,-555.,-.095,.21,64.85,.012)
    for y in (-587.4,-555.,-522.6):g.box(ctx.TRIM,248.,y,-.089,40.,.19,.009)
    for y in (-499.,-542.6,-590.34,-612.):ctx.planting(c,133,y,195,y,6.4,7.,z=-.157)
    ctx.planting(c,132.,-621.,399.,-621.,6.7,10.2,z=-.169)
    ctx.planting(c,294.,-615.,294.,-492.,6.3,8.5,z=-.17)


def homes(c,g):
    # Low masonry neighbourhood. Use pitched roof profiles and yards to break up mid-distance silhouettes.
    plot(g,UNPAVED,-124.,117.,-959.,-703.,-.198)
    plot(g,UNPAVED,130.,399.,-959.,-625.,-.202)
    ry=Random(17795)
    def makehouse(g,w,d,fl,m,slope):
        h=3.25*fl+.23;u=w*.5;v=d*.5
        g.base(ctx.WALL,0,0,-.16,w,d,h+.16)
        for j in range(fl):
            for s in (-1,1):
                g.box(ctx.WIN,0,s*(v+.015),j*3.25+1.74,w-1.7,.13,1.32)
                g.box(ctx.TRIM,-w*.243,s*(v+.057),j*3.25+1.74,.41,.15,1.51)
                g.box(ctx.TRIM,w*.162,s*(v+.057),j*3.25+1.74,.44,.15,1.53)
        if slope:
            w+=.56;d+=.67;u=w*.5;v=d*.5
            depth=hypot(v,1.184);a=atan2(1.184,v)
            for s in (-1,1):
                roof=[(-u,s*v,h-.162),(u,s*v,h-.162),(u,0,h+1.022),(-u,0,h+1.022)]
                if s>0:roof=roof[::-1]
                g.mesh(m,roof+[(x,y,z+.231) for x,y,z in roof],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
            g.box(m,0,0,h+1.21,w+.087,.312,.225)
        else:
            g.base(ctx.ROOF,0,0,h-.09,w+.27,d+.29,.32)
            g.base(ctx.TRIM,-.25*w,-.23*d,h+.186,3.18,2.664,1.324)
    for i in range(15):
        # A slight skew to the small lanes. Keep both through roads unobstructed.
        xa=139.+i*17.63
        if xa>=386.:break
        for j in range(16):
            y=-636.1-20.35*j
            x=xa+sin(j*.21+i*.14)*1.65
            if ry.random()<.124:
                ctx.lowtree(c,x,y,ry.uniform(5.944,10.37),-.194)
                continue
            fl=ry.choices([1,2,3],[20,62,18])[0]
            m=ry.choices([TILES,SLATE,BLUE,ctx.ROOF],[32,23,17,28])[0]
            ww=ry.choice((12.63,14.31))
            ctx.reuse(c,('town',ww,fl,m),'校外低层街坊',(x,y+ry.uniform(-2.21,2.18),-.166),
                lambda b:makehouse(b,ww,7.907,fl,m,m!=ctx.ROOF),-.064+ry.uniform(-.024,.024))
            if ry.random()>.78:ctx.lowtree(c,x-5.4,y+7.15,ry.uniform(4.86,8.56),-.172)
    for i in range(12):
        x=-109.62+i*19.42
        for j in range(11):
            y=-714.62-22.09*j
            if ry.random()<.19:
                ctx.lowtree(c,x,y,ry.uniform(5.51,9.54),-.173)
                continue
            fl=ry.choice([1,2,2,2,3])
            m=ry.choice([TILES,TILES,SLATE,BLUE,ctx.ROOF])
            ctx.reuse(c,('town',14.31,fl,m),'校外低层街坊',(x+ry.uniform(-1.,.98),y+ry.uniform(-1.94,1.89),-.163),
                lambda b:makehouse(b,14.31,7.907,fl,m,m!=ctx.ROOF),ry.uniform(-.091,-.026))
            if ry.random()>.693:ctx.lowtree(c,x+5.87,y+7.83,ry.uniform(5.31,9.723),-.17)
    for ix in (0,1,2):
        for j in range(4):
            ctx.slab_block(c,483.+79.6*ix,-696.-69.1*j,55.467,16.74,ry.choice([6,7,10,15,19]),4)
    for i in range(14):
        x=-560+i*79.41
        for j in range(2):
            if ry.random()<.3:continue
            ctx.slab_block(c,x,-1011.26-89.*j+ry.uniform(-16.9,15.38),55.467,16.74,ry.choice([4,6,7,10]),4)
def build(parent):
    c=collection('南部远景 · 林地、湖岸和低层街坊（示意）',parent)
    r.seed(238953)
    save=ctx.R.getstate()
    ctx.R.seed(81309)
    for name,col in [(BLUE,'5D7C96'),(SLATE,'777673'),(LAKE,'405850'),(UNPAVED,'A19B89')]: mat(name,col,.796 if name!=LAKE else .314,0.,.267)
    for name,f,center in [('湖岸',park,(-382,-608,0)),('林地与邻院',southeast,(141,-541,0)),('街坊',homes,(130,-766,0))]:
        g=Geo()
        f(c,g)
        g.finish('南方远景 · '+name,c,center)
    ctx.R.setstate(save)
