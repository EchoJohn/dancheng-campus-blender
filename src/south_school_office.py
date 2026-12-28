"""校园路南侧办公楼。后两栋教学楼只在这栋楼东、西两侧的穿堂上部相接。"""
from dc import *
from south_school_parts import (
    Wall,grouped,screen,bands,roof,paving,lintel,storm_pipe,ac,tie_letters,
    LIME,LIGHT,RED,BASE,SLATE,GREEN,BLUE,MIST,BRASS,ROOF,PHONE,SCREEN,DUCT,
    SIENNA,PEARL,SEAL,FLASH)
from faculty_services import Plant,roof_spigot
from south_base import group

X=.36
YL=-132.83
YF=-113.18
YB=-119.65
YT=-122.11
XL=-35.18
XR=35.79
W=24.8
T=16.44
H=28.683
H6=24.843
STEP=3.93
ARCH=3.42

def _plinth(w,u,v,span,h=.163):
    w.base('stone',u,v,.014,span,.125,h)
    w.base('cap',u,v-.03,h+.007,span,.089,.037)

def _casing(w,u,v,z,span):
    # There is a thin white sill line within each brick bay, not another storey
    # beam. The lowest band is broader and crosses the raised entrance.
    w.base('trim',u,v-.021,z-.021,span,.137,.079)
    w.box('drip',u,v-.087,z-.033,span,.056,.026)

def _pillar(w,u,v,width,z,h,depth):
    w.base(LIME,u,v+.5*depth,z,width,depth,h)
    w.box('cap',u,v+.029,z+.146,width+.02,.096,.3)

def _front_grid(plant,parts):
    masonry,glass,pipe=parts
    w,p,q=[Wall(g,X,YF,pi) for g in parts]
    # Six main bays. Two wider panels hold the LED display, the corresponding
    # pair on the entrance level opens into the glazed vestibule.
    edges=(-12.177,-9.03,-4.072,0.,4.072,9.03,12.177)
    centers=(-10.68,-7.643,-1.953,1.953,7.643,10.68)
    widths=(1.728,1.737,2.603,2.603,1.737,1.728)
    for j in range(7):
        z=j*STEP
        sill=1.123 if j<2 else 1.158
        height=1.993 if j<6 else 1.788
        for i,(a,b) in enumerate(zip(edges,edges[1:])):
            c=(a+b)/2
            if j==0 and i in (2,3):continue
            if j==2 and i in (2,3):
                w.base(RED,c,.787,z,b-a,.486,STEP)
                continue
            t=centers[i];ww=widths[i]
            v=.553 if j>=2 else .484
            wall=RED if j>=2 else BASE
            w.infill(wall,c,v,z,b-a,STEP,[(t,z+sill,ww,height)],.457)
            p.panes(t,v+.122,z+sill+height*.5,ww,height,3 if i in (2,3) else 2,.302)
            if j>=2:_casing(w,c,v,z+sill,b-a-.227)
            if i==3 and j in (1,3,4,5):
                # Bars are visible across the right-hand centre windows only.
                for k in range(17):
                    q.base('trim',t+ww*((k+.5)/17-.5),v+.017,z+sill,.012,.023,height)
                for dh in (.142,.846,1.461):
                    q.box('trim',t,v+.023,z+sill+dh,ww+.051,.039,.027)
    w.base(LIME,0,.62,26.998,24.54,.749,.766)
    w.base(LIME,0,.497,7.807,24.406,.594,.714)
    w.base('cap',0,.291,8.489,24.317,.235,.039)
    for i,t in enumerate(edges):
        if i in (0,6):continue
        height=19.367 if i!=3 else 14.361
        _pillar(w,t,.206,.616,27.453-height,height,.707)
    for u in (-8.125,8.125):
        _plinth(w,u,.457,8.069)
        paving(w,u,7.83,.771,.499)
    # In the frontal image the concentrators are east of the main axis.
    for j in (1,2,3,4,5):
        z=STEP*j
        v=.548 if j>=2 else .478
        ac(plant,q,-11.547,v,z+.197,sill=True)
        ac(plant,q,-5.193,v,z+.187,sill=True)
        if j<4:ac(plant,q,-7.254,v,z+.209,sill=True)
        if j>=2:
            q.wire(DUCT,[(-5.897,v+.056,z+.473),(-5.867,v-.09,z+.407),
                     (-5.624,v-.111,z+.252),(-5.479,v-.175,z+.371)],.019)
    # Small pale boxes just above the screen, visible in the newer photographs.
    for u in (-3.338,3.338):
        ac(plant,q,u,.532,12.799,sill=True)
    storm_pipe(q,-6.237,.386,.04,22.948,.184,m=SIENNA)
    q.wire(DUCT,[(-6.237,.291,16.57),(-6.237,.308,18.072),(-6.222,.582,18.112)],.042)
    for a,b in ((-6.212,-5.867),(-5.627,-4.384)):
        q.wire('trim',[(a,.561,20.867),(a,.401,20.511),(b,.373,20.493),(b,.582,20.132)],.019)

def _front_sides(plant,parts):
    w,p,q=[Wall(g,X,YF,pi) for g in parts]
    for s in (-1,1):
        center=s*(12.177+T)*.5
        lights=[s*13.489,s*15.022]
        strips=[(u,1.051,.838,25.977) for u in lights]
        w.infill(LIME,center,.229,.011,T-12.177,27.749,strips,.724)
        # The top run has five lights. The vent is the second light from the
        # bottom, set just under the thin horizontal band of the main bays.
        for u in lights:
            screen(p,u,.352,1.051,.838,2.978,1,2,color=GREEN)
            for j in range(6):
                z=3.107+j*3.796
                w.base('cap',u,.406,z-.129,.838,.361,.129)
                end=z+3.667 if j<5 else 27.043
                screen(p,u,.352,z,.838,end,1,4 if j<5 else 5,
                       moving=(1,),color=GREEN)
        _plinth(w,center,.211,T-12.179)
        for j in range(7):
            z=STEP*(j+1)-.281
            for a,b in ((12.19,13.068),(13.924,14.597),(15.451,16.428)):
                bands(w,s*(a+b)*.5,.229,z,b-a)
        t=s*(W+T)*.5
        width=W-T
        # Twin brick bays on each shoulder have a narrower outside light and a
        # tall rain pipe adjacent to the central pier.
        for j in range(6):
            z=j*STEP
            v=.557 if j>=2 else .491
            for i in range(2):
                c=s*(T+width*(i+.5)/2)
                u=c-s*(.068 if not i else .351)
                ww=2.593 if not i else 2.433
                hh=2.043 if j<5 else 1.817
                w.infill(RED if j>=2 else BASE,c,v,z,width/2,STEP,[(u,z+1.105,ww,hh)],.468)
                p.panes(u,v+.121,z+1.105+hh/2,ww,hh,3,.293)
                if j>=2:_casing(w,c,v,z+1.105,width/2-.172)
                if j==5:lintel(w,c-s*i*.257,.267,z+3.064,width/2-.475-i*.429,.374,.381)
            if j>1:ac(plant,q,s*17.317,.543,z+.179,sill=True)
            if j in (1,2):ac(plant,q,s*22.729,.477 if j==1 else .551,z+.184,sill=True)
        w.base(LIME,t,.661,23.197,width,.812,.982)
        w.base(LIME,t,.519,7.806,width,.607,.713)
        w.box('cap',t,.284,8.511,width,.227,.062)
        _pillar(w,t,.21,.598,7.837,15.665,.749)
        _pillar(w,s*(W-.697),.243,.928,.015,23.672,.679)
        storm_pipe(q,t+.247*s,.116,.031,23.379,.154)
        _plinth(w,t,.457,width-.012)
        paving(w,t,width-.012,.811,.478)

def _sides(g,h,plant):
    # The two projecting shoulders leave 6.47 m of exterior wall in front
    # of the covered way. The low red finish turns the corner into the passage.
    for s in (-1,1):
        w=Wall(g,X+s*W,YB,s*pi/2)
        q=Wall(h,X+s*W,YB,s*pi/2)
        v=s*((YF+YL)/2-YB)
        depth=YF-YL-.466
        w.base(BASE,v,.493,.011,depth,.441,7.888)
        w.base(LIME,v,.497,7.893,depth,.429,16.276)
        w.base('stone',v,.256,.018,depth,.106,.196)
        for z in (7.847,11.769,15.694,19.657,23.451):
            bands(w,s*(YF-YB)*.505,.281,z,YF-YB-.503)
        for j in (1,2,3,4,5):
            ac(plant,q,s*.95,.26,j*STEP+.247,sill=True)
        storm_pipe(q,s*.226,.135,.026,7.986,.154,m=SIENNA)
        paving(w,s*(YF-YB)*.5,YF-YB-.512,.821,.296)

def _entrance(col,glass,awning,display):
    w=Wall(glass,X,YF,pi)
    p=Wall(awning,X,YF,pi)
    q=Wall(display,X,YF,pi)
    w.infill(BASE,0,.484,.018,8.144,3.912,[(0,.236,6.327,3.267)],1.023)
    # Aluminium glazed doors. Dark glass gives an unoccupied vestibule with a
    # transom band above the doors, without putting a room behind the glass.
    w.panes(0,.927,3.148,6.327,.712,6,0,gl='wg_shadow',apron=False,slider=False)
    for i in range(6):
        x=(i-2.5)*1.0545
        w.panes(x,.879,1.521,1.0545,2.555,1,0,gl='glass3' if i in (2,3) else 'wg_petrol',
                apron=False,slider=False)
        w.box('alum',x,.835,.379,1.036,.104,.261)
        w.box('trim',x,.827,1.265,1.042,.085,.043)
        w.box('bandblue',x,.797,1.391,.943,.026,.072)
        if 1<=i<=4:
            t=x+(-1 if i%2==0 else 1)*.411
            for z in (.969,1.835):
                w.rod('steel',(t,.683,z),(t,.882,z),.017,10)
                w.rod('alum',(t,.786,z),(t,.824,z),.037,14)
            w.rod('metal',(t,.687,.915),(t,.687,1.881),.018,10)
        for k in (-1,1):
            w.box('metal',x+k*.508,.804,2.714,.038,.095,.164)
    # Wide low approach with an inset threshold. The last course lies on the
    # courtyard material whose upper plane is 8 mm above the local datum.
    for i,depth in enumerate((4.751,4.324,3.963)):
        v=1.107-depth/2
        z=.008+i*.075
        width=12.502-i*.395
        p.base('stone',0,v,z,width,depth,.076)
        p.base('cap',0,1.12-depth,z+.037,width+.018,.112,.041)
        for k in range(1,12):
            p.base('drip',width*(k/12-.5),1.28-depth,z+.073,.011,.291,.007)
    p.base('metal',0,.523,.224,6.476,.925,.027)
    # Cantilevered brick-faced canopy, shadow line, upright lip and underside.
    p.base('stone',0,-1.553,3.901,9.555,4.168,.183)
    p.base(BASE,0,-1.568,4.046,9.667,4.224,.997)
    p.base('metal',0,-1.581,5.008,9.928,4.378,.249)
    p.base('cap',0,-1.595,5.224,9.961,4.419,.067)
    p.base(ROOF,0,-1.677,5.285,9.661,4.112,.031)
    for k in (-1,1):
        p.base('drip',4.707*k,-1.773,3.882,.054,3.327,.028)
        for z in (3.948,5.095):
            p.box('trim',k*4.685,.278,z,.117,.552,.198)
        for v in (-2.678,-.679):
            p.box('alum',k*3.052,v,3.887,1.153,.231,.062)
            p.box('light',k*3.052,v,3.854,1.087,.179,.022)
        for i in range(5):
            p.box('seam',k*(1+i)*.952,-1.627,3.898,.012,3.764,.011)
    p.box('drip',0,-3.511,3.891,9.363,.037,.031)
    for i,name in enumerate('办公楼'):
        x=(i-1)*1.95
        o=p.tag(col,name,x,-3.781,4.552,.824,.831,BRASS,.087,'kai','一中 · 办公楼雨棚 · '+name)
        tie_letters(p,o,x,-3.781,4.552,-3.679,.087,.018)
    # Unlit display. A vented frame and back supports allow the panel to stand
    # forward of the white piers. No banners or time-specific messages.
    for k in (-1,1):
        q.box('steel',3.73*k,.181,10.297,.104,.881,5.03)
        q.box('steel',1.415*k,.226,10.297,.152,.817,4.948)
        q.box('metal',4.307*k,-.377,10.286,.195,.415,5.092)
        q.box('metal',0,-.381,10.286+2.447*k,8.437,.424,.193)
        for i in range(8):
            q.box(SEAL,4.405*k,-.382,8.053+i*.639,.019,.204,.037)
    q.box(SEAL,0,-.329,10.286,8.434,.411,4.754)
    q.box(SCREEN,0,-.538,10.286,8.431,.038,4.711)
    for i in range(1,12):
        q.box('black',8.427*(i/12-.5),-.555,10.286,.008,.011,4.694)
    for i in range(1,7):
        q.box('black',0,-.558,10.286+4.692*(i/7-.5),8.426,.012,.008)
    for k in range(7):
        q.box('trim',0,-.287,7.893+k*.027,8.247,.556,.014)
    q.box('alum',0,-.269,12.782,8.833,.682,.123)
    q.box('steel',0,-.217,7.732,8.718,.763,.059)

def _rear_grid(plant,parts):
    w,p,q=[Wall(g,X,YL) for g in parts]
    # Two narrow bays and ten full-width windows. The two bays over each
    # underpass are made separately with their lighter facing.
    half=[0,4.165,8.406,12.645,15.727,20.204,24.8]
    rear_units={
        1:(-14.336,-11.398,-6.686,5.05,8.951,12.939),
        2:(-14.604,-11.43,-6.884,-2.586,1.419,4.838,10.904,13.828,16.732),
        3:(-14.63,-11.42,-6.681,-2.483,4.891,6.013,10.963,13.736),
        4:(-14.539,-11.427,4.795,10.961,13.501),
        5:(-14.603,-11.418,-6.544,-2.419,1.536,4.851,10.968,13.952)}
    for s in (-1,1):
        for i,(a,b) in enumerate(zip(half,half[1:])):
            c=s*(a+b)/2
            width=b-a
            ww=1.35 if i==3 else (2.34 if i==5 else 2.436)
            n=2 if i==3 else 3
            for j in range(6):
                z=STEP*j
                sill=.967 if j<2 else 1.088
                h=1.896 if j==5 else 2.116
                v=.543 if j>=2 else .497
                w.infill(RED if j>=2 else BASE,c,v,z,width,STEP,[(c,z+sill,ww,h)],.481)
                p.panes(c,v+.136,z+sill+.5*h,ww,h,n,.296,
                        openable=(j>0))
                if j==5:lintel(w,c,.277,z+3.039,width-.428,.415,.414)
            _pillar(w,s*b,.226 if i<5 else .317,.607 if i<5 else .546,7.823,15.583,.617)
        _plinth(w,s*W/2,.485,W-.093)
        paving(w,s*W/2,W-.022,.931,.486)
        for u in (12.645,20.204):
            storm_pipe(q,s*u,.176,.021,23.436,.214)
        for edge in (12.645,20.204):
            for z in (.88,2.54,4.78,6.53):
                q.box('trim',s*edge,.384,z,.036,.281,.057)
    _pillar(w,0,.216,.622,7.817,15.619,.703)
    w.base(LIME,0,.564,7.762,2*W-.059,.661,.701)
    w.base('cap',0,.396,8.363,2*W-.071,.391,.113)
    w.base(LIME,0,.601,23.134,2*W+.041,.738,.966)
    for j,us in rear_units.items():
        for u in us:ac(plant,q,u,.526 if j>=2 else .486,j*STEP+.143,sill=True)
    # Folded-steel cowl rising over the sixth storey near the western edge.
    u=-18.172
    q.base(DUCT,u,-.096,22.495,.744,1.364,2.644)
    for z in (22.492,23.221,24.296,25.141):
        q.box('steel',u,-.094,z,.799,1.417,.042)
    q.box('trim',u,-.671,23.166,.794,.231,.102)
    q.box(DUCT,u,.416,25.417,.741,2.383,.629)
    for v in (-.776,.812,1.541):
        q.box('metal',u,v,25.417,.796,.049,.687)
    q.box(DUCT,u,1.272,24.641,.742,.691,1.614)
    q.box('roofedge',u,1.281,24.064,1.066,.99,.131)
    q.box('vent',u,-.811,25.418,.647,.04,.535)
    for k in range(5):
        q.box('steel',u,-.845,25.418+(k-2)*.091,.689,.047,.039)

def _high_floor(g,p):
    # The exposed upper storey faces a lower roof. The eastern part is a
    # recessed terrace, behind the high, unbroken north cornice.
    w=Wall(g,X,YT);q=Wall(p,X,YT)
    z=H6-.829
    for s in (-1,1):
        side=Wall(g,X+s*T,(YF+YT)/2,s*pi/2)
        side.base(LIME,0,.496,z-.055,YF-YT-.577,.457,3.793)
        bands(side,0,.267,27.34,YF-YT-.618)
        u=s*14.454
        w.base(LIME,s*(T+11.951)/2,.527,z-.139,T-11.951,.431,3.871)
        q.door(u,.342,z+.083,1.131,2.119)
        q.base('stone',u,.194,z-.062,1.452,.756,.154)
        q.base('cap',u,-.084,z+2.231,1.641,1.051,.109)
        q.box('drip',u,-.586,z+2.219,1.558,.046,.041)
        for k in (-1,1):
            q.rod('steel',(u+.62*k,.356,z+2.583),(u+.62*k,-.509,z+2.263),.013,8)
    # Open bays below the two high roof beams. Set the window pair back.
    w.base(LIME,-8.959,.511,z-.051,5.997,.441,3.792)
    w.base(LIME,-5.643,.548,z-.076,.659,.466,3.811)
    w.base(LIME,-2.921,.561,z-.071,.677,.471,3.809)
    w.base(LIME,4.029,.559,z-.069,.653,.476,3.806)
    w.base(LIME,.002,.519,27.253,24.167,.411,.514)
    w.base('cap',0,.412,27.209,24.033,.27,.097)
    # A back wall and the door are visible through the central opening.
    w.base(LIME,-.556,3.226,z-.162,10.03,.443,3.898)
    q.door(1.746,3.053,z+.072,1.199,2.221)
    q.base('stone',1.746,2.973,z-.072,1.54,.59,.161)
    q.panes(-3.584,2.996,z+2.126,1.142,1.547,2,.358,gl='glass3')
    for u,depth in ((-5.493,3.056),(4.144,6.867),(12.103,6.938)):
        w.base(LIME,u,.298+depth/2,z-.012,.391,depth,3.741)
    wall=Wall(g,X,YT+6.796); glass=Wall(p,X,YT+6.796)
    for t in (6.164,10.151):
        wall.infill(LIME,t,.095,z-.119,3.987,3.835,[(t,z+1.054,1.696,1.624)],.551)
        glass.panes(t,.237,z+1.866,1.696,1.624,2,.322)
    w.base('stone',8.121,.579,z+.016,7.928,.468,.289)
    # Narrow cross members span the open segment at the end. Its floor sits
    # below the high roof, visible in the overhead and both oblique views.
    w.base(LIME,8.117,.577,27.526,7.923,.493,.267)
    w.base(LIME,8.117,7.848,27.352,7.92,1.751,.402)
    w.base(LIME,8.117,7.418,z,7.917,.44,3.395)
    g.base(LIME,X-6.231,YT+5.687,z-.156,19.642,4.479,3.881)
    g.base(LIME,X+14.288,YT+4.127,z-.153,3.758,7.539,3.878)
    g.base(LIME,X-10.73,YT+1.994,z-.133,10.937,2.802,3.853)

def _canopy_steel(w,u,width,z):
    # Light steel cantilevers and a shallow cover mounted to the passage lintel.
    count=4
    step=(width-.512)/count
    for j in range(count+1):
        x=u+step*(j-count/2)
        w.box('metal',x,.294,z-.096,.176,.116,.298)
        w.box('metal',x,-.237,z-.044,.087,1.155,.089)
        w.rod('metal',(x,.302,z-.205),(x,-.637,z-.076),.037,8)
        for k in (-1,1):
            w.rod('trim',(x+.051*k,.256,z+.007),(x+.051*k,.207,z+.007),.011,6)
        if j<count:
            w.box('wg_teal',x+step/2,-.211,z+.014,step-.012,1.118,.031)
    for v in (-.789,.294):
        w.box('steel',u,v,z+.006,width-.234,.057,.053)

def _links(g,joinery,ground,body):
    for side,outer in ((1,XR),(-1,XL)):
        inner=X+side*W
        mid=(inner+outer)/2
        d=YB-YL; yc=(YB+YL)/2
        width=abs(outer-inner)
        w=Wall(g,mid,YB,pi)
        p=Wall(joinery,mid,YB,pi)
        # Level 1 is open from court to court. Only the second and upper
        # storeys bridge the two side passages.
        body.base(LIME,mid,yc,ARCH+.177,width+.017,d-1.934,H6-1.077-ARCH)
        ground.base('concrete',mid,yc,.01,width+.018,d-.443,.017)
        for k in range(1,6):
            ground.base('drip',mid,yc+(k-3)*d/6,.022,width-.057,.011,.009)
        ground.base('wall',mid,yc,ARCH,width+.026,d-.463,.337)
        for k in range(4):
            y=YL+.672+k*(d-1.302)/3
            ground.base(LIME,mid,y,ARCH-.079,width-.216,.383,.111)
        for k in range(3):
            y=YL+.659+(k+.5)*(d-1.305)/3
            for s in (-1,1):
                x=mid+s*2.758
                ground.base('trim',x,y,ARCH-.072,1.346,.344,.093)
                ground.base('light',x,y,ARCH-.091,1.294,.281,.041)
                if not k:ground.base('trim',x,yc,ARCH-.027,.025,d-.953,.029)
        # Edge piers keep the aerial walk-through free of infill.
        for k in range(4):
            if k in (1,2):continue
            y=YL+.643+k*(d-1.256)/3
            x=outer-side*.223
            ground.base(LIME,x,y,.019,.63,.582,ARCH+.023)
            ground.base('stone',x,y,.011,.654,.608,.182)
        # Aperture width and 3x4 divisions per storey read from the east arch.
        centres=(-2.324,2.208)
        clear=2.412
        w.infill(LIME,0,.338,ARCH,width,H6-.864-ARCH,
                 [(t,4.705,clear,18.17) for t in centres],.663)
        for i,u in enumerate(centres):
            for j in range(5):
                z=4.705+j*STEP
                if j:w.base(LIME,u,.513,z-.142,clear,.411,.142)
                occur=(0,) if j in (0,3) else ((1,i*2),) if j%2 else (1,)
                h=3.788 if j<4 else 2.464
                screen(p,u,.482,z,clear,z+h,3,4 if j<4 else 3,moving=occur)
        for z in (4.373,8.679,12.509,16.493,20.397,23.249):
            intervals=((-width/2+.031,centres[0]-clear/2-.015),
                       (centres[0]+clear/2+.011,centres[1]-clear/2-.012),
                       (centres[1]+clear/2+.013,width/2-.024))
            for a,b in intervals:bands(w,(a+b)*.5,.338,z,b-a)
        _canopy_steel(w,0,width,4.028)
        # Structural return and the vertical cover against the classroom gable.
        front=Wall(ground,outer,YB,pi)
        front.base('trim',side*.105,.278,.018,.212,.143,20.783)
        front.base('metal',side*.091,.197,.012,.054,.051,20.781)
        for s in range(12):
            front.box('steel',side*.091,.164,1.036+s*1.743,.195,.024,.027)
        for finish,z in (('metal',20.604),('trim',.071)):
            front.box(finish,side*.103,.164,z,.23,.066,.119)
        # A little offset between the north face of the link and the front of
        # its neighbour. The flashing is part of the covered walk.
        front.base('metal',side*.027,-.19,.027,.135,1.02,20.56)
        front.base('trim',-side*.124,-.598,.025,.242,.091,20.639)
        sidewall=Wall(g,outer,yc,side*pi/2)
        sidewall.base(LIME,0,.058,ARCH,d-.572,.276,H6-ARCH-.88)
        # South elevation. At first floor the apertures sit directly above a
        # clear arch. Four white upper levels have recessed red spandrels.
        b=Wall(g,mid,YL)
        q=Wall(joinery,mid,YL)
        b.base(LIME,0,.609,ARCH,width,.707,.603)
        for j in range(1,6):
            z=j*STEP
            for k in (-1,1):
                u=k*width/4
                h=2.163 if j<5 else 1.797
                m=LIME if j>=2 else BASE
                b.infill(m,u,.582,z,width/2,STEP,[(u,z+1.069,2.459,h)],.428)
                q.panes(u,.711,z+1.069+h/2,2.459,h,3,.283)
                if j>1:
                    b.base(RED,u,.533,z+.144,width/2-.554,.233,.833)
                    _casing(b,u,.534,z+1.065,width/2-.573)
                if j==5:lintel(b,u,.31,z+2.978,width/2-.493,.421,.36)
        _pillar(b,0,.288,.647,7.835,15.744,.618)
        _pillar(b,side*(width*.5-.351),.292,.554,7.84,15.708,.658)
        b.base(LIME,0,.572,7.778,width,.588,.671)
        b.base(LIME,0,.586,23.102,width,.632,.946)

def _telephone(w,u):
    # The nine green wall phones are visible in the east passage only.
    z=1.351
    w.box('steel',u,.028,z,.233,.059,.397)
    w.box(PHONE,u,-.031,z,.22,.091,.383)
    w.box(PHONE,u,-.075,z+.044,.204,.081,.242)
    w.box('trim',u+.043,-.119,z+.017,.099,.019,.135)
    for j in range(4):
        for i in range(3):
            w.box('steel',u+.043+(i-1)*.027,-.132,z+.018+(1.5-j)*.031,.019,.012,.021)
    w.box(SEAL,u+.04,-.114,z+.117,.11,.018,.037)
    w.box(MIST,u+.04,-.123,z+.117,.097,.01,.027)
    w.box('black',u+.039,-.083,z-.103,.088,.012,.016)
    for k in (-1,1):
        a=u-.072
        b=z+.134*k
        w.rod(PHONE,(a,-.087,b),(a,-.176,b),.046,12)
        w.rod('trim',(a,-.095,b),(a,-.106,b),.052,12)
    w.wire(PHONE,[(u-.071,-.141,z-.133),(u-.073,-.19,z-.084),
                  (u-.073,-.19,z+.081),(u-.071,-.143,z+.138)],.026,9)
    # A little catenary under the receiver, tucked up at the second end.
    cable=[(u-.071,-.142,z-.166),(u-.077,-.147,z-.382)]
    for j in range(7):
        ang=pi*j/6
        cable.append((u+.012-.093*cos(ang),-.132+.041*j/6,z-.536-.101*sin(ang)))
    cable.extend([(u+.082,-.079,z-.34),(u+.037,-.058,z-.168)])
    w.wire('trim',cable,.007,6)
    w.rod('trim',(u,.001,z+.143),(u,.002,2.637),.011,9)
    w.box('cap',u,.008,2.636,.068,.039,.057)

def _phones(wall,tech):
    # Mount the apparatus to a short brick lining along the classroom wall.
    # This surface ends before the southernmost pair of columns.
    x=XR-.045
    p=Wall(wall,x,YB,-pi/2)
    q=Wall(tech,x,YB,-pi/2)
    p.base(BASE,5.421,.205,.009,9.441,.381,ARCH+.112)
    p.base('stone',5.435,.012,.016,9.462,.085,.126)
    q.rod('trim',(.771,.004,2.636),(9.821,.004,2.636),.016,9)
    for j in range(9):
        _telephone(q,1.319+j*.917)
    q.wire('steel',[(9.72,.005,2.636),(9.819,.011,2.671),(9.838,.079,2.721),
                    (9.834,.071,3.445)],.012)

def _roof(g,upper):
    # Lower T-shaped roof. Single coping on the connected edges.
    roof(g,XL,XR,YL,YB,H6,sides=(1,1,0,1))
    roof(g,X-W,X+W,YB,YF,H6,solid=False,sides=(0,1,0,1))
    # The lower roof deck dies into the raised storey behind its window wall.
    g.base(LIME,X,(YB+YF)/2-.378,H6-1.146,2*W-.573,YF-YB-1.272,.278)
    g.base(ROOF,X,(YB+YF)/2-.389,H6-.882,2*W-.634,YF-YB-1.335,.059)
    g.base(LIME,X,YB,H6-1.09,2*W-.861,.912,.222)
    g.base(ROOF,X,YB,H6-.868,2*W-.614,.83,.042)
    for side,outer in ((-1,XL),(1,XR)):
        a,b=sorted((outer,X+side*W))
        roof(g,a,b,YL,YB,H6,solid=False,sides=(0,0,1,0))
        a,b=sorted((X+side*T,X+side*W))
        roof(g,a,b,YB,YF,H6,solid=False,sides=(0,0,1,0))
        g.base(LIME,(a+b)/2,YF-.752,H6-1.143,b-a-.516,.988,.287)
        g.base(ROOF,(a+b)/2,YF-.781,H6-.861,b-a-.618,.929,.042)
        roof_spigot(g,X+side*19.316,YF-1.872,H6-.835,.603)
    # The smaller inset area on the east side is lower than the main roof.
    # The two photographs from north and south show its continuous upper rim.
    roof(upper,X-T,X+T,YT,YF,H,solid=False)
    z=H-.884
    for a,b in ((-16.124,4.307),(11.961,16.124)):
        mid=X+(a+b)/2
        yc=(YT+YF)/2
        upper.base(LIME,mid,yc,z-.282,b-a,YF-YT-.528,.318)
        upper.base(ROOF,mid,yc,z+.009,b-a-.043,YF-YT-.639,.073)
        n=max(1,round((b-a)/3.653))
        for k in range(1,n):
            upper.base('roofedge',X+a+(b-a)*k/n,yc,z+.079,.033,YF-YT-1.117,.014)
        t=X+(b if a<0 else a)
        upper.base(LIME,t,yc,z-.053,.18,YF-YT-.711,.837)
        upper.base(FLASH,t,yc,z+.774,.247,YF-YT-.962,.071)
    for y,d in ((YT+.552,.576),(YF-1.097,1.631)):
        upper.base(LIME,X+8.136,y,z-.288,7.891,d,.345)
        upper.base(ROOF,X+8.136,y,z+.019,7.795,d-.05,.065)
    upper.base('roofedge',X+8.157,YF-1.869,z+.061,7.737,.132,.111)

def administration(parent):
    anchor=(.31,-123.005,0.)
    c=group(parent,'办公楼',*anchor)
    plant=Plant(c,'一中 · 办公楼')
    body,masonry,glass,service,entry,display=(Geo() for _ in range(6))
    rear,panes,tech,links,slabs,lights,phones,side,upper,platform,cover,rim=(Geo() for _ in range(12))
    body.base(LIME,X,(YL+YF)/2,0.,2*W-1.048,YF-YL-1.963,H6-1.007)
    _front_grid(plant,(masonry,glass,service))
    _front_sides(plant,(masonry,glass,service))
    _entrance(c,glass,entry,display)
    _sides(side,service,plant)
    _rear_grid(plant,(rear,panes,tech))
    _links(links,lights,slabs,body)
    _phones(slabs,phones)
    _high_floor(upper,platform)
    _roof(cover,rim)
    parts=grouped(c,'一中 · 办公楼',anchor,[
        ('下部主体',body),('北面墙与壁柱',masonry),('北窗与门厅',glass),
        ('北面雨管和空调板',service),('正门雨棚及踏步',entry),
        ('熄屏与背架',display),('侧墙及散水',side),
        ('南侧墙及垛柱',rear),('南窗',panes),('南侧挂件与风管',tech),
        ('穿堂上部墙与挑棚',links),('穿堂上部窗',lights),
        ('架空层梁柱与照明',slabs),('东穿堂话机',phones),
        ('七层女儿墙与露台',upper),('屋面通道门窗',platform),
        ('六层屋面与折檐',cover),('高区屋面及收边',rim)])
    parts[0]['依据']='院侧门头金字、成对竖窗与暗屏，场侧由十二榀窗及两侧首层穿堂组成。'
    parts[0]['层数说明']='两翼及后侧六层，前区中部七层。'
    parts[0]['标准层高_m']=STEP
    return c
