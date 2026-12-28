"""Two dining halls facing the garden. Plan and set-backs follow garden_grid.png.

The screen and mullion model stops at an opaque inner reveal. No interior rooms or
imaginary furnishings are included. Local u runs from the garden toward the street.
"""
from dc import *
from courtyard_tools import _tube, _lathe, _yz
from construction import Wall, finishes
import random


def _opening(w,u,v,z,width,height,m,frame,bar):
    """Top-hinged vent. The stays sit behind the glass, not on its outer face."""
    lift=min(.331,height*.36)
    dz=sqrt(height*height-lift*lift)
    top=z+height
    bottom=top-dz
    # The glass sits inside the side section. The cleat below ends in the lower rail.
    p=[(v-.012,top),(v-lift-.012,bottom),(v-lift+.012,bottom),(v+.012,top)]
    inner=width*.5-.86*bar
    vert=[w.p(x,a,b) for x in (u-inner,u+inner) for a,b in p]
    faces=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    w.g.mesh(m,vert,faces)
    for sign in (-1,1):
        x=u+sign*(width-bar)*.5
        w.rod(frame,(x,v-.008,top),(x,v-lift-.008,bottom),bar*.49,6)
        w.rod('trim',(x,v+.011,top-height*.36),(x,v-lift*.73,bottom+.27*dz),.011,6)
        w.rod('trim',(x,v-lift-.007,bottom-.012),(x,v-lift-.007,bottom+.047),bar*.55,7)
    w.box(frame,u,v-lift-.007,bottom,width,.046,bar)
    w.box(frame,u,v-.009,top,width,.039,bar)


def _door(w,u,v,z,width,height,sign):
    """Paired aluminium entrance leaves with low rails, pivot knuckles and pulls."""
    for s in (-1,1):
        w.base('door',u+s*(width-.041)*.5,v,z,.041,.05,height)
        w.rod('trim',(u+s*(width-.041)*.5,v-.028,z+.012),
                       (u+s*(width-.041)*.5,v-.028,z+height-.012),.005,5)
    w.base('trim',u,v,z,width-.082,.051,.117)
    w.base('door',u,v,z+height-.059,width-.082,.051,.059)
    handle=u+sign*(width/2-.117)
    for h in (.842,1.417):
        w.rod('metal',(handle,v+.021,z+h),(handle,v-.092,z+h),.017,8)
        w.rod('alum',(handle,v-.029,z+h),(handle,v-.038,z+h),.032,10)
        x=u-sign*(width*.5-.014)
        w.rod('metal',(x,v-.028,z+h-.09),(x,v-.028,z+h+.09),.018,8)
    w.rod('alum',(handle,v-.089,z+.762),(handle,v-.089,z+1.497),.021,10)
    w.base('trim',u,v-.078,z-.051,width,.249,.051)


def _pane(g,p,normal,w,z,h,nx=3,nz=2,glass='glass',frame='alum',edge=.065,flange=.054,
          *,vents=(),doors=(),rows=None,deep=0.0):
    """Build from the reveal out. Each lite, gasket and transom has its own depth."""
    wall=Wall(g,*p,atan2(normal[0],-normal[1]))
    if rows is None:rows=[0,.69,1] if nz==2 else [j/nz for j in range(nz+1)]
    nz=len(rows)-1
    wall.base('seam',0,-.011,z-.021,w+.052,.036,h+.042)
    coated=glass in ('苑·cyan','teal')
    if coated:palette=['苑·cyan','wg_teal','苑·cyan','wg_teal','wg_green','苑·cyan','wg_teal']
    elif glass=='glass':palette=['glass','wg_blue','wg_petrol','wg_blue','wg_petrol','glass']
    elif glass=='glass2':palette=['glass2','wg_cloud','glass2','wg_blue','wg_curtain','glass2']
    else:palette=[glass]
    # Actual recess below the face of the return on the projecting white window fins.
    if deep:
        for d in (-1,1):
            wall.box('porcelain',d*(w/2+.032),-deep*.5,z+h*.5,.064,deep,h+.128)
            wall.box('porcelain',0,-deep*.5,z+h*(d+1)*.5+.032*d,w,deep,.064)
    for i in range(nx+1):
        border=i in (0,nx)
        wall.base(frame,-w/2+i*w/nx,-.073,z-edge/2 if border else z+edge/2,
                  edge if border else edge*.74,.069,h+edge if border else h-edge)
    for j,row in enumerate(rows):
        wall.box(frame,0,-.088,z+h*row,w-edge, .062,edge if j in (0,nz) else edge*.69)
    for j in range(nz):
        bottom=z+h*rows[j]+edge*.29
        height=h*(rows[j+1]-rows[j])-edge*.58
        for i in range(nx):
            u=w*((i+.5)/nx-.5)
            width=w/nx-edge*.595
            vent=(i,j) in vents
            leaf=j==0 and i in doors
            color='glass3' if vent or leaf else palette[(i*5+j*7+int((p[0]+p[1])*19))%len(palette)]
            wall.base(color,u,-.043,bottom,width,.031,height)
            if vent:
                _opening(wall,u,-.113,bottom+.021,width-.029,height-.043,
                         'wg_teal' if coated else 'wg_petrol',frame,min(edge,.044))
            if leaf:
                _door(wall,u,-.096,bottom,width,height,1 if doors.index(i)%2==0 else -1)
    if flange:
        wall.box('cap',0,-.068-deep,z-.064,w+.167,.134+flange,.076)
        wall.box('drip',0,-.132-deep-flange/2,z-.098,w+.15,.015,.026)


def _condenser(w):
    # White wall-mounted units on the west corner. Both square faces have ventilation slots.
    for s in (-1,1):
        w.base('metal',s*.278,-.276,4.068,.042,.576,.045)
        w.rod('metal',(s*.278,-.025,3.891),(s*.278,-.398,4.071),.016,6)
        w.base('trim',s*.278,-.012,3.862,.052,.051,.282)
    w.base('casing',0,-.228,4.112,.734,.398,.864)
    w.base('porcelain',0,-.231,4.966,.746,.42,.028)
    for h in (4.311,4.746):
        w.box('vent',-.021,-.428,h,.459,.021,.329)
        for k in range(12):
            w.box('trim',-.021,-.442,h+(k-5.5)*.026,.461,.014,.008)
        for k in (-1,0,1):
            w.box('alum',-.021+k*.148,-.451,h,.012,.009,.331)
    for j in range(15):
        for s in (-1,1):w.box('trim',s*.367,-.22,4.196+j*.047,.008,.29,.011)
    w.base('porcelain',.287,-.43,4.278,.101,.013,.156)
    _tube(w.g,'alum',[w.p(*p) for p in [(.296,-.23,4.168),(.374,-.22,4.098),
        (.426,-.163,4.041),(.428,-.077,4.052),(.428,.022,4.055)]],[.019]*5,7)


def _sidecanopy(g,p,bay,z):
    """A shallow metal hood on triangular stays over the central opening."""
    w=Wall(g,*p,0)
    w.base('steel',0,-.783,z,bay,1.584,.124)
    w.base('roofedge',0,-.809,z+.119,bay+.044,1.604,.046)
    w.base('vent',0,-1.605,z-.054,bay+.055,.042,.175)
    for s in (-1,1):
        x=s*(bay/2-.3)
        w.rod('steel',(x,-.059,z-.834),(x,-1.421,z+.001),.041,8)
        w.base('steel',x,-.049,z-.917,.108,.118,.924)
    for i in range(6):
        w.base('steel',(i-2.5)*bay/6,-.783,z-.074,.054,1.516,.083)


def _pot(g,x,y,z,r):
    _lathe(g,'苑·vermilion',x,y,[(r*a,z+b) for a,b in
          [(.64,0),(.647,.047),(.693,.077),(.908,.401),(.935,.414),(.939,.443),
           (.991,.454),(1,.500),(.982,.523),(.88,.526),(.864,.505),(.855,.479)]],14)
    g.cyl('soil',x,y,z+.488,r*.861,.024,14)


def _studs(g,ob,side):
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    for root in bm.verts:
        if root.tag:continue
        root.tag=True
        queue=[root]
        faces=set()
        while queue:
            v=queue.pop()
            faces.update(f for f in v.link_faces if f.normal.z<-.95)
            for e in v.link_edges:
                n=e.other_vert(v)
                if not n.tag:
                    n.tag=True
                    queue.append(n)
        if faces:
            p=ob.location+ob.rotation_euler.to_matrix()@max(faces,key=lambda f:(f.calc_area(),f.index)).calc_center_median()
            g.rod('metal',(p.x-side*.007,p.y,p.z),(p.x+side*.113,p.y,p.z),.009,7)
    bm.free()


def hall(parent,side):
    finishes()
    west=side<0
    name='桃李苑' if west else '东餐厅'
    sign='桃李苑' if west else '弦歌苑'
    inn=48.1 if west else 47.0
    wid=58.2 if west else 64.1
    x=lambda u:side*(inn+u)
    col=collection('05A · 西餐厅  桃李苑' if west else '05B · 东餐厅  北附楼',parent)
    root=(x(wid*.5),213.,0)
    start=185.45
    rng=random.Random(41+side)
    g=Geo()
    def span(m,u0,u1,v0,v1,z0,z1):
        g.base(m,x((u0+u1)*.5),(v0+v1)*.5,z0,u1-u0,v1-v0,z1-z0)
    def end(s,bev=0):
        return g.finish(name+'  /  '+s,col,root,bevel=bev)
    def pane(u,y,normal,*args,**kw):
        _pane(g,(x(u),y),normal,*args,**kw)
    inward=(-side,0)
    outward=(side,0)
    a=-side*pi*.5
    rear=240.1 if west else 232.0
    j=wid-7.6
    void_end=217.0 if west else 209.0
    outer=wid-1.15
    # The entrance paving stops on the outer edge of the stepped plinth.
    span('苑·soft',-.9,wid+.05,178.9,205.0,-.055,.024)
    span('苑·soft',-4.4,-.9,184.5,233.85,-.05,.025)
    span('concrete',0,wid-.70,185.30,232.04,.018,.27)
    span('苑·granite',-.04,wid-.66,185.085,185.31,.024,.151)
    span('苑·tile',-.04,wid-.66,185.273,185.41,.151,.278)
    span('苑·granite',-.20,0,185.41,231.94,.015,.151)
    # Divide the shell at actual changes of material, level and set-back.
    span('ivory',2.30,j,203.05,218.,.27,13.831)
    span('苑·brick',2.30,j,218.,232.04,.27,13.831)
    span('苑·brick',j,outer,void_end,232.04,.27,13.831)
    span('wall',17.65,j,195.85,203.05,.27,13.843)
    span('wall',.14,5.78,187.08,196.16,.27,13.842)
    span('wall',.62,5.78,196.16,203.05,.27,13.842)
    span('wall',2.2,2.31,203.05,208.57,.27,13.83)
    span('苑·brick',.93,2.30,208.57,232.04,.27,13.83)
    # The short axis of the tower sits in front of the open stair.
    # A true setback at ground level below the twin projecting glazed screens.
    span('wall',-1.4,2.2,196.168,209.02,4.43,5.16)
    span('wall',-1.4,2.2,196.168,209.02,8.83,9.33)
    span('wall',-.98,.62,196.16,208.57,5.16,8.83)
    span('wall',.62,2.2,203.05,208.57,5.16,8.83)
    for v0,v1 in ((196.16,196.77),(202.31,202.88),(208.42,209.02)):
        span('wall',-1.4,-.98,v0,v1,5.16,8.83)
    for v in (196.48,202.58,208.68):
        span('brick',-1.31,-.754,v-.245,v+.245,.27,4.43)
        span('base',-1.326,-.738,v-.262,v+.262,.268,.452)
    span('cream',-1.64,2.5,195.8,209.4,.028,.276)
    span('paver',-1.99,-1.64,195.8,209.4,.025,.156)
    # Different rear footprints on the two halls.
    if west:
        for l,r,h in ((2.25,11.0,13.81),(42.0,outer,13.81),(11.,42.,9.09)):
            span('苑·brick',l,r,232.04,rear,.006,h)
    else:
        span('苑·brick',1.45,wid-.56,232.04,237.73,.006,9.36)
        span('苑·brick',1.52,51,237.73,247.79,.006,8.92)
        span('苑·brick',51,wid-.56,237.73,247.9,.006,10.53)
    obj=end('主体、三层砖墙及退台',.017)
    obj['照片估测']='层高约 4.5 m，南侧通高格架，北侧设备翼低于主屋面。'
    if not west:obj['题字']='按 BV1TN4y1M7sL 画面推读为弦歌苑，首字未获文字资料印证。'

    # Two white surrounds, each with a three-row dark curtain and a row of tipped-out vents.
    for v in (199.54,205.65):
        pane(-1.236,v,inward,5.52,5.18,3.63,6,3,'苑·cyan','steel',.038,0,
             vents=((0,0),(2,0),(4,0)),rows=[0,.296,.648,1],deep=.163)
    for v,u in ((199.38,.62),(205.89,2.2)):
        pane(u,v,inward,5.26,.344,3.862,6,3,'glass','alum',.053,0,doors=(2,3),
             rows=[0,.556,.785,1])
    span('cap',-1.39,-1.26,196.17,209.01,9.328,9.389)
    # The upper terrace is recessed behind the light handrail, with a white soffit.
    span('wall',-1.28,.62,196.12,196.34,9.33,13.83)
    span('wall',-1.28,.62,196.34,203.035,13.58,13.83)
    span('wall',-1.28,-1.07,196.341,196.546,9.33,13.58)
    span('wall',-1.26,.62,202.827,203.03,9.33,13.58)
    for v in (198.05,201.12):
        pane(.62,v,inward,2.31,9.396,3.213,3,3,'glass2','alum',.054,0,
             rows=[0,.651,.827,1],doors=(0,1) if v>200 else ())
    for v in (203.88,205.12,206.36):
        pane(2.2,v,inward,.55,10.0,2.87,1,2,'glass')
    for i in range(13):
        v=196.205+i*1.056
        g.cyl('metal',x(-1.215),v,9.887,.025,1.115,10)
        g.cyl('steel',x(-1.215),v,9.354,.059,.047,10)
        if i<12:
            # Frosted railing, represented by the fine mesh and top/bottom metal trims.
            for k in range(1,9):
                span('trim',-1.225,-1.212,v+k*.117-.005,v+k*.117+.005,9.447,10.388)
    for z in (9.424,10.41):
        span('metal',-1.24,-1.19,196.175,208.944,z-.024,z+.024)
        for y in (196.205,208.88):
            span('metal',-1.19,-1.07 if y<200 else .94,y-.022,y+.022,z-.024,z+.024)
    for k in range(1,16):
        u=-1.215+k*.133
        span('trim',u-.007,u+.007,208.869,208.881,9.439,10.39)
    end('花园侧 · 双联挑窗、上悬玻璃、入口与退台护栏')

    # A dark vertical slit is interrupted by two white horizontal ribbons at slab level.
    for z,h,n in ((.406,3.732,3),(4.615,4.061,3),(9.153,4.402,4)):
        pane(.14,189.26,inward,1.46,z,h,2,n,'苑·cyan','steel',.038,0,
             vents=((0,1),) if n==4 else ())
    for lv in range(3):
        for t in (2.1,3.24,4.38):
            pane(t,187.08,(0,-1),.41,1.37+lv*4.34,1.72,1,1,'glass',flange=.018)
    for level in (4.204,8.744):
        span('wall',.035,.14,187.08,195.97,level,level+.343)
        span('wall',.035,5.77,186.986,187.08,level,level+.343)
        for z in (level-.016,level+.343):
            span('drip',.047,.14,187.08,195.96,z,z+.016)
            span('drip',.053,5.77,186.998,187.08,z,z+.016)
    if west:
        for k in range(3):_condenser(Wall(g,x(.028),192.33+k*1.02,a))
    end('楼名塔 · 转角双线、竖窗与外挂机')
    for i,c in enumerate(sign):
        # Middle character spans the upper floor belt.
        ob=label(col,name+'  ·  '+c,c,x(-.001 if i==1 else .105),193.47,11.72-i*2.70,
                 1.12,1.21,a=a,depth=.078)
        if i==1:
            # Raised strokes bridge the step between a floor band and the brick face.
            # One hidden mounting stud is located on each disconnected stroke.
            _studs(g,ob,side)
            end('楼名字背 · 挂件')
        if not west and i==0:ob['辨认说明']='视频首字推读，未获文字资料旁证。'
    if west:
        for i,c in enumerate('郸城一高便利店'):
            label(col,'西餐厅 · 便利店  /  '+c,c,x(-1.432),197.70+i*1.633,4.801,.564,.481,a=a,depth=.076)

    # Recessed pairs of windows. Keep genuine jamb returns so the fins read edge-on.
    for i in range(4):
        y=212.0+i*4.48
        openings=[(.968,3.91,2.49), (5.32,8.23,2.01), (9.66,12.57,2.01)]
        low=.79
        for lv,(z0,z1,width) in enumerate(openings):
            span('wall',.44,.93,y-1.57,y+1.57,low,z0)
            for d in (-1,1):
                l,r=sorted((y+d*width*.5,y+d*1.57))
                span('wall',.44,.93,l,r,z0,z1)
            if lv==0:
                pane(.628,y,inward,width,z0,z1-z0,4,3,'glass2',edge=.057,flange=0,
                     rows=[0,.326,.661,1],vents=((i%4,1),) if i%2 else ())
                for k in range(1,10):
                    v=y-width/2+k*width/10
                    span('trim',.508,.52,v-.007,v+.007,z0+.018,z0+.803)
                span('alum',.488,.52,y-width/2,y+width/2,z0+.803,z0+.839)
            else:
                span('wall',.44,.93,y-.245,y+.245,z0,z1)
                for s in (-1,1):
                    pane(.629,y+s*.625,inward,.76,z0,z1-z0,1,2,rng.choice(['glass','glass2']),
                         edge=.052,flange=0,rows=(0,.442,1))
            low=z1
        span('wall',.44,.93,y-1.57,y+1.57,low,13.222)
        span('porcelain',.413,.927,y-1.601,y+1.601,13.218,13.302)
        span('porcelain',.402,.932,y-1.581,y+1.581,.718,.79)
    for z in (4.44,8.965,11.463):
        for i in range(5):
            v0=209.05 if not i else 212+4.48*(i-1)+1.579
            v1=211.99+4.48*i-1.568 if i<4 else 232.018
            span('base',.914,.93,v0,v1,z,z+.027)
    span('base',.882,.932,209.032,232.014,.269,.442)
    end('花园侧 · 四组外挑白窗套、窗洞和下栏')

    # In the front photograph, a white recessed bay follows the stair. The two red boxes
    # project towards the south with a flat metal hood between them.
    L=17.65
    bay=(j-L)/4
    span('wall',L,j,192.72,195.85,.27,13.84)
    for i in (1,3):
        mid=L+bay*(i+.5)
        w=bay*.862
        span('brick',mid-bay*.5,mid+bay*.5,190.84,192.72,.27,12.439)
        for sign0 in (-1,1):
            u=mid+sign0*(bay+w)/4
            b=(bay-w)*.25
            span('brick',u-b,u+b,190.238,190.84,.27,12.439)
        span('brick',mid-w*.5,mid+w*.5,190.238,190.84,.27,.523)
        span('brick',mid-w*.5,mid+w*.5,190.238,190.84,11.55,12.439)
        pane(mid,190.51,(0,-1),w,.523,11.027,5,7,'苑·cyan','steel',.041,0,
             vents=((0,1),(2,1),(4,1),(2,4)))
        span('base',mid-bay*.50,mid+bay*.5,190.236,192.69,12.439,12.487)
        span('roofedge',mid-bay*.50,mid+bay*.5,190.218,192.703,12.487,12.522)
    for i in (0,2):
        mid=L+bay*(.5+i)
        pane(mid,192.72,(0,-1),bay*.921,.361,4.106,6,3,'glass','alum',.061,0,
             rows=(0,.54,.824,1),doors=(1,2,3,4) if i else ())
        for k in range(4):
            u=mid+bay*(k-1.5)*.216
            pane(u,192.72,(0,-1),bay*.086,5.292,5.326,1,3,'wg_petrol','alum',.044,.03,
                 vents=((0,1),) if k in (0,2) else (),rows=(0,.311,.574,1),deep=.131)
        pane(mid,192.72,(0,-1),bay*.921,11.328,1.438,6,1,'glass')
        if i==2:
            _sidecanopy(g,(x(mid),192.72),bay*.979,4.626)
            span('苑·tile',mid-bay*.479,mid+bay*.479,190.424,192.696,.27,.333)
        else:
            span('base',mid-bay*.49,mid+bay*.49,191.111,191.357,.268,.748)
            span('苑·tile',mid-bay*.497,mid+bay*.497,191.076,191.438,.748,.815)
            hedge(col,x(mid),191.74,bay*.918,.896,.719,.27,'green')
        for hs in (-1,1):
            colx=mid+hs*(bay*.47)
            span('wall',colx-.11,colx+.11,192.513,192.724,4.946,11.138)
    for k in range(6):
        pane(6.935+k*1.842,203.05,(0,-1),.767,9.886,3.036,1,2,'glass',
             flange=.024,deep=.134)
    pane(11.705,203.05,(0,-1),10.846,4.909,4.017,10,3,'glass','alum',.052,0,
         doors=(3,4,5,6),rows=(0,.537,.792,1))
    end('南立面 · 双红框、隐框玻璃、上悬窗与主入口')

    # Split stair, a wider intermediate landing, stone nosings and returns.
    y0=186.15
    tread=.385
    riser=4.56/28
    z=.27;y=y0
    for i in range(28):
        t=tread if i!=13 else 1.75
        z+=riser
        span('stone',5.969,17.435,y,y+t,.27,z-.041)
        span('grey',5.963,17.444,y-.024,y+t,z-.041,z)
        for q in (.032,.061):
            span('seam',6.001,17.398,y+q,y+q+.012,z-.004,z+.001)
        y+=t
    span('grey',5.963,17.444,y,203.046,.27,z)
    for u in (5.87,17.54):
        steps=[(y0,1.38),(y0+tread*13,3.49),(y0+tread*13+1.75,3.49),(y,5.79),(203.04,5.79)]
        line=[(x(u),vy,vz) for vy,vz in steps]
        for (a1,z1),(a2,z2) in zip(steps,steps[1:]):
            n=max(1,round((a2-a1)/1.478))
            for i in range(n):
                vy=a1+(a2-a1)*i/n;vz=z1+(z2-z1)*i/n
                g.cyl('metal',x(u),vy,vz-.112,.021,.23,8)
                g.cyl('trim',x(u),vy,vz-.164,.043,.041,10)
        _tube(g,'metal',line,[.044]*len(line),10)
        _yz(g,'wall',*sorted((x(u-.098),x(u+.098))),
            [(y0-.017,.254),(203.03,.254)]+[(vy-(.017 if vy==y0 else 0),vz-.18)
                                               for vy,vz in reversed(steps)])
        _yz(g,'cap',*sorted((x(u-.109),x(u+.109))),[(vy,h-.212) for vy,h in steps]+
                [(vy,h-.15) for vy,h in reversed(steps)])
    # The upper opening is unobstructed. Only jambs, no fabricated interior partitions.
    for u in (6.039,17.363):
        span('wall',u-.108,u+.108,202.718,203.049,4.824,13.721)
    end('南门 · 二十八级防滑踏步、平台及不锈钢扶手')

    # The photo shows white concrete ribs over the porch. The stair is the only part
    # under pale, ribbed roof glazing. The eastern side includes one extra flat strip.
    grid=14.64
    cells=round(wid/2.0)
    pitch=wid/cells
    for i in range(1,cells):
        u=i*pitch
        stop=void_end if u>j-.05 else (203.28 if u<17.69 else 195.94)
        beam=.241 if i%4 else .34
        span('wall',u-beam/2,u+beam/2,start+.16,stop-.018,grid-.401,grid+.016)
    for i in range(1,17 if west else 13):
        v=start+i*1.986
        if v>void_end+.5:break
        for l,r in ([(0,wid)] if i<6 else [(0,17.84),(j,wid)] if i<=9 else [(j,wid)]):
            span('ivory',l-.014 if l==j else l,r,v-.113,v+.113,grid-.499,grid-.013)
    span('wall',-.13,wid+.13,start-.16,start+.16,grid-.65,grid+.086)
    span('wall',wid-.14,wid+.15,start+.16,void_end,grid-.61,grid+.085)
    span('wall',-.133,.13,start+.16,203.22,grid-.62,grid+.085)
    for u in (.45,5.644,17.72,L+bay,L+bay*2,L+bay*3,j,wid-.38):
        span('wall',u-.27,u+.27,185.59,186.18,.27,grid-.624)
        span('ivory',u-.287,u+.287,185.566,186.36,grid-.624,grid-.248)
        span('ivory',u-.261,u+.261,186.36,190.216,grid-.598,grid-.39)
    for v in (191.75,198.15,204.55,210.95,216.41):
        if v<void_end+.02:span('wall',wid-.64,wid-.11,v-.27,v+.27,.27,14.45)
    end('通高白柱、纵横格栅和转角挑檐',.011)
    for i in range(7):
        u=5.82+2.*i
        for k in range(9):
            y=185.717+k*1.945
            span('苑·canopy',u+.033,u+1.976,y+.025,y+1.925,14.664,14.712)
        span('alum',u-.025,u+.033,185.688,203.237,14.642,14.784)
    span('alum',19.796,19.856,185.688,203.237,14.642,14.784)
    for k in range(10):
        v=185.717+k*1.945
        span('alum',5.832,19.786,v-.024,v+.025,14.649,14.749)
    end('楼梯采光顶 · 压条与分片采光板')

    # Street side glazing is a different, more recessed elevation than the garden side.
    n=6 if west else 4
    pitch=(void_end-195.86)/n
    for k in range(n):
        v=195.86+pitch*(k+.5)
        for lv in range(3):
            pane(j,v,outward,1.478,1.042+4.37*lv,2.86,2,2,'glass',deep=.154)
        for d in (-1,1):
                span('wall',j,j+.192,v+d*.968-.158,v+d*.968+.158,.388,13.314)
    n=4 if west else 6
    for i in range(n):
        v=void_end+(232.04-void_end)*(i+.5)/n
        for lv in range(3):
            pane(outer,v,outward,1.86,1.19+4.32*lv,2.27,2,2,'glass')
    if west:
        for l,r in ((3.15,9.95),(43.25,55.7)):
            for i in range(2):
                pane(l+(r-l)*(.33+.34*i),rear,(0,1),1.38,.48,12.63,1,8,'苑·cyan','steel')
        for k in range(8):
            u=12.95+3.83*k
            for lv in range(2):
                pane(u,rear,(0,1),1.98,1.11+lv*4.36,2.36,2,2,'glass')
            pane(u,232.04,(0,1),1.91,9.87,2.50,2,2,'glass2')
    else:
        for k in range(11):
            for lv in range(2):
                pane(3.77+4.2*k,247.79,(0,1),2.26,1.18+lv*4.20,2.32,3,2,'glass2')
        for i in range(4):
            for lv in range(2):
                pane(1.45 if i==0 else 1.52,236.47+i*2.83,inward,
                     1.69,1.04+4.36*lv,2.52,2,2,'glass')
        for k in range(10):
            pane(4.9+5.1*k,232.04,(0,1),2.35,10.34,2.24,2,2,'glass')
    end('外侧深窗、北窗与后勤附楼')

    # Flat roofs, with separate upstands, flashing and seams. The western hall is recessed
    # at the centre of the rear wall. The eastern hall has the long dark annex visible in plan.
    def roof_field(l,r,b,t,h,edges):
        # Butt the adjoining fields at the common axes. The exposed edges
        # project past the wall face, including on the lower northern annexe.
        left=l+.014 if l==j else l-.014
        right=r+.014
        span('roof',left,right,b if b==203.04 else b-.017,t if t==203.04 else t+.017,h-.159,h)
        for d in edges:
            if d=='l':u0,u1,v0,v1=l,l+.21,b,t
            if d=='r':u0,u1,v0,v1=r-.21,r,b,t
            if d=='b':u0,u1,v0,v1=l,r,b,b+.21
            if d=='t':u0,u1,v0,v1=l,r,t-.21,t
            cutl=d in 'bt' and 'l' in edges
            cutr=d in 'bt' and 'r' in edges
            if cutl:u0+=.21
            if cutr:u1-=.21
            span('wall',u0,u1,v0,v1,h,h+.53)
            cl=u0 if u0==j else u0+(.042 if cutl else -.042)
            cr=u1 if u1==j else u1-(.042 if cutr else -.042)
            span('cap',cl,cr,v0-.042,v1+.042,h+.53,h+.62)
            # Upstand fillets inside the parapet are laid on top of the field.
            if d in 'lr':
                c=u1 if d=='l' else u0
                span('roofedge',c-.035,c+.029,b+.256,t-.256,h+.008,h+.102)
            else:
                c=v1 if d=='b' else v0
                span('roofedge',l+.258,r-.258,c-.029,c+.035,h+.008,h+.102)
        for i in range(1,round((r-l)/5.47)):
            u=l+i*5.47
            if u>r-.33:continue
            span('苑·roof2',u,u+.038,b+.206,t-.195,h-.008,h+.011)
        for i in range(1,round((t-b)/4.93)):
            v=b+i*4.93
            if v>t-.33:continue
            span('苑·roof2',l+.187,r-.17,v,v+.043,h-.002,h+.015)
    roof_field(.92,j,203.04,232.06,13.985,'lt')
    roof_field(17.65,j,195.81,203.04,13.994,'lb')
    roof_field(.131,5.79,187.03,203.04,13.995,'lb')
    roof_field(j,wid-1.1,void_end,232.06,13.975,'brt')
    span('wall',j-.18,j-.005,195.86,void_end,13.99,14.55)
    span('cap',j-.216,j+.017,195.856,void_end,14.55,14.624)
    # Thin roof behind the front glazing. The double-height glazed boxes return into it.
    span('roof',L-.018,j+.018,192.708,195.81,13.819,13.986)
    span('cap',L,j,192.683,192.967,13.986,14.165)
    span('roof',-1.292,.13,196.115,203.048,13.81,13.979)
    if west:
        for l,r in ((2.23,11.04),(42.,wid-1.09)):
            roof_field(l,r,232.06,rear,13.967,'lrt')
        roof_field(11.04,42.,232.06,rear,9.237,'lrt')
        span('cap',25.28,27.36,232.19,233.56,9.242,9.897)
        span('vent',25.39,27.25,232.28,233.48,9.897,9.92)
        for i in range(9):span('trim',25.42+i*.21,25.47+i*.21,232.29,233.44,9.919,9.961)
    else:
        roof_field(1.45,wid-.56,232.05,237.73,9.495,'lr')
        roof_field(1.52,51,237.73,247.79,9.056,'lt')
        roof_field(51,wid-.56,237.73,247.90,10.65,'lrt')
        span('cap',1.64,50.958,237.631,237.794,9.491,9.567)
        # Shallow inset strip between the two annex levels.
        span('苑·roof2',9.67,42.77,232.41,236.614,9.504,9.684)
        for u in (9.667,42.694):span('roofedge',u,u+.082,232.42,236.64,9.684,9.754)
        span('roofedge',9.749,42.694,236.543,236.636,9.684,9.754)
    end('平屋面、内泛水、封檐与北翼退台')
    if not west:
        # The ortho view resolves four groups of roof heads and two projecting rectangular
        # duct runs. Exact equipment type and connection below the roof cannot be observed.
        for u in (24.87,34.16):
            for v in (223.98,226.946,229.983):
                span('roofedge',u-.726,u+.726,v-.163,v+.163,13.982,14.207)
                span('steel',u-.644,u+.644,v-.111,v+.111,14.201,14.257)
            span('metal',u-.527,u+.527,223.673,231.724,14.249,14.938)
            span('vent',u-.472,u+.472,223.646,223.673,14.322,14.862)
            for j0 in range(6):
                z=14.35+j0*.088
                span('roofedge',u-.463,u+.463,223.601,223.675,z,z+.032)
            for d in range(6):
                v=223.744+d*1.579
                span('trim',u-.553,u+.553,v-.022,v+.022,14.222,14.966)
                for dx in (-.493,.493):
                    g.cyl('steel',x(u+dx),v,14.974,.024,.022,6)
        for u in (14.28,15.83,17.38,21.47,23.02,27.58,29.13,30.68,36.72,38.27):
            v=230.82
            span('concrete',u-.576,u+.576,v-.56,v+.56,13.981,14.151)
            span('vent',u-.464,u+.464,v-.464,v+.464,14.149,14.878)
            for i in range(4):
                z=14.304+i*.134
                span('roofedge',u-.527,u+.527,v-.527,v+.527,z,z+.039)
            span('cap',u-.584,u+.584,v-.584,v+.584,14.871,14.962)
            span('vent',u-.381,u+.381,v-.379,v+.379,14.962,14.978)
            for i in range(6):
                u0=u-.325+i*.127
                span('trim',u0,u0+.026,v-.374,v+.374,14.974,14.997)
        end('北侧屋顶 · 四组通风口与两道矩形风道')

    # Potted clipped shrubs are concentrated in front of the doors.
    for v in (185.55,189.25,193.1,212.25,216.13,221.06,225.25,229.34):
        u=-1.94
        _pot(g,x(u),v,.025,.386)
        tree(col,x(u),v,.80+rng.random()*.27,'shrub',z=.521)
    for u in (2.0,24.3,32.3,42.75,52.03):
        _pot(g,x(u),184.13,.024,.359)
        tree(col,x(u),184.13,.96,'shrub',z=.520)
    end('入口陶盆、卷边与种植土')
    for v in ([230,238] if west else [230,238,245]):
        tree(col,x(-3.01),v,7.7+rng.uniform(-.4,.7),'poplar',z=.025 if v<233 else .006)
    for u in (1,17.8,36,wid-4.5):
        tree(col,x(u),180.65,rng.uniform(5.85,7.63),'round',z=.024)
    for u in (12,40):lamp(col,x(u),181.2,-pi/2,h=6.4)
