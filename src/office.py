"""Central seven-level office building, linking portico, roof screen and auditoria."""
from dc import *
from construction import grouped, ventcap
from faculty_facade import Wall, finishes, flatroof, tie_letters, FLASH, SEAL
from faculty_services import Plant, roof_spigot

Y0,Y1=134.4,158.3
YC=(Y0+Y1)/2
AX=11.90
RISE=4.00
DECK=24.50
UPPER=28.12
TOWER=32.874

def pillar(g,x,y):
    # Polished warm granite, turned plinth, two projecting beads and a flared capital.
    section=[(.668,.005),(.67,.073),(.661,.089),(.644,.094),(.645,.106),
             (.666,.122),(.664,.149),(.636,.174),(.619,.206),(.596,.229),
             (.584,.283),(.60,.297),(.613,.31),(.615,.323),(.602,.342),(.565,.35),
             (.559,.363),(.559,7.198),(.576,7.212),(.61,7.226),(.618,7.274),
             (.602,7.281),(.661,7.310),(.687,7.348),(.685,7.478)]
    k=48
    vs=[(x+r*cos(i*tau/k),y+r*sin(i*tau/k),z) for r,z in section for i in range(k)]
    fs=[]
    for j in range(len(section)-1):
        for i in range(k):
            a=j*k+i;b=j*k+(i+1)%k
            fs.append((a,b,b+k,a+k))
    first=len(g.f)
    g.mesh('大堂 · 樱花红石材',vs,fs+[tuple(reversed(range(k))),tuple(range(len(vs)-k,len(vs)))])
    g.sm.extend(range(first,first+len(fs)))
    for z in (1.697,3.071,4.441,5.812):
        g.cyl('大堂 · 柱缝',x,y,z,.561,.006,48)

def displayboard(col,w,d,palette,roster=False):
    """Hall frames and inset notices. All portrait and personal data areas stay blank."""
    w.box('wall',d,-.144,3.52,7.447,.194,6.153)
    w.box('大堂 · 红棕',d,-.262,6.041,7.098,.093,.444)
    w.box('bandblue',d,-.258,.814,7.085,.078,.233)
    # Folded aluminium edging, mitred joints and dark seal separate from the board.
    for s in (-1,1):
        w.box('metal',d+s*3.609,-.269,3.599,.163,.186,5.971)
        w.box('steel',d+s*3.51,-.266,3.708,.021,.148,5.704)
        w.box('metal',d,-.265,3.599+s*2.891,7.056,.187,.187)
        for i in (-1,1):w.box(SEAL,d+s*3.61,-.365,3.59+i*1.457,.158,.009,.011)
        for i in (-1,0,1):
            w.box(SEAL,d+i*1.831,-.361,3.599+s*2.89,.011,.008,.181)
    w.box('alum',d,-.285,2.071,7.027,.145,.181)
    for i in range(6):
        center=d+(i-2.5)*1.166
        w.box('cap',center,-.272,1.382,1.162,.084,1.163)
        w.box('ivory',center,-.315,1.386,1.095,.032,1.098)
        w.box('bandblue',center,-.334,1.866,1.062,.019,.127)
        w.box('大堂 · 红棕',center,-.34,1.735,.961,.015,.038)
        for j in range(11):
            w.box('stone',center-.016*(j%3),-.338,1.654-j*.071,.976-.034*(j%3),.013,.018)
        w.box('alum',center-.572,-.339,1.391,.029,.044,1.211)
    if roster:
        # Reproduce the frame divisions only. The field is a grid of empty cards.
        w.box('大堂 · 杏黄',d,-.268,3.997,7.028,.084,3.669)
        for i in range(31):
            u0=d+(i-15)*.2216
            for j in range(13):
                z0=5.637-j*.273
                w.box('大堂 · 影像蓝' if (j+2*i)%5 else '大堂 · 亮灰',u0,-.313,z0,.179,.018,.186)
                w.box('stone',u0,-.318,z0-.118,.133,.016,.017)
        for i,body in enumerate(('教务处','政教处','教科室','团委','心理咨询室')):
            w.tag(col,body,d-2.949+i*1.202,-.373,2.073,.356 if i<3 else (.231 if i==3 else .584),
                  .108,'大堂 · 红棕',.034,'hei',name='门厅栏签 · '+body)
    else:
        w.box('大堂 · 照片底',d,-.272,3.995,7.032,.081,3.653)
        for i in range(6):
            u0=d+(i-2.5)*1.163
            w.box(palette,u0,-.315,5.607,1.107,.015,.246)
            for j in range(3):
                x=u0+(j-1)*.351
                w.box('大堂 · 亮灰',x,-.314,3.852,.033,.019,3.043)
                w.box('ivory',x+.074,-.313,3.852,.112,.015,3.043)
            for j in range(12):
                w.box('大堂 · 亮灰',u0,-.329,2.447+.251*j,1.107,.015,.015)
    w.box('trim',d,-.319,6.625,7.186,.119,.051)
    for s in (-1,1):
        w.rod('light',(d+s*2.8,-.326,6.513),(d+s*3.477,-.326,6.513),.022,8)
        for a in (2.817,3.431):
            w.box('steel',d+s*a,-.326,6.559,.036,.071,.118)

def _letter_mounts(ob,g):
    # Upper strokes rise above the concrete edge. The bronze brackets return past
    # the wall and turn down to the coping under each separate stroke.
    import bmesh
    bm=bmesh.new();bm.from_mesh(ob.data)
    for v in bm.verts:v.tag=False
    for v in bm.verts:
        if v.tag:continue
        pending=[v];v.tag=True;faces=set()
        while pending:
            vertex=pending.pop();faces.update(vertex.link_faces)
            for e in vertex.link_edges:
                w=e.other_vert(vertex)
                if not w.tag:w.tag=True;pending.append(w)
        if not faces:continue
        f=max(faces,key=lambda f:(f.calc_area() if f.normal.z<-.9 else 0.,-f.index))
        p=f.calc_center_median()
        x,z=p.x+ob.location.x,p.y+ob.location.z
        back=ob.location.y+.079
        target=Y0-.028 if z<24.534 else Y0+.167
        g.rod('bronze',(x,back,z),(x,target,z),.018,7)
        if z>=24.534:g.rod('bronze',(x,target,24.493),(x,target,z+.018),.021,8)
    bm.free()

def _signs(col,sign):
    """Raised lettering and a divided enamel banner, then the dark unlit LED screen."""
    sign.box('steel',0,Y0-.29,16.04,24.398,.301,2.227)
    for s in (-1,1):
        sign.box('signblue',6.088*s,Y0-.482,16.04,12.161,.103,2.169)
        sign.box('大堂 · 浅蓝',0,Y0-.543,16.04+s*.86,22.24,.023,.032)
        sign.box('大堂 · 浅蓝',s*11.35,Y0-.543,16.04,.032,.023,1.258)
        for d in (-1,1):
            sign.line('大堂 · 浅蓝',[(s*(11.12+.23*cos(pi*i/20)),Y0-.543,16.04+d*(.629+.23*sin(pi*i/20))) for i in range(11)],.018,7)
            sign.box('metal',s*6.073,Y0-.342,16.04+d*1.111,12.15,.315,.042)
        for i in range(6):
            sign.box('steel',(i+.274)*2.091*s,Y0-.258,14.873,.109,.586,.124)
            sign.rod('metal',((i+.274)*2.091*s,Y0-.56,14.984),((i+.274)*2.091*s,Y0-.511,14.984),.015,6)
    for s,word in [(-1,'尊严来自实力'),(1,'成绩源于实干')]:
        label(col,'校训牌 · '+word,word,5.6*s,Y0-.559,16.04,10.123,1.344,'white',0,.059,'hei')
    for i,ch in enumerate('综合办公楼'):
        ob=label(col,'鎏金楼名 · '+ch,ch,(i-2)*4.06,Y0-.574,24.376,2.241,1.952,'brass',0,.192)
        _letter_mounts(ob,sign)
    # Small rectangular floodlights between the signs with recessed individual lenses.
    for i in range(6):
        x=(i-2.5)*4.06
        sign.box('steel',x,Y0-.021,24.961,.562,.139,.304)
        sign.box('black',x,Y0-.092,24.961,.513,.035,.266)
        for j in range(4):
            for d in (-1,1):
                u=x+(j-1.5)*.119
                sign.rod('metal',(u,Y0-.104,24.961+d*.062),(u,Y0-.124,24.961+d*.062),.043,8)
                sign.rod('大堂 · 亮灰',(u,Y0-.124,24.961+d*.062),(u,Y0-.132,24.961+d*.062),.031,8)
        for d in (-1,1):
            sign.box('metal',x+d*.247,Y0+.043,24.794,.033,.099,.492)
    # The diagonal corners of the aluminium surround, seams and side vents are
    # actual profiles. Keep display contents empty for the undated reconstruction.
    sign.box('steel',0,Y0-.18,9.13,10.326,.766,5.42)
    sign.box('black',0,Y0-.575,9.13,9.914,.051,5.014)
    screen=Wall(sign,0,Y0)
    for s in (-1,1):
        sign.box('steel',s*4.53,Y0+.36,9.64,.224,1.2,4.41)
        sign.box('trim',0,Y0-.595,9.13+s*2.607,10.388,.092,.202)
        sign.box('trim',s*5.069,Y0-.591,9.13,.246,.088,5.012)
        for i in range(1,9):
            sign.box('steel',(-4.5+i)*1.147,Y0-.647,9.13+2.607*s,.015,.018,.201)
        for i in (-1,1):
            screen.rod('steel',(s*4.956,-.654,9.13+i*2.51),(s*5.177,-.654,9.13+i*2.692),.008,6)
        for i in range(15):
            sign.box('black',s*5.069,Y0-.636,9.13+(i-7)*.043,.109,.019,.019)
        for j in (-2,-1,1,2):
            sign.box('steel',s*5.069,Y0-.637,9.13+j*.882,.245,.018,.018)
            sign.box('seam',s*5.168,Y0-.18,9.13+j*.882,.015,.761,.018)
        for z in (7.62,10.71):
            sign.box('steel',s*3.97,Y0+.723,z,.141,1.573,.14)
            sign.rod('steel',(s*3.97,Y0+.235,z-.415),(s*3.97,Y0+1.129,z+.436),.046,7)

def _portal(col,det,s):
    a=-s*pi/2
    door=Wall(det,s*AX,YC,a)
    door.box('grey',0,-.032,3.92,22.3,.109,7.78)
    for d in (-6.3,6.3):
        displayboard(col,door,d,'大堂 · 浅蓝' if s*d>0 else '大堂 · 杏黄',s<0 and d>0)
    door.box('base',0,-.14,1.75,4.56,.156,3.5)
    door.panes(0,-.262,1.559,3.942,2.997,4,.229,gl='teal',openable=False,slider=False,apron=False)
    door.box('stone',0,-.351,.038,4.323,.769,.076)
    door.box('metal',0,-.434,.081,3.991,.243,.019)
    for side in (-1,1):
        door.box('metal',side*1.998,-.261,1.689,.124,.234,3.348)
        door.box('trim',side*.481,-.347,.192,.917,.041,.173)
        for h in (.204,1.929):
            door.rod('metal',(side*.967,-.359,h),(side*.967,-.359,h+.113),.026,8)
        door.rod('metal',(side*.157,-.453,.862),(side*.157,-.453,1.701),.028)
        for h in (.936,1.631):
            door.rod('metal',(side*.157,-.453,h),(side*.157,-.257,h),.023)
    door.box('trim',0,-.256,3.123,4.082,.259,.145)
    door.box('bandblue',0,-.231,3.652,3.947,.263,.783)
    door.box('大堂 · 浅蓝',0,-.367,3.652,3.776,.016,.656)
    door.box('signblue',0,-.379,3.652,3.744,.021,.627)
    door.panes(0,-.159,5.374,3.934,1.964,5,.29,gl='wg_curtain',openable=False,slider=False)
    # Peripheral skirting on the actual wall, stopping short of both door leaves.
    for t in (-1,1):
        door.box('stone',t*6.579,-.134,.163,8.975,.15,.275)
        door.box('steel',t*6.579,-.153,.128,8.977,.168,.077)

def center(root):
    from faculty_sky import roof_openings
    col=collection('主跨 · 双层架空门厅与连桥',root)
    plant=Plant(col,'中央跨廊')
    hall,skin,glass,detail,roof,sign,skylight,boards=(Geo() for _ in range(8))
    hall.base('wall',0,YC,7.44,2*AX,Y1-Y0-.413,.55)
    for x in (-3.97,3.97):
        for y in (Y0+.53,Y0+6.78,Y1-6.78,Y1-.53):
            pillar(hall,x,y)
            hall.cyl('大堂 · 柱缝',x,y,.009,.672,.018,48)
            hall.cyl('大堂 · 樱花红石材',x,y,7.337,.716,.081,48,.748)
            for i in range(4):
                a=tau*(i+.125)/4
                hall.box('大堂 · 柱缝',x+.559*cos(a),y+.559*sin(a),3.789,.006,.005,6.805,a)
        hall.base('wall',x,YC,7.31,.85,Y1-Y0,.65)
    for y in (Y0+.55,Y0+6.78,Y1-6.78,Y1-.55):
        hall.base('wall',0,y,7.31,AX*2.016,.92,.69)
    for i in range(-5,6):
        hall.base('wall',i*1.98,YC,7.2,.237,Y1-Y0-1.4,.31)
    for x in (-8,0,8):
        for j in range(4):
            v=137.4+j*6
            detail.box('大堂 · 灯罩',x,v,7.16,1.313,.382,.059)
            detail.box('light',x,v,7.129,1.252,.333,.038)
            detail.box('alum',x,v,7.283,.301,.153,.236)
            for d in (-1,1):detail.box('alum',x+d*.616,v,7.122,.037,.374,.087)
    hall.base('ivory',0,YC,7.93,AX*2,Y1-Y0-5.7,3.92)
    hall.base('wall',0,YC,11.76,2*AX,Y1-Y0+.23,.45)
    hall.base('wall',0,YC,12.07,AX*2,Y1-Y0-1.06,12.35)
    for north in (False,True):
        y=Y1 if north else Y0; a=pi if north else 0
        w=Wall(skin,0,y,a);p=Wall(glass,0,y,a);q=Wall(detail,0,y,a)
        for i in range(3):
            u=(i-1)*7.93
            p.bay('grey',u,2.50,7.97,7.93,3.8,7.24,2.776,.514,7,.277,low=.248,thick=.38)
            q.railing(u,2.069,7.96,7.75,.9,'steel',.17)
            q.box('trim',u,2.069,8.73,7.74,.041,.033)
        for x in (-3.97,3.97):
            w.base('wall',x,1.31,7.4,.71,2.68,4.47)
        step=AX/3
        for i in range(6):
            u=(i-2.5)*step
            p.bay('大堂 · 红棕',u,.38,12.,step,4.,2.977,1.806,1.017,4,.309)
            # The top two storeys share a red-brown wall, without a white floor beam.
            win1=(u+.249,16.813,2.771,2.431)
            win2=(u+.249,21.105,2.771,1.859)
            p.infill('大堂 · 红棕',u,.38,16.,step,7.974,[win1,win2],.326)
            for x,z,ww,hh in (win1,win2):
                p.panes(x,.499,z+hh*.5,ww,hh,3,.293,apron=False)
                p.box('大堂 · 红棕',x,.335,z-.021,ww+.033,.131,.042)
            # Small air conditioner shelves beside piers, staggered occupied ledge.
            q.base('cap',u-1.387,.163,20.179,.913,.658,.109)
            if not north:
                place={0:(-1.024,.144,1.262),1:(.863,),2:(-.874,),4:(-.593,),5:(-.798,)}
                for off in place.get(i,()):
                    plant.place(q,u+off,.369,12.211)
            elif i in (0,1,3,4):
                plant.place(q,u-.747,.366,12.21)
            for z in (15.231,23.189):
                if z<16 and not north:continue
                for d in (-1,1):
                    q.box('cream',u+d*.91,.143,z+.196,1.666,.207,.421)
                q.box('wall',u,.104,z+.201,.168,.626,.511)
                q.box('wall',u,.065,z-.051,step-.295,.592,.131)
        w.box('wall',0,.108,12.035,23.93,.618,.363)
        w.box('wall',0,.089,15.792,23.977,.65,.406)
        for i in range(7):
            x=-AX+i*step
            w.base('wall',x,.17,11.84,.432,.64,12.655)
        w.base('wall',0,.07,23.664,2*AX+.25,.62,.784)
        w.box('cap',0,-.012,24.489,24.2,.83,.114)
        q.roof_fence(0,.192,24.534,23.91)
        for x in (-AX,-3.965,3.965,AX):
            w.base('wall',x,.43,24.444,.402,.481,3.858)
        for pos in (-7.935,.0,7.935):
            q.box('metal',pos,.193,25.357,.05,.083,.126)
    _signs(col,sign)
    roof.base('roof',0,YC,24.399,23.8,23.2,.096)
    roof_openings(roof,skylight,Y0,Y1,AX)
    for y in (Y0+.971,Y1-.971):
        roof.base('roofedge',0,y,24.492,23.714,.157,.023)
    for s in (-1,1):
        _portal(col,boards,s)
        # Slim dark cabling tucked into the two outer piers.
        x=s*11.84
        for z0 in (12.382,19.841,24.315):
            detail.box('metal',x,Y0-.19,z0,.113,.101,.066)
        detail.line('steel',[(x,Y0-.176,24.587),(x,Y0-.198,21.323),
            (x+s*.075,Y0-.19,18.212),(x,Y0-.168,15.986),(x,Y0-.179,12.347),
            (x+s*.769,Y0-.177,12.235)],.014,7)
    grouped(col,'中央跨廊',(0,YC,0),[('架空柱廊',hall),('白色框架',skin),('窗与墙',glass),
                    ('栏杆与机电',detail),('标识与大屏',sign),('门厅橱窗与侧门',boards),
                    ('屋面花架',roof),('圆形采光顶 · 环梁与玻璃',skylight)])

def _slit_glass(w,v,q,t,north):
    # True reveals on the southern wing, including the white return beside the
    # paired green stair windows. The rear stair tower conceals the inner wall.
    spans=(22.86,26.183)
    if north:
        w.base('wall',t*24.992,.802,0.,8.132,1.581,24.58)
        w.base('base',t*24.992,-.004,0.,8.132,.08,3.421)
    else:
        w.base('wall',t*20.43,.995,0,17.06,1.234,24.472)
        slots=[(t*u,.396,.419,22.975) for u in (13.123,14.063,15.003)]
        openings=[(t*19.645,.928+j*4,1.739,1.61) for j in range(6)]
        pairs=[(t*u,3.696,2.307,19.713) for u in spans]
        base=[(u,0,.419,3.394) for u,z,ww,hh in slots]
        ground=[openings[0]]+[(t*u,.943,2.107,1.863) for u in spans]
        w.infill('base',t*20.43,-.043,0,17.06,3.394,base+ground,.456)
        # The lower 397 mm of each slot is built solid under the sill.
        for u,_,ww,_ in base:
            w.base('base',u,.152,0,ww,.389,.396)
        upper=[(u,3.394,ww,h+z-3.394) for u,z,ww,h in slots]
        w.infill('wall',t*20.43,.012,3.394,17.06,21.134,upper+openings[1:]+pairs,.407)
        for u,z0,ww,hh in openings:
            v.panes(u,.122,z0+hh*.5,ww,hh,2,.299,apron=False)
        for i,(u,z0,ww,hh) in enumerate(slots):
            # Six stacked lengths with top-hung vents, set in a narrow white lining.
            h=hh/6
            for j in range(6):
                z=z0+j*h
                open_vent=(j*2+i+t)%5 in (0,1) or j==0
                v.narrow_glass(u,.081,z,ww,h,1,4,False,'alum',
                               tilts=(1,) if open_vent else (),seamless=False)
            for j in range(1,6):
                q.box('wall',u,.064,z0+j*h,.452,.194,.115)
        # A second pipe against the outer glass and the small exposed raceway
        # between the logo side panel and the first of the three vents.
        for x in (16.099,21.112):
            q.pipe(t*x,-.111,0,23.798,depth=.143,spacing=4.)
        for j in (1,2,3,4,5):
            z=j*4-.187
            q.seam(t*18.031,-.001,z,5.523)
            q.seam(t*12.51,-.001,z,.75)
            for x in (13.583,14.533):q.seam(t*x,-.001,z,.511)
        q.wire('steel',[(t*21.577,.292,24.547),(t*21.651,-.134,24.201),
                        (t*21.632,-.129,22.55),(t*21.53,-.116,21.322),(t*21.439,-.147,19.644),
                        (t*21.316,-.148,19.429),(t*20.637,-.134,19.318),
                        (t*20.411,.054,19.328)],.021,7)
    for u in spans:
        v.narrow_glass(t*u,.063 if not north else -.048,3.696,2.307,19.713,2,14,False,'steel',
                       tilts=((2,0),(6,1),(9,0)) if u==spans[0] else ((3,1),(7,1),(11,0)),
                       seamless=True)
        v.panes(t*u,.083 if not north else -.116,1.8745,2.107,1.863,3,.317)

def _lift(w,v,q,s,t,top,back):
    # A continuous roof footprint joins the tower and projecting north return.
    # It is not counted as a full eighth storey.
    w.base('wall',t*16.48,-.084,0,9.30,4.02,TOWER-.014)
    w.base('base',t*16.48,-2.128,0,9.3,.10,3.48)
    for j in range(1,8):q.seam(t*15.542,-2.102,j*3.96,7.321)
    v.narrow_glass(t*19.985,-2.168,.387,1.483,30.592,1,22,False,'steel',seamless=True)
    v.narrow_glass(t*16.486,-2.17,30.979,8.472,1.026,6,1,False,'steel',seamless=True)
    v.panes(t*15.4,-2.236,1.634,2.98,3.09,4,.25,gl='teal',apron=False,openable=False)
    q.box('stone',t*15.4,-2.422,.048,3.382,.697,.096)
    q.box('trim',t*15.4,-2.329,3.337,3.404,.545,.123)
    for i in (-1,1):
        q.rod('metal',(t*15.4+i*.123,-2.426,.834),(t*15.4+i*.123,-2.426,1.659),.024)
        for h in (.911,1.574):
            q.rod('metal',(t*15.4+i*.123,-2.426,h),(t*15.4+i*.123,-2.239,h),.021)
    top.base('wall',s*16.52,154.558,UPPER-.039,9.32,9.15,TOWER-UPPER+.035)
    flatroof(top,s*16.52,155.207,TOWER,9.39,10.525,.113)
    access=Wall(back,s*16.52,149.98)
    access.panes(0,-.061,31.409,8.266,.492,8,0,gl='wg_teal',openable=False)
    access.door(s*3.51,-.065,28.162,1.037,2.125)
    access.box('cap',s*3.51,-.163,28.176,1.268,.443,.077)
    access.pipe(-s*3.179,-.194,28.109,4.623,depth=.206)
    for a in (-1,1):
        side=Wall(back,s*16.52+a*4.66,155.162,a*pi/2)
        side.narrow_glass(0,-.058,31.012,9.736,.988,8,1,False,'steel',seamless=True)

def _outer_bays(w,v,q,t,north,plant):
    step=3.96; start=28.94; bays=10; end=start+step*bays
    delta=-.487 if not north else -.215
    center=t*(start+end)*.5
    for i in range(bays+1):
        u=t*(start+i*step)
        w.base('wall',u,.345+delta,3.35,.362,1.29,21.182)
    w.base('wall',center,.298+delta,3.348,step*bays,1.05,.559)
    w.base('cap',center,.024+delta,3.824,step*bays,.782,.065)
    for i in range(bays):
        u=t*(start+(i+.5)*step)
        for j in range(4):
            z=j*RISE
            if not j:
                if i in (1,8):
                    v.bay('base',u,.294+delta,z,step,4.,2.968,3.011,.095,4,.26,
                          gl='glass',thick=1.442,openable=False)
                    q.box('stone',u,.041+delta,.046,3.284,.752,.092)
                    for k in (-1,1):
                        q.rod('metal',(u+.107*k,.221+delta,.829),(u+.107*k,.221+delta,1.58),.023)
                        for h in (.929,1.45):
                            q.rod('metal',(u+.107*k,.221+delta,h),(u+.107*k,.417+delta,h),.019)
                else:
                    v.bay('base',u,.294+delta,z,step,4.,3.024,1.861,.923,4,.295,thick=1.442)
                continue
            v.bay('ivory',u,.68+delta,z,step,4.,2.944,1.976,.946,3,.314,thick=1.043)
            v.box('大堂 · 红棕',u,.652+delta,z+.536,3.211,.061,.774)
            w.box('cap',u,.226+delta,z+.144,3.689,1.019,.118)
            if not north and (i+j)%6!=0:plant.place(q,u+t*.65,.608+delta,z+.197)
            if north and i in (1,4,8) and j%2:plant.place(q,u+t*.62,.611+delta,z+.204)
        # The upper red-brown panel is continuous across the slab on the last
        # two main storeys. A short appliance shelf projects from the white pier.
        x=u-t*.148
        low=(x,16.762,2.914,2.546); high=(x,21.079,2.914,1.818)
        v.infill('大堂 · 红棕',u,.687+delta,16.,step,8.1,[low,high],1.056)
        for win,z,ww,hh in (low,high):
            v.panes(win,.812+delta,z+hh*.5,ww,hh,3,.296,apron=False)
            v.box('大堂 · 红棕',win,.654+delta,z-.021,ww+.038,.181,.039)
        w.box('cap',u+t*1.365,.304+delta,20.157,.86,.889,.102)
        for level in (3.202,7.202,11.202,15.202,23.206):
            for d in (-.88,.88):
                w.box('cream',u+d,.407+delta,level+.216,1.489,.626,.337)
            w.box('wall',u,.196+delta,level+.181,.219,.907,.416)
            w.box('wall',u,.182+delta,level-.079,step-.282,.897,.136)
    for z in (4.,8.,12.,16.):
        w.box('wall',center,.295+delta,z-.126,step*bays,.98,.443)
    for i in (0,4,9):
        u=t*(start+i*step)
        q.pipe(u,-.431+delta,0.,24.193,depth=.172,spacing=4.)
    # Two separate lights at the end gable above the lower subsidiary halls.
    for j in range(6):
        z=4*j
        endwindows=[(t*(70.513+4.093*i),z+1.07,2.254,1.663) for i in range(2)]
        if (t>0)!=north:
            if j<2:endwindows=endwindows[:1]
            # The east hall returns across the last reveal. Raise only that sill
            # to clear its coping while retaining the same head on both windows.
            if j==2:
                u,z0,ww,hh=endwindows[-1]
                endwindows[-1]=(u,z0+.453,ww,hh-.453)
        w.infill('wall' if j else 'base',t*72.66,.014+delta,z,8.19,4.,endwindows,1.728)
        for u,z0,ww,hh in endwindows:
            v.panes(u,.162+delta,z0+hh*.5,ww,hh,3,.28,apron=False)
        if j:q.seam(t*72.66,delta,z,8.077)
    for u in (28.985,76.531):
        w.base('wall',t*u,.365+delta,.003,.401,1.621,24.441)
    w.base('wall',t*(start+76.75)/2,.282+delta,23.691,76.75-start,.99,.759)
    w.base('cap',t*(start+76.75)/2,.194+delta,24.446,76.75-start+.427,1.164,.102)
    q.roof_fence(t*(start+76.75)*.5,-.031+delta,24.546,76.75-start)
    if not north:
        w.box('wall',t*28.732,.612,12.286,.449,2.667,24.477)
        w.box('cap',t*28.732,.358,24.509,.486,1.864,.093)
        q.roof_fence(t*20.316,.211,24.516,16.572)
        # Short railing return where the projecting corner meets the stair wall.
        ret=Wall(q.g,*q.p(t*28.645,-.178,0)[:2],q.a+pi/2)
        ret.roof_fence(0,0,24.559,.835)
    else:q.roof_fence(t*25.054,.15,24.516,7.656)

def _terrace(w,v,q,t,north):
    span=64.75; count=12
    for i in range(count):
        u=t*(12+(i+.5)*(span/count))
        if north and i<2: continue
        v.bay('ivory',u,2.18,24.389,span/count,3.379,4.439,2.293,.546,6,.295,thick=.457)
    for j in range(14):
        u=t*(12+j*span/13)
        if north and j<2:continue
        w.base('wall',u,.561,24.48,.432,.529,3.652)
        w.base('wall',u,1.052,27.693,.361,2.539,.471)
    # Daylight slots at the leading edge of the eaves, visible from below.
    begin=21.286 if north else 11.965
    span=76.75-begin
    center=t*(begin+76.75)/2
    w.base('wall',center,.015,27.808,span,.443,.488)
    w.base('cap',center,.013,28.288,span,.471,.069)
    n=round(span/.967)
    for i in range(n):
        u=t*(begin+(i+.5)*span/n)
        w.base('wall',u,.741,27.979,.164,1.399,.281)
    q.roof_fence(center,1.281,28.409,span-.056)

def wing(root,s):
    wingname='东' if s>0 else '西'
    col=collection(wingname+'翼 · 窗廊与梯塔',root)
    plant=Plant(col,wingname+'翼')
    mass,pier,window,equip,top,back=(Geo() for _ in range(6))
    xlo,xhi=AX,76.75; xc=s*(xlo+xhi)/2
    mass.base('wall',xc-s*.167,YC,.0,xhi-xlo-.334,Y1-Y0-2.38,24.38)
    for north in [False,True]:
        y=Y1 if north else Y0
        a=pi if north else 0
        t=s*(-1 if north else 1)
        w=Wall(pier,0,y,a); v=Wall(window,0,y,a); q=Wall(equip,0,y,a)
        _slit_glass(w,v,q,t,north)
        if north:_lift(w,v,q,s,t,top,back)
        _outer_bays(w,v,q,t,north,plant)
        _terrace(w,v,q,t,north)
    # Windows stay clear of the lower halls.
    w=Wall(back,s*76.75,YC,s*pi/2)
    openings=[(i*6.93,j*4+1.13,3.32,1.54) for j in range(3,6) for i in (-1,1)]
    w.infill('wall',0,-.055,.0,Y1-Y0,24.429,openings,.408)
    for j in range(1,6):w.seam(0,-.052,j*4,Y1-Y0)
    for u,z0,ww,hh in openings:w.panes(u,.077,z0+.5*hh,ww,hh,4,.3)
    w.base('ivory',0,.098,24.377,Y1-Y0-2.298,.337,3.621)
    w.roof_fence(.0,.066,28.414,Y1-Y0-2.457)
    mass.base('ivory',s*44.26,YC,24.36,64.8,Y1-Y0-5.22,3.41)
    top.base('cap',s*44.28,YC,24.286,64.86,Y1-Y0+.23,.226)
    flatroof(top,s*44.29,YC,UPPER,64.91,Y1-Y0-2.232,.218,'roof','wall',False)
    # The ortho image shows a long axial line and a smaller central field bounded by
    # wider roofing seams, with localized vent groups at both outer ends.
    for j in range(16):
        x=s*(22.55+3.22*j)
        top.base('seam',x,YC,28.162,.041,20.995,.015)
    for y in [138.,143.85,155.46]:
        top.base('roofedge',s*44.42,y,28.151,63.45,.124,.057)
    for x in [29.22,70.]:
        top.base('roofedge',s*x,146.57,28.162,.105,20.684,.057)
    for x in (63.,64.5,71.6):
        ventcap(top,s*x,150.7,28.162,.93,.84)
    for i in range(7):
        roof_spigot(top,s*(23.07+i*7.498),156.176,28.162,.327)
    grouped(col,wingname+'翼',(xc,YC,0),[('结构与平台',mass),('外廊框格',pier),('窗套与幕墙',window),
              ('设备与栏杆',equip),('屋面及楼梯间',top),('山墙',back)])

def _hall_bays(v,span,lecture=False):
    # On the west hall the upper openings are shaded by a much deeper return.
    n=round(span/4.65)
    pitch=span/n
    for i in range(n):
        u=(i-(n-1)*.5)*pitch
        v.bay('ivory',u,.116,0,pitch,4.1,pitch-.85,2.557,.831,4,.294,thick=.869 if lecture else .285)
        if lecture:
            opening=pitch-1.089
            v.bay('wall',u,.543,4.1,pitch,4.1,opening,2.826,.91,4,.274,
                  thick=.429,gl='wg_pale',slider=False)
            v.base('stone',u,.434,4.35,opening,.277,.627)
            v.base('cap',u,.339,4.933,opening+.143,.714,.094)
            for d in (-1,1):
                v.base('wall',u+d*(pitch-.612)/2,.276,4.117,.508,.823,3.898)
            v.base('drip',u,.277,7.834,opening,.503,.094)
        else:v.bay('ivory',u,.116,4.1,pitch,4.1,pitch-.85,2.85,.83,4,.29)
    for i in range(n+1):
        v.base('wall',(i-n/2)*pitch,.088,0,.43,.49,8.75)
    v.base('wall',0,.022,3.74,span,.37,.69)
    v.base('cap',0,-.097,4.389,span,.395,.072)
    v.base('wall',0,-.075,8.0,span+.17,.68,.87)
    v.base('drip',0,-.281,7.97,span+.16,.141,.044)
    v.pipe(-span*.5+pitch,-.252,0,8.71,depth=.132,spacing=4.1)

def hall(root,s):
    nm='东附楼' if s>0 else '西附楼 · 学术报告厅'
    col=collection(nm+' · 低跨',root)
    g,w,r=Geo(),Geo(),Geo()
    # Different projections in plan. On the east side only the two short ends
    # continue around the taller block. No low window or roof runs through it.
    lo=76.78 if s<0 else 74.13
    hi=104.0 if s<0 else 100.25
    inner=76.795
    width=hi-inner; x=s*(hi+inner)*.5
    south=129.34 if s<0 else 132.66
    north=159.08 if s<0 else 161.6
    y=(south+north)*.5; d=north-south
    front=.932 if s<0 else .337
    g.base('wall',x-s*.169,y+(front-.337)/2,0,width-.335,d-front-.337,8.79)
    _hall_bays(Wall(w,x,south),width,s<0)
    _hall_bays(Wall(w,x,north,pi),width)
    _hall_bays(Wall(w,s*hi,y,s*pi/2),d)
    if s<0:
        v=Wall(w,-lo,y,pi/2)
        v.base('wall',0,.163,.006,d,.454,8.745)
        v.base('base',0,.017,.0,d,.331,1.362)
        v.base('stone',0,-.112,.008,d,.123,.114)
        for j,ch in enumerate('学术报告厅'):
            z=7.683-1.24*j
            ob=v.tag(col,ch,-d/2+2.746,-.177,z,1.003,1.02,'brasschar',.114,'kai','报告厅 · '+ch)
            tie_letters(v,ob,-d/2+2.746,-.177,z,-.063,.114)
    else:
        # Two masonry returns. The roof is stepped at the north and south
        # flanks of the taller wing, with matching metal counterflashings.
        strip=inner-lo
        u=(lo+inner)/2
        for side,y0,stop in ((-1,south,Y0-.427),(1,north,Y1+.18)):
            yc=(stop+y0)/2
            length=abs(stop-y0)
            g.base('wall',u,yc,0,strip,length,8.787)
            g.base('base',u,yc,.0,strip+.019,length+.013,1.359)
            r.base('grey',u-.054,yc,8.56,strip+.204,length+.31,.283)
            r.base('roof',u,yc,8.843,strip+.032,length+.182,.042)
            r.base('wall',u-.046,y0,8.839,strip+.164,.212,.419)
            r.base('cap',u-.061,y0,9.255,strip+.208,.309,.078)
            r.base('wall',lo,yc,8.834,.201,length,.42)
            r.base('cap',lo,yc,9.255,.302,length-.312,.077)
            r.base(FLASH,u,stop-side*.041,8.873,strip,.147,.184)
            w.base('wall',u,y0+side*.065,7.976,strip+.011,.684,.863)
            w.base('wall',lo,yc,7.976,.57,length+.36,.865)
    flatroof(r,x,y,8.84,width+.26,d+.22,.42,'roof',seams=False)
    n=round(width/2.972)
    for i in range(1,n):
        xx=x+(i/n-.5)*width
        r.box('roofedge',xx,y,8.902,.095,d-.54,.042)
        r.box(FLASH,xx,y,8.932,.029,d-.54,.023)
    for side in (-1,1):
        r.box('drip',x,y+side*(d/2-.311),8.888,width-.32,.191,.016)
        for i in (-1,1):
            u=x+i*(width/2-.756)
            r.box('steel',u,y+side*(d/2-.312),8.901,.431,.195,.018)
            for j in range(6):
                r.box('trim',u+(j-2.5)*.067,y+side*(d/2-.312),8.911,.018,.19,.019)
    if s<0:
        for dy,angle in [(south+.073,0),(north-.073,pi)]:
            Wall(r,x,dy,angle).roof_fence(0,0,9.317,width-.153)
        for a in [-1,1]:
            Wall(r,x+a*(width/2-.05),y,a*pi/2).roof_fence(0,0,9.318,d-.287)
    grouped(col,nm,(s*(lo+hi)/2,y,0),[('场馆',g),('侧窗',w),('屋面',r)])

def build():
    finishes()
    for k,co in [('樱花红石材','D2B9AB'),('柱缝','A98F7E'),('红棕','945D4B'),
                 ('灯罩','B0B7B7'),('亮灰','ACAEA9'),('照片底','DADEC8'),('影像蓝','7899AB'),
                 ('浅蓝','A9C5C8'),('杏黄','D7C383')]:mat('大堂 · '+k,co,.45 if k=='樱花红石材' else .62,0,.55 if k=='樱花红石材' else .14)
    root=collection('04 · 综合办公楼')
    center(root)
    for s in (-1,1):
        wing(root,s);hall(root,s)
