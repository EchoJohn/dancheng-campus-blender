"""Campus hardscape. Main entrance bed at the local origin, north along positive Y."""
from construction import *
import random
import sitework
R=random.Random(3210)
CAMPUS=[(-108.6,-7.63),(111.7,-7.63),(111.7,485.19),(-106.0,485.19),(-120.1,470.5),(-120.1,5.53)]

def tiled(k,c1,c2,j,sz,sy,grout=.004,bond=0):
    m=mat(k,c1,.731,0,.238)
    nt=m.node_tree;b=bsdf(m)
    pos=next(t for t in nt.nodes if t.type=='NEW_GEOMETRY')
    brick=node(nt,'ShaderNodeTexBrick',-582,-175)
    brick.offset=bond
    brick.offset_frequency=2
    brick.inputs['Color1'].default_value=lin(c1)
    brick.inputs['Color2'].default_value=lin(c2)
    brick.inputs['Mortar'].default_value=lin(j)
    brick.inputs['Scale'].default_value=1.
    brick.inputs['Brick Width'].default_value=sz
    brick.inputs['Row Height'].default_value=sy
    brick.inputs['Mortar Size'].default_value=grout
    brick.inputs['Mortar Smooth'].default_value=.86
    nt.links.new(pos.outputs['Position'],brick.inputs['Vector'])
    mix=node(nt,'ShaderNodeMixRGB',-155,224,blend_type='MULTIPLY')
    mix.inputs[0].default_value=.307
    nt.links.new(b.inputs['Base Color'].links[0].from_socket,mix.inputs[2])
    nt.links.new(brick.outputs['Color'],mix.inputs[1])
    nt.links.new(mix.outputs[0],b.inputs['Base Color'])
    bump=node(nt,'ShaderNodeBump',-137,-107)
    bump.invert=True
    bump.inputs['Distance'].default_value=.0071
    bump.inputs['Strength'].default_value=.36
    nt.links.new(brick.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'],b.inputs['Normal'])
    return m

def surface():
    sitework.palette()
    tiled('square · 浅色花岗岩','C5BEAB','D3CCBE','817A6D',.608,.608,.0039)
    tiled('square · 路缘','AB9C8B','A79887','82796D',.6,1.2,.005)
    tiled('square · 海棠红','B98572','B17C6D','876959',.26,.13,.003,.5)
    tiled('square · 银灰','AEA79A','BFB7A8','836E5E',.65,.325,.0033,.5)
    tiled('square · 浅褐地砖','C7A08D','C4A796','9D8373',.42,.42,.0025,0)
    mat('square · 路面','AEA79A',.77,0,.44)
    mat('ironcover','53554F',.54,.4,.267)
    mat('hwall','B5B5AB',.67,.02,.31)
    mat('fence_blue','39707E',.429,.36,.12)
    mat('inset','736455',.631,.16,.22)
    mat('benchwood','854B2C',.5,.02,.25)
    mat('notice_white','EDE7D4',.57)
    mat('notice_blue','257292',.394,.147)
    mat('notice_glow','76A7BB',.427,.02)
    mat('宣传栏 · 枞绿印刷','547C71',.625)
    mat('宣传栏 · 照片衬纸','DBDBC9',.628)
    mat('land_school','496741',.769,0,.681)
    mat('bin_green','286458',.5,.04)
    mat('court_mute','6F8E85',.69,0,.43)

def paving(root):
    c=collection('场地 · 铺装与园路',root)
    g=Geo()
    g.slab('square · 路面',CAMPUS,-.351,.351)
    g.finish('校内基准面 · 围墙内',c,(0,239,0))
    sitework.square(c)
    sitework.drains(c)
    g.base('square · 浅色花岗岩',0,156.18,-.037,23.841,43.11,.048)
    for s in (-1,1):
        g.base('square · 路缘',s*19.99,63.32,-.081,.478,151.58,.091)
        g.box('inset',s*19.586,63.35,.011,.096,151.5,.005)
        g.box('square · 路缘',s*14.57,61.56,.009,.233,145.62,.004)
        g.box('square · 路缘',s*14.872,61.56,.009,.078,145.62,.004)
        g.base('square · 海棠红',s*61.48,44.22,-.101,82.47,65.3,.107)
        g.base('square · 银灰',s*62.61,101.82,-.095,85.56,49.9,.101)
        g.base('square · 浅褐地砖',s*61.08,129.28,-.099,82.2,5.7,.106)
        g.base('square · 银灰',s*23.82,-.31,-.081,7.226,23.816,.088)
        g.base('square · 海棠红',s*58.897,7.656,-.041,70.84,3.3,.048)
        # terminating concrete court banding and fine inset drainage strips
        for i in range(7):
            g.base('square · 路缘',s*56.36,16.834+i*10.1,0,69.31,.164,.008)
        for xx in [20.36,24.59]:g.base('stone',s*xx,43.25,-.058,.13,61.836,.069)
        for y in (31.18,49.92,74.055,105.61,125.56):
            g.base('inset',s*10.047,y,.008,19.931,.056,.004)
        # Side route wraps the teaching blocks
        g.base('concrete',-110.09 if s<0 else 106.14,132.72,-.057,8.46 if s<0 else 5.09,231.38,.062)
    g.base('square · 浅色花岗岩',0,168.45,-.096,212.04,18.0,.1078)
    g.base('square · 银灰',0,182.04,-.071,210.12,9.18,.08)
    g.base('square · 银灰',0,255.66,-.091,227.22,12.83,.1)
    g.base('square · 浅色花岗岩',31.14,370.36,-.091,9.34,225.38,.1)
    for x in (-38.316,38.214):
        g.base('square · 银灰',x,215.5,-.09,8.94,66.12,.099)
    g.finish('广场 · 拼花与排水',c,(0,84,0))
    # Two repeated dark strips are visible on both sides. No court markings can be verified.
    for s in (-1,1):
        for j in range(9):
            x=s*(36.13+j*6.175)
            g.base('square · 路缘',x,63.80,.005,.07,26.690,.005)
        for j in range(4):g.base('square · 路缘',s*60.919,53.87+j*6.208,.005,49.533,.072,.004)
        for y,d in [(112.98,5.86),(120.576,5.17)]:
            x=-52.48 if s<0 else 57.51
            g.base('court_mute',x,y,-.05,26.84 if s<0 else 25.18,d,.063)
    g.finish('内院铺面 · 青色条带用途待核',c,(0,94,0))

def rectbed(g,x,y,w,d,h=.146,material='grass'):
    g.base('concrete',x,y,.002,w,d,h)
    g.base(material,x,y,h-.044,w-.224,d-.224,.066)
    for sign in [-1,1]:
        g.base('cap',x,y+sign*(d*.5-.067),h+.001,w+.004,.131,.035)
        g.base('cap',x+sign*(w*.5-.067),y,h+.001,.131,d-.261,.035)

def front_land(root):
    c=collection('教学广场 · 香樟与花池',root)
    g=Geo()
    for s in (-1,1):
        # Flanking gate beds and two small triangular entrance islands
        rectbed(g,s*64.93,-4.96,74.48,4.92,.138)
        hedge(c,s*64.91,-6.654,73.625,.819,.566,.161,'green')
        for j in range(13):
            tree(c,s*(29.9+5.82*j),-4.71+R.uniform(-.41,.27),R.uniform(6.51,9.99),'round' if j%3==0 else 'broad',.17)
        rectbed(g,s*64.851,13.54,72.52,4.419)
        hedge(c,s*64.845,12.18,71.527,.888,.623,.172,'red')
        for j in range(13):
            x=s*(30.6+5.51*j);tree(c,x,13.97,R.uniform(5.06,7.08),'broad',.168)
            tree(c,x+s*2.08,14.45,R.uniform(1.37,2.18),'shrub',.168)
        rectbed(g,s*23.617,21.909,5.434,16.956)
        hedge(c,s*21.735,21.908,.914,15.677,.591,.168,'green')
        hedge(c,s*24.011,29.295,3.55,1.391,.528,.168,'lime')
        for j in range(4):
            tree(c,s*(23.9+R.uniform(-.58,.58)),15.98+3.642*j,R.uniform(5.726,7.546),'round',.168)
        tree(c,s*24.394,10.024,6.283,'conifer',.02)
        for j in range(8):tree(c,s*(23.33+R.uniform(-.32,1.46)),15.147+j*1.88,R.uniform(.9,1.86),'shrub',.16)
        # Beds between the two teaching blocks
        rectbed(g,s*30.375,63.265,7.02,23.17)
        hedge(c,s*27.747,63.264,1.131,22.55,.702,.165,'green')
        hedge(c,s*32.981,63.265,.829,22.41,.604,.16,'lime')
        for j in range(5):
            tree(c,s*(30.51+R.uniform(-.66,.85)),54.37+j*4.52,R.uniform(5.321,8.749),'red' if j==3 else 'round',.165)
            tree(c,s*29.29,55.179+j*4.08,R.uniform(1.245,2.153),'shrub',.168)
        rectbed(g,s*30.38,77.36,17.59,3.13)
        hedge(c,s*30.38,76.57,16.757,.986,.517,.17,'green')
        for j in range(7):tree(c,s*(22.91+2.442*j),77.63,R.uniform(1.29,2.37),'shrub',.166)
        # Formal landscaping in front of the administration building
        rectbed(g,s*51.60,130.81,37.851,5.617)
        hedge(c,s*51.617,128.777,37.074,1.027,.586,.165,'green')
        hedge(c,s*51.617,132.72,37.068,.94,.611,.165,'lime')
        for i in range(7):
            u=s*(34.671+5.49*i)
            tree(c,u,130.30+R.uniform(-.274,.42),R.uniform(5.98,8.72),'round' if i%3!=1 else 'broad',.17)
            tree(c,u-s*1.159,129.717,R.uniform(1.62,2.319),'shrub',.17)
        rectbed(g,s*20.87,130.766,16.745,5.74)
        hedge(c,s*20.87,128.427,16.262,.948,.586,.165,'green')
        for i in range(3):
            tree(c,s*(15.37+5.28*i),131.166,R.uniform(6.67,9.181),'round',.17)
            tree(c,s*(17.69+4.47*i),130.4,R.uniform(1.47,2.28),'shrub',.17)
        for j in range(5):
            tree(c,s*(16.87+2.68*j),129.497,R.uniform(.752,1.03),'shrub',.17)
        for j in range(7):
            x=s*(39.7+8.81*j)
            tree(c,x,102.517,R.uniform(4.394,5.641),'poplar',.095)
            rectbed(g,x,102.512,2.118,1.761,.071)
        for j in range(5):
            tree(c,s*(78.871+4.68*j),125.892,R.uniform(5.90,7.649),'broad',.12)
            rectbed(g,s*(78.871+4.68*j),125.892,1.952,2.114,.089)
        for j in range(5):
            lamp(c,s*25.52,[8.5,42,57.38,75.13,121.96][j],pi/2,6.86)
        for j in range(5):lamp(c,s*(39.22+j*13.93),126.47,0,6.451)
        for j in range(4):
            lamp(c,s*(37.75+j*20.82),16.65,0,6.632)
    g.finish('教学广场 · 石砌绿地边界',c,(0,72,0),.017)

def rear_green(root):
    c=collection('运动区 · 行道树与绿地',root)
    g=Geo()
    # The west edge is a continuous double row with entrances left clear.
    for y1,y2 in [(7.91,246.42),(264.92,471.12)]:
        rectbed(g,-116.541,(y1+y2)/2,6.331,y2-y1,.109)
        hedge(c,-114.381,(y1+y2)/2,.821,y2-y1-1.22,.814,.154,'green')
        for j in range(int((y2-y1)/5.31)):
            y=y1+2.16+j*5.31
            tree(c,R.uniform(-117.83,-115.337),y,R.uniform(8.91,13.36),'poplar' if j%4==0 else 'broad',.137)
            if j%2==0:tree(c,-114.81,y+1.668,R.uniform(5.53,9.126),'conifer',.13)
    # Keep all three passages clear, including the sides of the raised kerb.
    for y1,y2 in [(262.871,317.045),(323.055,373.945),(379.055,447.945),(451.055,479.891)]:
        rectbed(g,22.685,(y1+y2)*.5,6.941,y2-y1,.098)
        hedge(c,25.267,(y1+y2)/2,1.07,y2-y1-.83,.61,.123,'green')
        for j in range(int((y2-y1)/4.96)):
            y=y1+2.17+j*4.96
            tree(c,22.613+R.uniform(-.957,.782),y,R.uniform(4.625,7.68),'round' if j%4!=0 else 'poplar',.133)
            if j%2: tree(c,20.719,y+1.576,R.uniform(1.37,2.157),'shrub',.123)
    for y1,y2 in ((317.087,323.013),(373.987,379.013),(447.987,451.013)):
        g.base('square · 银灰',25.013,(y1+y2)*.5,-.041,12.007,y2-y1,.055)
        for ys in (y1+.089,y2-.089):g.base('地面 · 水刷石压条',25.016,ys,.011,11.999,.143,.0058)
    for i in range(11):
        t=268.45+19.974*i
        if 446<t<452:t=445.94
        lamp(c,25.88,t,0,6.912)
    for i in range(17):
        x=-92.44+i*6.87
        if min(abs(x+63.5),abs(x+12.5))<2.142:
            x-=2.286 if min(abs(x+63.5),abs(x+12.5))<.7 else 1.762
        rectbed(g,x,268.342,1.255,1.141,.079)
        tree(c,x,268.349,R.uniform(4.219,6.433),'broad',.106)
    for x in (-63.5,-12.5):
        g.base('square · 银灰',x,265.196,-.035,3.16,7.411,.048)
        for s in (-1,1):g.base('地面 · 水刷石压条',x+s*1.526,265.196,.012,.101,7.41,.0036)
    # perimeter of the north bend
    rectbed(g,-39.18,482.602,127.172,4.777,.094)
    for i in range(22):
        x=-99.17+5.693*i
        tree(c,x,R.uniform(481.4,483.662),R.uniform(8.358,11.522),'poplar' if i%4 else 'round',.113)
    for j in range(6):tree(c,-106.48+4.48*j,470.50+1.74*j,R.uniform(6.15,9.82),'round',.071)
    for j in range(4):tree(c,-18.30+3.93*j,476.631,R.uniform(5.25,7.09),'broad',.097)
    for x,y,w,d in [(-106.65,279.749,10.494,24.402),(-99.301,470.491,16.13,12.56),(-12.684,476.293,16,7.26)]:
        rectbed(g,x,y,w,d,.091)
    for j in range(5):tree(c,-107.7,269.951+4.551*j,R.uniform(7.23,11.49),'broad',.105)
    # East boundary and farther planting
    for y1,y2 in [(7.28,180.149),(248.49,265.12)]:
        rectbed(g,109.792,(y1+y2)/2,3.094,y2-y1,.098)
        for i in range(int((y2-y1)/6.03)):
            tree(c,109.82,y1+3.41+i*6.03,R.uniform(6.782,9.86),'poplar' if i%2==0 else 'round',.119)
    rectbed(g,73.623,482.573,74.877,4.711,.093)
    for j in range(11): tree(c,40.385+j*6.621,482.752,R.uniform(5.62,8.65),'poplar',.115)
    for y in [35.5,85.9,123.68,164.39,210,239.17]:
        lamp(c,-112.972,y,pi/2)
        if y<178:lamp(c,108.68,y,pi/2)
    for j in range(10):
        x=-103.04+j*21.548; lamp(c,x,248.98,pi/2,7.36)
    g.finish('行道树绿地与树池',c,(0,295,0))

def fencing(root):
    c=collection('校界 · 砌筑立柱与铁艺栏杆',root)
    sources={}
    def run(x0,y0,x1,y1):
        length=math.hypot(x1-x0,y1-y0)
        n=max(1,round(length/5.04))
        for j in range(n):
            key=(max(y0,y1)<0, j%4!=1 or max(y0,y1)>=0)
            if key not in sources:obj=sources[key]=sitework.rail_module(c,*key)
            else:obj=dupe(sources[key],'校界 · 栏杆',c)
            obj.scale=(length/(5.04*n),1,1);obj.rotation_euler.z=atan2(y1-y0,x1-x0)
            obj.location=(x0+j*(x1-x0)/n,y0+j*(y1-y0)/n,0)
    run(-108.6,-7.63,-27.28,-7.63)
    run(-27.28,-7.63,-26.861,-2.92)
    run(26.861,-2.97,27.28,-7.63)
    run(27.28,-7.63,111.7,-7.63)
    run(111.7,-7.63,111.7,485.19)
    run(111.7,485.19,36.3,485.19)
    run(25.61,485.19,-106.0,485.19)
    run(-106.,485.19,-120.1,470.5)
    run(-120.1,470.5,-120.1,263.3)
    run(-120.1,248.77,-120.1,5.53)
    run(-120.1,5.53,-108.6,-7.63)
    g=Geo()
    for x,y,a,w in [(30.964,485.19,0,10.94),(-120.1,256.06,pi/2,14.79)]:
        f=Wall(g,x,y,a)
        for s in (-1,1):
            f.base('stone',s*(w*.5-.223),0,-.012,.83,.858,2.95)
            f.base('cap',s*(w*.5-.223),0,2.94,.911,.94,.148)
        for i in range(round(w*6.05)):
            f.base('steel',i*.16-w*.5,0,.164,.037,.048,1.943)
        for z in [.226,.46,1.88,2.067]:f.box('steel',0,0,z,w,.074,.071)
    g.finish('北侧与西侧 · 围栏门',c)

def furniture(root):
    c=collection('校园小品 · 宣传栏和座椅',root)
    g=Geo()
    source=sitework.notice(c)
    bench=sitework.bench_proto(c)
    bin0=sitework.bin_proto(c)
    for side in (-1,1):
        for k,(x,y) in enumerate([(26.241,55.12),(26.241,61.409),(26.241,67.698),(32.36,112.8),(32.36,119.36)]):
            o=source if side<0 and k==0 else dupe(source,'双联宣传栏',c)
            o.location=(side*x,y,.006)
            o.rotation_euler.z=-side*pi/2
        rectbed(g,side*34.824,116.0,3.03,15.825,.156)
        hedge(c,side*33.85,116.0,.664,15.024,.595,.178)
        for k in range(3):
            tree(c,side*34.851,110.626+5.38*k,6.487+(k%2)*.993,'round',.178)
        # timber benches and twin sorting bins along the courtyards
        for j,(x,y) in enumerate([(23.82,46.42),(26.155,72.73),(28.994,106.191),(36.411,126.59),(97.34,108.76),(81.631,165.241),(38.9,162.47)]):
            a=-side*pi/2
            ht=.0118 if y>150 else .006
            for src0,delta,nm in ((bench,0,'座椅 · 木钢座'),(bin0,1.866,'分类桶 · 双投口')):
                o=src0 if side<0 and j==0 else dupe(src0,nm,c)
                o.location=(side*x+delta*cos(a),y+delta*sin(a),ht)
                o.rotation_euler.z=a
    g.finish('宣传栏边 · 石砌树池',c,(0,116,0))

def build():
    finishes();surface()
    root=collection('08 · 校园地面与绿化')
    paving(root);front_land(root);rear_green(root);fencing(root);furniture(root)
    import groundcover
    groundcover.campus(root)
