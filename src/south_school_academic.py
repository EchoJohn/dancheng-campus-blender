"""一中两排五层教学楼。内外端各一座梯间，南面为开放的外廊。"""
from dc import *
from south_school_parts import (
    LIME,LIGHT,RED,BASE,RAIL,ROOF,PEARL,SLATE,DUCT,GREEN,MIST,BLUE,
    Wall,grouped,screen,bands,roof,paving,lintel,storm_pipe,ac,label_side,folding)
from faculty_services import Plant,roof_spigot
from faculty_facade import PVC
from south_base import group

STEP=3.93
COPING=21.162
TOWER=23.419
# number, inscription, sign, absolute inner and outer x, south and north cornices.
WINGS=((1,'至善楼',1,35.40,103.75,-89.85,-75.92),
       (2,'崇德楼',-1,34.55,103.,-89.85,-75.92),
       (3,'复兴楼',1,35.79,103.7,-132.17,-118.5),
       (4,'行健楼',-1,35.18,102.9,-132.17,-118.5))

def _stepped_drain(w,u):
    # The tall white pier stops above the brick base. Two elbows take the
    # downpipe back under its soffit, clear of pedestrians at ground level.
    w.wire(PVC,[(u,.752,3.189),(u,.751,3.408),(u,.671,3.533),
                (u,.159,3.632),(u,.065,3.783),(u,.065,19.354),
                (u,.099,19.509),(u,.291,19.603)],.056,12)
    w.wire('brick',[(u,.536,.127),(u,.619,.127),(u,.748,.251),
                     (u,.752,.334),(u,.752,3.247)],.058,12)
    w.rod('trim',(u,.52,.127),(u,.563,.127),.065,11)
    w.rod('vent',(u,.518,.127),(u,.526,.127),.051,11)
    w.rod('brick',(u,.755,.79),(u,.644,.79),.052,12)
    w.rod('cap',(u,.647,.79),(u,.627,.79),.056,10)
    for z in (.933,2.736,4.148,6.051,8.129,10.041,12.031,14.084,16.123,18.149):
        v=.752 if z<3 else .065
        span=.121 if z<3 else .137
        w.rod('trim',(u,v,z-.018),(u,v,z+.018),.064,10)
        w.box('steel',u,v+span/2,z,.031,span,.042)
        w.box('trim',u,v+span,z,.119,.036,.113)
        if z>3.6 and z%3.93<1:
            w.rod(PVC,(u,v,z+.083),(u,v,z+.174),.068,10)

def _windows(col,plant,parts,s,left,right,north):
    # Twenty fifth-storey lights can be counted in both the aerial and oblique
    # elevation. Ground-storey openings span pairs of upper ones.
    mass,frames,lights,services=parts
    w=Wall(frames,0,north,pi);p=Wall(lights,0,north,pi);q=Wall(services,0,north,pi)
    span=right-left;pitch=span/20
    c=-s*(left+right)/2
    w.base('stone',c,.846,.007,span,.194,.235)
    for i in range(10):
        x=-s*(left+pitch*(i*2+1))
        p.bay(RED,x,.852,.015,2*pitch,4.01,3.219,2.558,.797,4,.41,
              thick=.406,openable=False)
    for i in range(21):
        u=-s*(left+i*pitch)
        w.base(LIGHT,u,.69,3.583,.594,1.018,16.566)
        w.base('drip',u,.354,3.558,.396,.257,.044)
        if i in (2,10,18):
            _stepped_drain(q,u)
    w.base(LIME,c,.704,3.568,span+.21,1.049,.529)
    w.base(LIME,c,.644,19.493,span+.391,.918,1.146)
    for j in range(1,5):
        z=j*STEP
        for i in range(20):
            u=-s*(left+pitch*(i+.5))
            # The brick face is behind the pale outer grid. The dimension of
            # the red return changes sides in a group of two adjacent windows.
            dx=s*(-.245,.112,-.112,.245)[i%4]
            p.bay(RED,u,.753,z,pitch,STEP,1.318,2.449,.748,2,.306,
                  offset=dx,recess=.115,thick=.526)
            clear=pitch-.533
            w.base(LIGHT,u,.687,z+.077,clear,1.003,.235)
            w.base('drip',u,.261,z+.28,clear,.12,.019)
            lintel(w,u,.194,z+3.34,pitch-.461,.578,.417)
            if i%4 in (1,2):
                t=u+s*(-1 if i%4==1 else 1)*.27
                ac(plant,q,t,.745,z+.305)
        if j<4:
            w.base(LIGHT,c,.739,z+3.852,span,.878,.191)
    # The central apron is narrowed at the bases of the flanking stairs.
    paving(w,c,span,depth=1.19,v=.861)

def _stair_glazing(col,parts,nm,num,s,inner,outer,south,north,plant):
    mass,liners,glass,services,lettering=parts
    w=Wall(liners,0,north,pi)
    p=Wall(glass,0,north,pi)
    q=Wall(services,0,north,pi)
    # For the rear pair the letters are on this north facade. For the front
    # buildings the same three letters turn onto the gable facing the square.
    for inside in (True,False):
        t=1 if inside else -1
        base=inner if inside else outer
        def U(v):return -s*(base+t*v)
        c=U(4.46)
        narrow=(U(1.698),U(3.293))
        strip=U(6.982)
        lower=[(u,.847,.854,2.536) for u in narrow]+[(strip,.849,1.387,2.551)]
        w.infill(BASE,c,.518,.009,8.92,3.848,lower,.741)
        for u,z,a,h in lower:
            if a<1.:
                p.panes(u,.65,z+h*.742,a,h*.516,1,0,gl=MIST,
                        openable=False,slider=False,apron=False)
                p.panes(u,.658,z+h*.242,a,h*.484,2,0,gl='wg_shadow',openable=False)
            else:
                p.panes(u,.649,z+h/2,a,h,2,.453,gl='wg_blue',openable=False,slider=False)
                for t0 in (z+.041,z+.503,z+1.417,z+h-.055):
                    q.box('trim',u,.537,t0,a+.074,.029,.021)
                for k in range(12):
                    q.base('steel',u+(k-5.5)*a/12,.541,z,.012,.013,h)
        # Four lines of narrow top-hung lights and paired full-height glazing.
        holes=[(u,4.889,.884,14.233) for u in narrow]+[(strip,4.889,1.549,14.233)]
        w.infill(LIME,c,.541,3.857,8.92,16.473,holes,.722)
        # The first bank sits over the AC cage. It has only three lights.
        # Rectifying the angled east-arch image shows the two upper hinges
        # on the second row from the sill of each four-light bank.
        levels=((4.889,7.794,3),(7.957,11.724,4),(11.887,15.654,4),(15.817,19.136,4))
        for j,(z,top,count) in enumerate(levels):
            for u in narrow:
                if j:
                    w.base(LIME,u,.742,z-.163,.884,.408,.163)
                screen(p,u,.671,z,.884,top,1,count,moving=(1 if j else 0,),color=MIST)
            if j:w.base(LIME,strip,.712,z-.163,1.549,.413,.163)
            screen(p,strip,.674,z,1.549,top,2,count,
                   moving=(((2 if j==1 else 0),int((j%2==0)==(s>0))),) if j else (),color=GREEN)
        for j in range(1,5):
            z=j*STEP+3.849
            for pos,span in ((.633,1.231),(2.496,.694),
                             (4.971,2.451),(8.333,1.136)):
                bands(w,U(pos),.541,z,span)
        w.base('stone',c,.481,.015,8.95,.097,.166)
        if inside and num>=3:
            # Low projecting twin rack below the first band of windows.
            label_side(col,Wall(lettering,0,north,pi),nm,num,U(5.061),.541,17.413,3.808)
            for u in narrow:
                ac(plant,q,u,.508,3.947,sill=True)
                for side in (-1,1):
                    q.box('metal',u+side*.676,.202,4.263,.031,.743,.048)
                    q.box('metal',u+side*.676,-.127,4.247,.024,.036,.765)
                    q.box('trim',u+side*.282,-.126,4.247,.021,.023,.758)
                    for z in (3.898,4.641):
                        q.box('trim',u+side*.676,.204,z,.033,.741,.034)
                for z in (3.898,4.641):
                    q.box('trim',u,-.129,z,1.395,.034,.029)
            q.wire('steel',[(U(.216),.62,4.247),(U(.584),.292,4.343),
                            (U(.854),.077,4.631),(U(1.147),.154,4.54),
                            (U(1.184),.569,4.487)],.021)
        if not inside:storm_pipe(q,U(.583),.415,.017,19.631,.131)
        paving(w,c,8.92,.947,.533)
    start=south+.311;end=north-.526
    for pos,central in ((inner,True),(outer,False)):
        center=(start+end)/2;span=end-start
        angle=-s*pi/2 if central else s*pi/2
        v=Wall(liners,s*pos,center,angle)
        v.base(RED,0,.561,.013,span,.497,3.829)
        v.base(LIME,0,.575,3.84,span,.472,16.451)
        v.base('stone',0,.301,.008,span,.125,.137)
        for j in range(1,6):bands(v,0,.337,STEP*j-.021,span-.053)
        # The rear inner gable forms the wall of the roofed passage.
        if central and num<=2:
            sign=Wall(lettering,s*pos,center,angle)
            label_side(col,sign,nm,num,-s*.398,.339,17.386,3.846)
        if not central or num<=2:
            paving(v,0,span,.789,.328)
        if not central:
            storm_pipe(v,-s*(span*.5-.764),.23,.009,19.867,.126)
    # The middle body stops behind the staggered window sections.
    mass.base(LIME,s*(outer+inner)/2,(north-1.212+south+3.434)/2,0.,
              outer-inner-1.467,north-1.212-south-3.434,20.181)

def _class_bay(w,u,z,width,direction):
    door=u+direction*(width*.5-.837)
    win=u-direction*.752
    holes=[(door,z+.029,1.091,2.388),(door,z+2.466,1.087,.487),
           (win,z+.939,2.632,2.013)]
    w.infill(LIME,u,3.156,z,width,STEP,holes,.338)
    w.door(door,3.248,z+.032,1.091,2.383)
    w.base('stone',door,3.112,z+.003,1.12,.363,.032)
    w.panes(door,3.27,z+2.7095,1.087,.487,2,0,gl='glass3',apron=False)
    w.panes(win,3.287,z+1.9455,2.632,2.013,3,.309)
    w.base('stone',win,3.145,z+.014,2.955,.109,.151)
    # Dark doors and the low notice rails are visible in the court photograph.
    # No unreadable class names or temporary posters are invented.
    w.base('trim',win,3.079,z+3.031,2.125,.118,.137)
    w.base('bandblue',win,3.011,z+3.047,2.077,.032,.095)
    w.box('alum',door,3.135,z+3.141,.523,.079,.194)
    w.box('wg_blue',door,3.086,z+3.141,.487,.035,.169)

def _gallery(parts,s,left,right,inner,outer,south):
    structure,joinery,rails,ceiling=parts
    w=Wall(structure,0,south);p=Wall(joinery,0,south)
    v=Wall(rails,0,south);q=Wall(ceiling,0,south)
    # South photo from the basketball courts: 2 short + 10 standard + 2 short bays.
    edges=[inner+.512,(inner+.512+left)*.5]+[left+i*(right-left)/10 for i in range(11)]+[
           (outer-.512+right)*.5,outer-.512]
    center=s*(inner+outer)/2;span=edges[-1]-edges[0]
    for i,d in enumerate(edges):
        u=s*d
        w.base(LIME,u,.467,.014,.398,.55,19.852)
        w.base('stone',u,.452,.017,.423,.581,.225)
        if i in (3,7,11):
            storm_pipe(q,u,.081,.009,19.58,.162)
    for j in range(5):
        z=.143+j*STEP
        w.base('wall',center,1.871,.015 if j==0 else z-.223,span+.362,3.286,
               .129 if j==0 else .231)
        v.base(PEARL,center,1.789,z+.004,span+.017,2.856,.024)
        v.base('drip',center,.623,z+.021,span,.081,.013)
        v.base('stone',center,3.127,z+.021,span,.073,.123)
        for a,b in zip(edges,edges[1:]):
            x0=s*(a+b)/2;wide=b-a
            v.base('drip',x0,.829,z+.022,.016,.923,.009)
            v.base('drip',x0,1.95,z+.022,.016,1.319,.009)
        if j:
            mid=z+.358
            w.box(RAIL,center,.44,mid,span,.251,.873)
            w.box('grey',center,.447,z+.768,span,.29,.091)
            w.box('drip',center,.328,z-.099,span,.038,.044)
            # White metal balustrades above the brick parapet.
            v.box('alum',center,.424,z+1.171,span,.059,.054)
            v.box('metal',center,.423,z+.877,span,.032,.027)
            for i in range(401):
                u=s*(edges[0]+i*span/400)
                v.base('alum',u,.424,z+(.789 if i%8==0 else .882),
                       .033 if i%8==0 else .017,.027,.363 if i%8==0 else .267)
        else:
            # Two shallow nosings above the yard, below the inner doors.
            w.base('stone',center,-.141,.01,span+.134,.887,.067)
            w.base('concrete',center,.076,.069,span+.117,.633,.076)
            for i in range(1,30):
                x0=s*(edges[0]+i*span/30)
                v.box('drip',x0,-.433,.078,.013,.261,.009)
                v.box('drip',x0,.041,.143,.013,.485,.011)
        for i,(a,b) in enumerate(zip(edges,edges[1:])):
            u=s*(a+b)*.5; width=b-a
            if 2<=i<12:
                _class_bay(p,u,z,width,s*(1 if i%2 else -1))
            else:
                if i in (0,13):
                    p.bay('ivory',u,3.155,z,width,STEP,2.381,1.897,.948,3,.331,thick=.341)
                else:
                    p.base(LIME,u,3.321,z,width,.341,STEP)
                    p.door(u,3.212,z+.031,1.173,2.391)
            q.box('ivory',s*a,1.802,z+STEP-.29,.351,2.898,.271)
            if i%2==0:
                q.box('steel',u,1.728,z+STEP-.286,1.233,.269,.124)
                q.box('light',u,1.728,z+STEP-.344,1.189,.222,.047)
        q.box('trim',center,2.831,z+STEP-.314,span,.046,.063)
        for i in range(15):
            q.box('trim',s*edges[i],2.831,z+STEP-.277,.033,.158,.131)
    w.base(LIME,center,.538,19.356,span+.477,.576,1.283)
    w.base(LIME,center,1.81,19.571,span+.341,3.225,.713)
    w.box('cap',center,.301,19.368,span+.43,.139,.067)
    w.base('drip',center,.297,19.312,span,.041,.039)

def _roof(g,h,s,inner,outer,south,north):
    x0,x1=sorted((s*inner,s*outer))
    left=inner+8.92;right=outer-8.92
    mid=(x0+x1)/2
    # The long north eave breaks back to meet each stair. This small return
    # and the changed width of the cornice are conspicuous in the close views.
    a,b=sorted((s*(left-.286),s*(right+.286)))
    edge=north-.342
    roof(g,x0,x1,south,edge,COPING,under=.926,divider=[a,b],sides=(1,1,0,1))
    for low,high,yn in ((x0,a,edge),(a,b,north),(b,x1,edge)):
        roof(g,low,high,south,yn,COPING,solid=False,under=.926,sides=(0,0,1,0))
    g.base(LIME,mid,north-.49,COPING-1.196,b-a-.116,.492,.302)
    g.base(ROOF,mid,north-.704,COPING-.896,b-a-.196,.343,.035)
    for t,angle in ((a,-pi/2),(b,pi/2)):
        w=Wall(g,t,north-.219,angle)
        g.base(LIME,t-.271*sin(angle),north-.511,COPING-.996,.483,.464,.665)
        g.base(LIME,t+.056*sin(angle),north-.821,COPING-.994,.573,.412,.666)
        folding(w,0,.197,COPING,.442)
    g.base('roofedge',mid,north-3.876,COPING-.875,outer-inner-1.406,.128,.044)
    for i in range(5):
        xx=s*(left+(i+.47)*(right-left)/5)
        roof_spigot(g,xx,north-1.037,COPING-.864,.245)
    for inside in (True,False):
        lo,hi=(inner+3.897,left) if inside else (right,outer-.193)
        a,b=sorted((s*lo,s*hi))
        x=(a+b)/2
        ys=south+3.498;yn=north-.461
        h.base(LIME,x,(ys+yn)*.5,COPING-.881,b-a-.648,yn-ys-.653,TOWER-COPING+.194)
        roof(h,a,b,ys,yn,TOWER,under=.668)
        exitwall=Wall(h,x,ys)
        exitwall.base('stone',0,.234,COPING-.876,b-a-.531,.229,.218)
        # The photo looking north from above the courts shows two shaded exits
        # on the wider western stair and one exit on the short headhouse.
        for u in ((-1.964,1.964) if b-a>7 else (0.,)):
            z0=COPING-.767
            exitwall.base('steel',u,.297,z0,1.589,.114,2.048)
            for k in (-1,1):
                t=u+k*.376
                exitwall.base(SLATE,t,.224,z0+.017,.738,.046,1.968)
                exitwall.box('steel',t,.193,z0+.161,.68,.038,.143)
                exitwall.box('metal',t,.188,z0+1.499,.469,.039,.435)
                exitwall.box('wg_shadow',t,.167,z0+1.499,.403,.021,.376)
                for h0 in (.157,1.051,1.827):
                    exitwall.rod('metal',(u+k*.747,.207,z0+h0),
                                 (u+k*.747,.207,z0+h0+.112),.015,8)
                for h0 in (.954,1.192):
                    exitwall.rod('trim',(u+k*.076,.216,z0+h0),
                                 (u+k*.076,.127,z0+h0),.015,9)
                exitwall.rod('alum',(u+k*.076,.128,z0+.934),
                             (u+k*.076,.128,z0+1.212),.015,10)
            exitwall.box('cap',u,.062,COPING-.823,1.864,.733,.105)
            exitwall.box('metal',u,-.042,TOWER-.938,1.997,.925,.068)
            exitwall.box('drip',u,-.467,TOWER-.977,1.96,.071,.036)
            for k in (-1,1):
                exitwall.rod('steel',(u+.817*k,.352,TOWER-.785),
                             (u+.817*k,-.398,TOWER-.938),.012,8)

def building(parent,num,nm,s,inner,outer,south,north):
    xc=s*(inner+outer)/2;cy=(north+south)/2
    col=group(parent,nm,xc,cy)
    plant=Plant(col,'一中 · '+nm)
    mass,frames,lights,services,liners,endglass,lettering=(Geo() for _ in range(7))
    corridor,windows,rail,lamps,cover,towers=(Geo() for _ in range(6))
    left=inner+8.92;right=outer-8.92
    _windows(col,plant,(mass,frames,lights,services),s,left,right,north)
    _stair_glazing(col,(mass,liners,endglass,services,lettering),nm,num,s,inner,outer,south,north,plant)
    _gallery((corridor,windows,rail,lamps),s,left,right,inner,outer,south)
    _roof(cover,towers,s,inner,outer,south,north)
    parts=grouped(col,'一中 · '+nm,(xc,cy,0),[
        ('楼体',mass),('北窗间墙与窗楣',frames),('北面红砖与平移窗',lights),('梯间墙与分格缝',liners),
        ('端部玻璃及上悬窗',endglass),('楼名支钉',lettering),('落水管与空调板',services),
        ('南廊梁板与首层踏步',corridor),('南向门窗',windows),('栏板扶手及铺地',rail),
        ('明线与照明',lamps),('檐口和屋面',cover),('出屋面梯间',towers)])
    parts[0]['依据']='北面二十列窄窗，南面十四开间外廊。屋顶梯间局部高起。'
    parts[0]['层数']=5
    parts[0]['标准层高_m']=STEP
    return col
