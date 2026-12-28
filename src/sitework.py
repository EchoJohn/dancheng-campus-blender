"""Main square surfacing, genuine open slot grates, cover hardware and continuous paths."""
from dc import *
from craft import capbox,lathe,arch,panel,sweep
from construction import Wall

def palette():
    for k,c,r,mt,g in [
        ('地面 · 板缝砂浆','79786F',.85,0,.51),('地面 · 铁锈边','574C40',.7,.41,.38),
        ('树池 · 球墨铸铁','424A45',.56,.48,.21),('地面 · 渗水槽','171D1B',.81,.025,.34),
        ('地面 · 浅灰火烧板','C7BFB1',.6,0,.29),('地面 · 晶点灰板','BDB9AF',.63,0,.34),
        ('地面 · 浅米黄板','C8BFAB',.62,0,.29),('地面 · 水刷石压条','96948F',.58,0,.31),
        ('地面 · 孔隙深灰','74736F',.71,0,.28),('围栏 · 乳黄灯罩','E6D5A0',.36,.04,.14),
        ('围栏 · 方砖','BABBB3',.73,.04,.36),('围栏 · 石帽浅灰','C4C6BD',.66,.03,.21),
        ('围栏 · 不锈钢尖头','CFD3CE',.25,.73,.24),('围栏 · 榫槽','244856',.48,.35,.21),
        ('围栏 · 浅灰小砖','ACB0AC',.73,0,.26)]:
        mat(k,c,r,mt,g)
    for k in ('地面 · 浅灰火烧板','地面 · 晶点灰板','地面 · 浅米黄板'):
        b=bsdf(k);nt=MATS[k].node_tree
        seed=node(nt,'ShaderNodeNewGeometry',-960,440)
        r=node(nt,'ShaderNodeMapRange',-730,440)
        r.label='每块石板独立明度'
        r.inputs[3].default_value=.922;r.inputs[4].default_value=1.052
        nt.links.new(seed.outputs['Random Per Island'],r.inputs[0])
        mix=node(nt,'ShaderNodeMixRGB',-102,304,blend_type='MULTIPLY')
        mix.inputs[0].default_value=1.
        nt.links.new(b.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
        nt.links.new(r.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],b.inputs['Base Color'])

DRAINS=(16.55,34.731,47.29,63.205,78.0,104.31,122.82,164.56,175.6,253.97,259.42)
COVERS=[(14.34 if i%2 else -14.34,16.41+i*11.45) for i in range(10)]
def flagstone(g,k,x0,y0,x1,y1,z,bevel):
    # Shallow arris around each slab. The backing mass supports the open joints.
    if x1-x0<.018 or y1-y0<.018:return
    v=[]
    for off,h in [(0.,.0017),(0.,z-bevel),(bevel,z)]:
        v.extend(((x0+off,y0+off,h),(x1-off,y0+off,h),(x1-off,y1-off,h),(x0+off,y1-off,h)))
    fs=[(3,2,1,0),(8,9,10,11)]
    fs.extend((r+i,r+(i+1)%4,r+4+(i+1)%4,r+4+i) for i in range(4) for r in (0,4))
    g.mesh(k,v,fs)

def square(c):
    rng=random.Random(614024)
    # 65 nominal modules across, estimated from the visible pot row, paving courses and gate piers.
    # The 4 mm joints and 1.5 mm edge break are design assumptions, not a measured tile survey.
    dx=39.52/65;dy=151.45/249
    slots=('地面 · 浅灰火烧板','地面 · 晶点灰板','地面 · 浅米黄板')
    pieces=0
    for band in range(9):
        g=Geo();l=band*28;r=min(249,(band+1)*28)
        if r<=l:break
        g.base('地面 · 板缝砂浆',0,-12.475+(l+r)*.5*dy,-.113,39.52,(r-l)*dy,.1155)
        for j in range(l,r):
            y=-12.475+j*dy
            for i in range(65):
                x=-19.76+i*dx
                t=rng.random()
                k=slots[0 if t<.739 else 1 if t<.89 else 2]
                gap=rng.uniform(.00174,.00263)
                h=.008+rng.uniform(-.00051,.00041)
                # Stone cuts surrounding the square grates are made before the bevel.
                clips=[]
                if 17.16<abs(x+.5*dx)<19.14:
                    clips.extend((18.155*(1 if x>0 else -1),yy,.251) for yy in DRAINS if abs(y-yy)<.96)
                if 13.25<abs(x+.5*dx)<15.36:
                    clips.extend((xx,yy,.343) for xx,yy in COVERS if abs(y-yy)<1.02 and x*xx>0)
                rects=[(x+gap,y+gap,x+dx-gap,y+dy-gap)]
                for cx,cy,half in clips:
                    tmp=[]
                    for a,b,d,e in rects:
                        lo,hi,bot,top=max(a,cx-half),min(d,cx+half),max(b,cy-half),min(e,cy+half)
                        if hi<=lo or top<=bot:tmp.append((a,b,d,e));continue
                        for p,q,s,t0 in ((a,b,d,bot),(a,top,d,e),(a,bot,lo,top),(hi,bot,d,top)):
                            if s-p>.018 and t0-q>.018:tmp.append((p,q,s,t0))
                    rects=tmp
                for a,b,d,e in rects:
                    flagstone(g,k,a,b,d,e,h,rng.uniform(.00125,.0019));pieces+=1
        ob=g.finish('广场面层 · 火烧板第 %02d 段'%(band+1),c,(0,-12.475+(l+r)*.5*dy,0))
        ob['铺装推定']='浅色花岗石 · 65 × 249 基础模数，局部按雨箅及检修口套裁'
        ob['分格尺寸_m']=[dx,dy]
    print('Plaza stone pieces',pieces,flush=True)

def grate(g,x,y,z,rot=0,adapt=False):
    w=Wall(g,x,y,rot)
    w.box('地面 · 渗水槽',0,0,z-.0052,.492,.491,.007)
    for s in (-1,1):
        w.box('地面 · 水刷石压条',0,s*.228,z,.496,.042,.015)
        w.box('地面 · 水刷石压条',s*.228,0,z,.042,.411,.015)
        w.box('地面 · 铁锈边',0,s*.197,z+.002,.416,.023,.009)
        w.box('地面 · 铁锈边',s*.198,0,z+.002,.021,.369,.009)
        w.box('ironcover',s*.184,0,z+.0028,.018,.365,.0098)
        for t in (-1,1):
            w.rod('steel',(s*.221,t*.222,z+.006),(s*.221,t*.222,z+.011),.009,6)
    for j in range(11):
        w.box('ironcover',0,(j-5)*.035,z+.004,.355,.014,.009)
    w.box('ironcover',0,0,z+.003,.018,.372,.01)

def drains(c):
    g=Geo();t=Geo()
    for i,y in enumerate(DRAINS):
        for side in (-1,1):
            grate(g,side*18.155,y,.0062 if y<139 else (.0142 if y<187 else .012),pi/2 if i%3==0 else 0)
    for i,(x,y) in enumerate(COVERS):
        capbox(t,'地面 · 水刷石压条',x,y,-.009,.681,.681,.017,.024)
        lathe(t,'地面 · 铁锈边',x,y,[(.326,.006),(.324,.011),(.308,.015),(.294,.014),(.291,.008)],40,True)
        t.cyl('地面 · 渗水槽',x,y,.009,.296,.006,48)
        t.cyl('ironcover',x,y,.013,.281,.004,48)
        for r in (.266,.246,.185,.104):
            lathe(t,'树池 · 球墨铸铁',x,y,[(r,.014),(r,.018),(r-.009,.018),(r-.009,.014)],32,True)
        for j in range(32):
            a=tau*j/32+i*.231
            for d in (.145,.215):
                t.box('树池 · 球墨铸铁',x+d*cos(a),y+d*sin(a),.016,.043,.011,.004,a+.415)
        for s in (-1,1):
            capbox(t,'地面 · 渗水槽',x+s*.129,y,.018,.029,.067,.0025,.012)
        t.cyl('地面 · 水刷石压条',x,y,.0159,.099,.004,24)
    g.finish('广场 · 实体雨箅及铸铁框',c,(0,89,0))
    t.finish('广场 · 球墨铸铁检修盖',c,(0,76,0))

def rail_module(c,close,globe):
    from craft import brickpillar
    g=Geo();L=5.04
    # Continuous masonry plinth, stone drip, ceramic-faced piers and square hollow steel pickets.
    g.base('地面 · 孔隙深灰',L*.5,0,-.034,L,.349,.127)
    g.base('hwall',L*.5,0,.087,L,.333,.216)
    g.base('围栏 · 石帽浅灰',L*.5,0,.296,L,.388,.076)
    if close:
        for j in range(9):
            g.base('stone',(j+.5)*L/9,0,.09,L/9-.006,.35,.171)
        g.base('围栏 · 榫槽',L*.5,0,.37,L-.49,.079,.034)
        for s in (-1,1):g.box('seam',L*.5,s*.177,.29,L,.008,.011)
    brickpillar(g,0,0,.532,.52,2.204,.004,body='围栏 · 方砖',globe=globe,detail=close)
    for z in (.471,1.87,2.103):
        g.box('fence_blue',L*.5,0,z,L-.48,.078,.069)
        if close:
            g.box('围栏 · 榫槽',L*.5,.006,z-.031,L-.526,.075,.012)
            for x in (.285,L-.285):g.box('围栏 · 不锈钢尖头',x,0,z,.057,.109,.092)
    cnt=30 if close else 27
    for i in range(cnt):
        x=.351+i*(L-.702)/(cnt-1);peak=2.354 if i%2==0 else 2.302
        if close:
            g.cyl('metal',x,0,(.376+peak-.123)*.5,.0152,peak-.123-.376,8)
            g.cyl('围栏 · 不锈钢尖头',x,0,peak-.123,.025,.036,8)
            g.cyl('围栏 · 不锈钢尖头',x,0,peak-.091,.023,.034,8,.037)
            g.rod('围栏 · 不锈钢尖头',(x,0,peak-.077),(x,0,peak),.037,6,0)
            for z in (.462,1.876,2.104):
                g.rod('围栏 · 不锈钢尖头',(x,-.033,z),(x,-.046,z),.0092,6)
        else:
            g.base('metal',x,0,.365,.026,.029,peak-.46)
            g.rod('alum',(x,0,peak-.104),(x,0,peak),.033,5,0)
    return g.finish(('校园路 · 砖柱栏杆' if close else '栏杆与球灯')+(' · 灯柱' if globe else ' · 平帽'),c)

def graphic(g,w,x,z,seed):
    """Layered inserts suggest a school notice layout. No invented student text, portraits or numbers."""
    rng=random.Random(seed)
    blue='宣传栏 · 枞绿印刷';light='宣传栏 · 照片衬纸'
    w.box('notice_white',x,-.074,z,2.318,.024,1.407)
    w.box('notice_glow',x,-.092,z+.578,2.296,.008,.229)
    w.box(blue,x,-.092,z-.605,2.293,.009,.155)
    for k in range(9):
        u=x+(-1.124+.247*k)
        w.box('notice_blue',u+.101,-.097,z+.498+.006*(k%3),.239,.006,.06+.012*(k%3))
    # A small school elevation in white linework in the header.
    for sign in (-1,1):
        u=x+.29*sign
        w.box('white',u,-.101,z+.538,.405,.004,.081)
        for q in range(5):
            for floor in (0,1):
                w.box('notice_blue',u+(q-2)*.076,-.104,z+.521+floor*.038,.058,.003,.022)
    w.box('white',x,-.101,z+.551,.167,.004,.126)
    w.box('notice_blue',x,-.104,z+.532,.086,.003,.095)
    for j in range(3):
        xx=x+(j-1)*.759;dc='notice_blue' if j==1 else blue
        w.box(light,xx,-.091,z-.026,.728,.009,.929)
        w.box('notice_white',xx,-.097,z-.027,.696,.006,.895)
        w.box(dc,xx,-.102,z+.375,.623,.005,.061)
        w.box('notice_glow',xx,-.102,z+.182,.602,.006,.261)
        # Miniature architectural vignette on paper. Geometry, not photo textures.
        for side in (-1,1):
            w.box('white',xx+side*.156,-.107,z+.158,.174,.005,.159)
            for row in range(3):
                w.box(dc,xx+side*.156,-.11,z+.112+row*.043,.133,.003,.024)
        w.box('notice_white',xx,-.108,z+.146,.121,.006,.137)
        w.box(blue,xx,-.11,z+.084,.583,.006,.038)
        for line in range(8):
            length=rng.uniform(.321,.558) if line in (0,4,7) else rng.uniform(.536,.594)
            w.box('宣传栏 · 油墨',xx-.293+length*.5,-.103,z+.016-line*.056,length,.004,.008)
            if line==3:w.box('notice_glow',xx,-.102,z+.0005-line*.056,.585,.003,.0041)

def notice(c):
    mat('宣传栏 · 油墨','64645E',.68)
    g=Geo();w=Wall(g,0,0)
    for j in (-1,0,1):
        x=j*2.468
        w.rod('metal',(x,0,.006),(x,0,2.447),.047,14)
        capbox(g,'steel',x,0,-.001,.267,.337,.078,.024)
        lathe(g,'trim',x,0,[(.084,.074),(.084,.099),(.07,.132),(.061,.168),(.052,.175)],14)
        for dx in (-.083,.083):
            for dy in (-.115,.115):g.cyl('metal',x+dx,dy,.092,.019,.031,6)
        g.cyl('trim',x,0,2.414,.073,.063,12)
        g.ball('metal',x,0,2.488,.095,.095,.112,16,9)
    for s in (-1,1):
        x=s*1.234
        panel(w,'trim',x,0,1.421,2.429,1.56,.123,.042)
        graphic(g,w,x,1.421,s+21)
        for j in (-1,1):
            w.box('alum',x+j*1.179,-.082,1.421,.054,.077,1.494)
            w.box('alum',x,-.084,1.421+j*.734,2.344,.079,.049)
            w.box('steel',x,-.103,1.421+j*.699,2.32,.012,.012)
            w.box('metal',x+j*.818,-.119,2.142,.153,.043,.039)
            for i in (-1,1):w.rod('steel',(x+j*1.173,-.119,1.421+i*.731),(x+j*1.173,-.127,1.421+i*.731),.014,8)
        w.box('steel',x,-.109,.686,.107,.036,.061)
        w.rod('brass',(x,-.124,.69),(x,-.141,.69),.017,10)
        w.box('black',x,-.143,.688,.004,.004,.01)
        sweep(g,'metal',[(x+1.231*i/13,0,.131+.402*(1-(i/13)**2)) for i in range(-13,14)],.028,10)
        for j in (-1,1):
            w.rod('metal',(x+j*.803,0,.361),(x+j*.803,0,.626),.019,8)
    sweep(g,'metal',[(.761*i/14,0,2.377+.24*(1-(i/14)**2)) for i in range(-14,15)],.027,10)
    for s in (-1,1):w.rod('metal',(s*.761,0,2.377),(s*2.466,0,2.377),.031,12)
    for z in (.618,2.254):w.rod('metal',(-2.501,0,z),(2.501,0,z),.033,10)
    for q in (-1,1):w.rod('trim',(q*1.17,0,2.254),(q*1.17,0,2.381),.031,10)
    ob=g.finish('宣传栏 · 双联弧顶与纸面插页',c)
    ob['说明']='橱窗内为抽象建筑示意及版式，未复制或虚构校内个人资料。'
    return ob

def bench_proto(c):
    # Bench fronts face local -Y. Steel strap supports meet curved back slats.
    g=Geo()
    for u in (-.738,.738):
        for d in (-.201,.201):
            capbox(g,'steel',u,d,.0,.143,.155,.041,.022)
            g.rod('steel',(u,d,.021),(u,d*.79,.421),.03,10)
            for q in (-1,1):g.cyl('trim',u+q*.047,d,.047,.012,.017,6)
        g.box('steel',u,0,.418,.071,.597,.061)
        sweep(g,'steel',[(u,.185,.31),(u,.239,.461),(u,.276,.542),(u,.333,.764),(u,.373,.993)],.031,10)
        arch(g,'steel',(u,-.196),(u,.229),.684,.308,.022,.078,6,9)
        capbox(g,'benchwood',u,.003,.684,.071,.325,.027,.023)
    g.rod('steel',(-.73,-.168,.259),(.73,-.168,.259),.027,10)
    g.rod('steel',(-.733,.176,.373),(.733,.176,.373),.027,10)
    # Each board is a true solid and each screw rests on a board.
    for j in range(6):
        t=(j-2.5)*.093
        capbox(g,'benchwood',0,t,.442,1.934,.079,.05,.013,n=3)
        for u in (-.737,.737):g.cyl('metal',u,t,.493,.009,.004,8)
    for j in range(4):
        y=.214+j*.025;z=.572+j*.112
        w=Wall(g,0,y)
        panel(w,'benchwood',0,0,z,1.924,.096,.062,.012,n=3)
        for u in (-.737,.737):
            w.rod('metal',(u,-.039,z),(u,.066,z),.0097,8)
    return g.finish('座椅 · 栗色木板与铸钢扶手',c,bevel=.0021)

def bin_proto(c):
    g=Geo()
    w=Wall(g,0,0)
    capbox(g,'steel',0,0,0,1.047,.557,.091,.049)
    capbox(g,'trim',0,0,.073,1.014,.542,.041,.042)
    for s in (-1,1):
        col='bin_green' if s>0 else 'notice_blue'
        u=s*.245
        capbox(g,col,u,0,.102,.454,.489,.602,.036)
        panel(w,col,u,-.245,.392,.405,.551,.014,.018)
        panel(w,'trim',u,-.251,.455,.199,.167,.009,.019)
        panel(w,'notice_white',u,-.258,.455,.185,.152,.008,.011)
        for j in range(3):
            a=j*tau/3;d=a+tau/3
            x0=u+.055*cos(a);z0=.455+.055*sin(a)
            x1=u+.055*cos(d);z1=.455+.055*sin(d)
            w.rod(col,(x0,-.265,z0),(x1,-.265,z1),.008,6)
        w.box('南门 · 阴影黑' if '南门 · 阴影黑' in MATS else 'black',u,-.022,.753,.434,.019,.199)
        w.box('black',u,-.12,.701,.414,.193,.032)
        for d in (-1,1):capbox(g,col,u+d*.202,-.004,.687,.046,.458,.187,.009)
        w.box('trim',u,-.219,.711,.424,.076,.027)
        w.box('metal',u,-.264,.583,.121,.031,.017)
        for j in range(4):w.box('steel',u,-.252,.167+.022*j,.23,.012,.007)
        w.box('steel',s*.487,.004,.53,.024,.338,.89)
    capbox(g,'steel',0,0,.863,1.049,.574,.041,.047)
    capbox(g,'trim',0,0,.901,1.055,.578,.053,.053)
    capbox(g,'steel',0,0,.952,1.026,.556,.026,.038)
    return g.finish('分类桶 · 双投口与翻门',c)
