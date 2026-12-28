"""Academic quadrangles. Four individually built mirror-related teaching blocks."""
from construction import grouped, ventcap, ornament
from dc import *
from faculty_facade import Wall, finishes, flatroof, tie_letters
from faculty_services import Plant, roof_spigot

STEP=3.90
EAVE=STEP*6
TOWER_TOP=29.065

def _floor_end(w,s,l0,l1,z,back):
    """Balcony edge with a dark bed, metal cap, bottom drip and a return at the pier."""
    middle=s*(l0+l1)*.5
    span=l1-l0
    h=.935 if back else 1.018
    w.base('terra',middle,.179,z-.137,span,.224,h+.137)
    w.base('steel',middle,.159,z+h-.012,span,.257,.031)
    w.base('cap',middle,.154,z+h+.018,span,.282,.063)
    w.base('trim',middle,.015,z+h+.047,span,.018,.044)
    w.base('drip',middle,.071,z-.171,span,.049,.035)
    if back:
        w.base('wall',middle,.119,z-.346,span,.39,.185)
        w.base('seam',middle,-.077,z-.323,span,.012,.022)
    for ht in (h+.138,h+.294):
        w.rod('clearrail',(s*l0,.133,z+ht),(s*l1,.133,z+ht),.027,10)
    n=max(1,round(span/1.22))
    for k in range(n+1):
        u=s*(l0+span*k/n)
        w.base('metal',u,.129,z+h+.074,.03,.04,.225)
        w.box('clearrail',u,.129,z+h+.087,.081,.084,.018)

def _classroom(w,u,step,z,d,j,short=False):
    # The white front of the plaster and the door hardware have separate depths.
    floor=z+(.144 if not j else .017)
    if short:
        w.bay('ivory',u,3.058,z,step,STEP,step-.89,1.715,1.119,4,.301)
        return
    dx=u-1.599*d; win=u+.577*d
    holes=[(dx,floor,1.104,2.46),(win,z+1.083,2.715,1.877),
           (dx,floor+2.503,1.092,.424)]
    w.infill('wall',u,3.058,z,step,STEP,holes,.26)
    w.door(dx,3.153,floor,1.095,2.46)
    w.box('stone',dx,3.069,floor-.012,1.139,.231,.026)
    w.panes(win,3.18,z+2.0215,2.715,1.877,3,.283)
    w.panes(dx,3.176,floor+2.715,1.092,.424,2,0,gl='glass3',apron=False)
    # No invented classroom numbers.
    w.box('trim',dx,3.038,floor+3.08,.514,.054,.196)
    w.box('signblue',dx,3.008,floor+3.08,.474,.017,.167)
    for i in (-1,1):w.rod('metal',(dx+.206*i,3.006,floor+3.08),(dx+.206*i,2.993,floor+3.08),.008,6)

def _ceiling(w,u,z):
    w.box('alum',u,1.55,z+3.624,1.18,.28,.105)
    for side in (-1,1):
        w.rod('light',(u-.54,1.55+side*.062,z+3.557),(u+.54,1.55+side*.062,z+3.557),.024,10)
        w.box('white',u+side*.549,1.55,z+3.568,.054,.221,.071)
    for v in (.624,1.557,2.489):
        w.box('trim',u-1.903,v,z+3.66,.031,.103,.111)
    w.box('trim',u-1.903,1.711,z+3.616,.028,2.23,.027)
    w.box('trim',u-1.005,1.55,z+3.632,1.813,.029,.034)

def gallery(col,s,back,nm,plant):
    y=86.87 if back else 36.52
    end=100.22 if back else 50.15
    l=21.5 if back else 27.66
    r=101.92; x=s*(l+r)/2
    left=37.15 if back else 37.51
    right=76.47
    span=right-left
    n=8; step=span/n
    core,front,bays,det,roof,wall,ends,utilities=(Geo() for _ in range(8))
    core.base('ivory',x+s*1.83,(y+3.22+end-.74)/2,0,r-l-3.66,end-.74-y-3.22,EAVE)
    ret=91.32 if back else 42.68
    core.base('ivory',s*(l+1.83),(ret+end-.74)/2,0,3.66,end-.74-ret,EAVE)
    core.base('grey',s*(left+right)/2,y+1.8,.0,span,4.2,.128)
    f=Wall(front,0,y); m=Wall(bays,0,y); q=Wall(det,0,y)
    for i in range(n+1):
        u=s*(left+i*step)
        f.base('wall',u,.18,.01,.397,.53,EAVE+.61)
        f.base('grey',u,.15,0,.428,.565,.306)
        f.base('stone',u,.155,.003,.461,.586,.051)
        f.base('cap',u,.154,.296,.447,.579,.041)
        if i in (2,6):
            q.pipe(u+s*.251,.409,0,EAVE-.08,depth=.142)
            for j in range(6):
                for dz in (.95,2.991):
                    q.box('trim',u+s*.208,.465,j*STEP+dz,.156,.126,.038)
    for j in range(6):
        z=j*STEP
        sf=z+(.127 if j==0 else 0)
        q.base('外廊 · 灰白地砖',s*(left+right)/2,1.657,sf-.004,span,2.863,.021)
        q.base('stone',s*(left+right)/2,.431,sf+.011,span,.192,.008)
        q.base('steel',s*(left+right)/2,.543,sf+.012,span,.018,.008)
        q.base('drip',s*(left+right)/2,3.045,sf+.012,span,.041,.144)
        if j:
            q.base('drip',s*(left+right)/2,.299,sf+.014,span,.029,.117)
            f.base('wall',s*(left+right)/2,1.73,z-.191,span,3.53,.191)
            _floor_end(f,s,left,right,z,back)
        for i in range(n):
            u=s*(left+step*(i+.5))
            _classroom(m,u,step,z,s*(1 if not i%2 else -1),j)
            _ceiling(q,u,z)
            q.box('grey',u-s*step*.5,1.75,z+STEP-.282,.315,3.04,.315)
        # Conduit under the main beam with junctions and suspension clips.
        q.box('grey',s*(left+right)/2,2.8,z+STEP-.326,span,.081,.116)
        q.box('darkbid',s*(left+right)/2,2.718,z+STEP-.268,span,.053,.046)
        for k in range(n*2):
            q.box('trim',s*(left+(k+.5)*step/2),2.775,z+STEP-.278,.035,.194,.083)
        if j==0:
            q.box('drip',s*(left+right)/2,2.995,.153,span,.1,.24)
            q.base('stone',s*(left+right)/2,-.197,.002,span,.315,.123)
            for k in range(1,2*n):
                q.base('seam',s*(left+k*step/2),-.197,.122,.009,.312,.005)
    # The gallery is visible above the five-storey service block in the aerials.
    # Lower floors return into the setback; they have no extra, blind facade.
    ext=95.1; extra=ext-right
    f.base('ivory',s*(right+ext)*.5,1.611,0,extra,3.251,19.47)
    f.base('wall',s*(right+ext)*.5,1.637,19.325,extra,3.43,.181)
    f.base('外廊 · 灰白地砖',s*(right+ext)*.5,1.661,19.504,extra,2.89,.015)
    _floor_end(f,s,right,ext,19.5,back)
    for i in range(4):
        u=s*(right+extra*(i+.5)/4)
        _classroom(m,u,extra/4,19.5,1,5,True)
        _ceiling(q,u,19.5)
        f.base('wall',s*(right+extra*(i+1)/4),.184,19.35,.387,.52,4.29)
    parapet=1.853 if back else 1.761
    f.base('wall',s*(left+ext)*.5,.132,EAVE-.344,ext-left,.471,parapet+.398)
    f.base('ivory',s*(left+ext)*.5,.07,EAVE-.369,ext-left,.419,.063)
    f.base('drip',s*(left+ext)*.5,.013,EAVE-.391,ext-left,.039,.028)
    # North-facing bays. Top clerestories step up, fifth floor has a fixed low light.
    nwall=Wall(wall,0,end,pi); crow=Wall(utilities,0,end,pi)
    b1=l+.1; b2=r-.1; nn=16 if back else 15; ww=(b2-b1)/nn
    for i in range(nn+1):
        u=-s*(b1+i*ww)
        nwall.base('wall',u,.182,0,.369,.584,EAVE+.28)
    for j in range(6):
        z=j*STEP
        for i in range(nn):
            # The southern wing touches the low annex. No trapped external units or
            # glazed wall at the contact. Retain the full openings above the roof.
            u=-s*(b1+(i+.5)*ww)
            if not back and j<3 and abs(u)>86.79:
                nwall.base('ivory',u,.496,z,ww,.385,STEP)
                continue
            if j==5:
                nwall.bay('wall',u,.339,z,ww,STEP,ww-1.13,1.694,1.201,4,.314,thick=.421)
            elif j==4:
                nwall.bay('ivory',u,.339,z,ww,STEP,ww-.976,2.706,.734,4,.218,low=.189,thick=.421)
            else:
                nwall.bay('base' if j==0 else 'ivory',u,.339,z,ww,STEP,ww-.994,2.045,.914,4,.318,thick=.421)
            if j in (1,2,3,5):
                for k in (-1,1):
                    nwall.box('cream',u+k*(ww-.354)*.25,.216,z+3.343,(ww-.681)*.5,.25,.36)
                nwall.box('wall',u,.153,z+3.107,ww-.277,.427,.117)
                nwall.box('wall',u,.139,z+3.356,.159,.466,.436)
            if 0<j<5:
                nwall.box('red',u,.318,z+(.424 if j==4 else .482),ww-.905,.067,.522 if j==4 else .666)
                nwall.box('cap',u,.21,z+.115,ww-.292,.927,.101)
                # The courtyard close-up shows paired small and taller twin fans.
                # Keep the abutting part of the south row clear up to the annex roof.
                if not back and j==3 and abs(u)>86.79:continue
                if j==4:
                    pair=(i%3!=1)
                    for sign in ((-1,1) if pair else (1,)):
                        plant.place(crow,u+sign*.701,.271,z+.153,not pair)
                    t=u+1.33
                    crow.wire('steel',[(t,.279,z+.202),(t+.16,.06,z+.277),(t+.221,-.027,z+.537),
                             (t+.178,.127,z+.693),(t+.043,.345,z+.755)],.023,7)
                elif (i+3*j)%7!=1:
                    plant.place(crow,u+s*.721,.275,z+.154,(2*i+j)%5==3)
                    if (i*3+2*j)%5 in (1,2):plant.place(crow,u-s*.736,.273,z+.153)
        if j!=4:
            nwall.box('wall',-x,.153,z+STEP-.092,b2-b1,.481,.326)
    for i in (2,6,10,13):
        anchor=-s*(b1+i*ww+.284)
        z0=12.453 if not back and abs(anchor)>86.79 else 0
        crow.pipe(anchor,.031,z0,EAVE-z0,depth=.314)
    for i in (1,4,9,12):
        u=-s*(b1+i*ww-.307)
        crow.wire('steel',[(u-.341,.426,EAVE+.464),(u-.291,-.119,EAVE+.488),
            (u-.142,-.197,EAVE+.241),(u,-.196,19.90),(u+.035,-.148,16.946),
            (u-.054,.068,16.336),(u-.265,.23,16.137)],.022,7)
        for z in (17.,19.1,21.7,23.181):
            offset=.082 if z>21. else .0
            crow.box('trim',u-offset,.064,z,.197,.551,.04)
    # The inner gable facing the axis is plain beyond the open stair flight.
    for a,u,inner in [(s*pi/2,s*r,False),(-s*pi/2,s*l,True)]:
        start=ret if inner else y+11.105
        if start>=end:continue
        v=Wall(ends,u,(start+end)/2,a)
        v.base('wall',0,.062,0,end-start,.323,EAVE+.69)
        v.base('base',0,-.128,0,end-start,.069,3.493)
        for j in range(1,7): v.seam(0,-.104,j*STEP,end-start)
    flatroof(roof,x,(y+end)/2,EAVE+.064,r-l+.22,end-y+.067,parapet)
    for f0 in (.17,.72):
        ventcap(roof,s*(l+(r-l)*f0),end-1.35,EAVE+.1,.76,.67)
    for k in range(11):
        px=s*(l+3.1+k*(r-l-6.2)/10)
        roof.box('trim',px,end-.15,EAVE+parapet+.272,.035,.035,.46)
        roof.box('metal',px,end-.15,EAVE+parapet+.147,.156,.124,.024)
    roof.box('trim',x,end-.15,EAVE+parapet+.485,r-l-6.2,.031,.041)
    for i in range(2,nn-1,2):
        roof_spigot(roof,s*(b1+i*ww),end-.89,EAVE+.104,.398+.049*(i%3))
    roof.base('roofedge',x,y+4.071,EAVE+.106,r-l-.66,.168,.073)
    for i in (2,6,10,13):
        px=s*(b1+i*ww)
        roof.base('vent',px,end-.484,EAVE+.123,.343,.315,.024)
        for j in range(6):
            roof.base('trim',px+(j-2.5)*.05,end-.484,EAVE+.145,.016,.316,.014)
    grouped(col,nm,(x,(y+end)/2,0),[('主体',core),('南向外廊 · 梁板与红栏板',front),
                ('教室门窗',bays),('灯具管线',det),('背面格窗',wall),('端墙',ends),
                ('外墙明管与线缆',utilities),('屋面与女儿墙',roof)])

def stair(col,s,back,nm,num,plant):
    # Two different end types. The inner landing of the rear row starts behind the
    # short two-bay wing, with a tall fixed light at ground level.
    y=79.55 if back else 32.76
    l=21.58 if back else 27.51
    g,c,frames,rails,fin,lettering=(Geo() for _ in range(6))
    face=Wall(g,0,y)
    f=Wall(frames,0,y)
    side=Wall(c,s*l,y,-s*pi/2)
    q=Wall(rails,s*l,y,-s*pi/2)
    width=10.28 if back else 10.07
    r=l+width; x=s*(l+width/2)
    if not back:
        # Single lower opening at each of three landings and two high stair windows.
        # Double seams pass under the letters, not across their strokes.
        face.base('wall',x,3.031,0,width,5.338,TOWER_TOP-.224)
        face.base('base',x,.152,0,width,.397,3.547)
        face.base('stone',x,.132,.003,width,.449,.123)
        center=s*(l+8.047)
        holes=[(center,STEP*j+2.498,1.294,.812) for j in range(1,4)]
        holes.extend((center,STEP*j+.487,1.286,2.923) for j in (4,5))
        face.infill('wall',x,0,3.547,width,25.298,holes,.389)
        for u0,z0,ww,h in holes:
            f.panes(u0,.142,z0+h*.5,ww,h,2 if h<1. else 1,0,gl='wg_shadow',
                    rows=3 if h>1 else 1,openable=False)
        for j in range(1,7):
            f.seam(s*(l+5.766),-.006,j*STEP+.094,8.516)
        # 4 lights per 3.9 m floor and wrap-around clerestory at roof level.
        height=26.472
        f.narrow_glass(s*(l+.679),-.069,.077,1.524,height,1,27,True,
                       halves=(3,7,11,15,19,23),flip=s)
        f.narrow_glass(s*(l+4.634),-.07,26.549,9.444,1.729,8,2,True)
        q.narrow_glass(-s*.685,-.068,.077,1.524,height,1,27,False)
        q.narrow_glass(-s*2.327,-.069,26.549,4.81,1.729,5,2,False)
        face.base('alum',s*(l-.079),-.073,.044,.123,.131,28.289)
        face.base('cap',s*(l-.077),-.066,.012,.162,.164,.163)
        face.base('wall',x,2.831,28.475,width+.047,5.8,.406)
        words=['公正','法治','爱国','敬业','诚信','友善'] if s<0 else ['富强','民主','文明','和谐','自由','平等']
        studs=Wall(lettering,0,y)
        for i,word in enumerate(words):
            for j,ch in enumerate(word):
                u0=s*(l+4.855)+(j-.5)*2.254
                z0=25.324-i*STEP
                ob=f.tag(col,ch,u0,-.111,z0,1.742,1.273,'brasschar',.111,name=nm+' · '+ch)
                tie_letters(studs,ob,u0,-.111,z0,0,.111)
        tag_u=3.644
        open_start=5.687;open_end=9.93
        # Hollow rooftop cage visible through the back of the stair projection.
        for d in [l+.19,r-.19]:
            g.base('wall',s*d,y+9.929,0,.373,.36,28.955)
            g.base('wall',s*d,y+7.87,28.599,.397,4.51,.443)
            g.base('cap',s*d,y+7.86,29.042,.468,4.501,.056)
        g.base('wall',x,y+9.929,28.567,width,.367,.49)
        g.base('cap',x,y+9.929,29.056,width+.03,.435,.051)
        g.base('wall',x,y+7.82,23.393,width,4.44,1.878)
        flatroof(fin,x,y+2.86,28.875,width,5.7,.16,seams=False)
        # The rear wall is visible through the open crown.
        access=Wall(fin,x,y+5.707,pi)
        access.door(-s*2.776,-.039,25.336,1.006,2.22)
        access.box('cap',-s*2.776,-.131,25.299,1.42,.587,.11)
        access.panes(s*1.941,-.042,27.37,3.873,.941,4,0,gl='wg_teal',openable=False)
        side.base('base',-s*(open_start/2+.70),-.022,0,open_start-1.40,.054,3.544)
        face_plane=0
    else:
        open_start=7.575;open_end=11.775
        face.base('wall',x,4.136,0,width,6.883,EAVE+1.44)
        for i in range(3):
            u=s*(l+i*width*.5)
            face.base('wall',u,.286,0,.53,.852,EAVE+1.336)
        for j in range(6):
            z=j*STEP
            for i in range(2):
                u=s*(l+width*(i+.5)/2)
                f.bay('base' if not j else 'wall',u,.327,z,width/2-.021,STEP,3.933,
                      2.048 if j else 2.263,.972 if j else .896,4,.316,thick=.405)
                if j:
                    f.box('red',u,.261,z+.556,4.035,.144,.777)
                    f.box('cap',u,.164,z+.934,4.143,.267,.074)
                    f.box('cap',u,.018,z+.102,4.566,.642,.141)
                    for st in (-1,1): f.box('cream',u+st*1.118,.245,z+3.379,2.005,.292,.312)
                    f.box('wall',u,.141,z+3.395,.209,.608,.384)
                    f.box('wall',u,.092,z+3.144,4.677,.491,.122)
                    # Tall outer units on the end bay, a handful of singles beside them.
                    if i==0 or (j in ((2,4) if s>0 else (3,5))):
                        plant.place(f,u+s*.883,.177,z+.171,i==0)
            face.box('wall',x,.143,z+STEP-.059,width+.242,.62,.387)
        face.base('wall',x,.217,EAVE-.172,width+.389,.898,1.909)
        face.base('wall',s*(r+2.628),3.543,0,5.517,7.136,28.939)
        f.narrow_glass(s*(r+4.609),-.097,.09,1.362,27.00,1,27,True,
                       halves=(3,7,11,15,19,23),flip=-s)
        f.narrow_glass(s*(r+2.565),-.097,27.09,4.873,1.149,4,1,True)
        for j in range(1,7): f.seam(s*(r+1.86),-.042,j*STEP,3.544)
        f.pipe(s*(r+.239),-.212,0,24.441,depth=.186)
        flatroof(fin,s*(r+2.628),y+3.54,28.939,5.517,7.137,.184,seams=False)
        flatroof(fin,x,y+3.828,EAVE+1.715,width,7.61,.19,seams=False)
        side.base('wall',-s*open_start*.5,.063,0,open_start,.401,25.1)
        side.base('base',-s*open_start*.5,-.131,0,open_start,.095,3.612)
        tag_u=4.017
        g.base('wall',s*(l+.209),y+open_end,0,.573,.68,25.146)
        g.base('wall',x,y+9.636,23.238,width,4.28,1.927)
        face_plane=-.139
    # Reveal in the end wall. The landing cap follows the red panel, and the return
    # has two continuous seams at the slab, just as on the courtyard photographs.
    for j in range(1,7):
        side.seam(-s*(open_start*.5),face_plane-.004,j*STEP+.094,open_start)
    d=open_end-open_start
    u=-s*(open_end+open_start)/2
    for i in range(6):
        z=i*STEP
        if i:
            side.base('wall',u,width/2,z-.17,d,width,.211)
            side.base('外廊 · 灰白地砖',u,1.806,z+.041,d,3.202,.019)
            side.base('terra',u,.121,z-.137,d,.23,1.122)
            side.base('cap',u,.106,z+.983,d,.282,.067)
            side.base('drip',u,.04,z-.155,d,.059,.022)
            for z0 in (1.129,1.281):
                q.rod('clearrail',(u-d/2,.086,z+z0),(u+d/2,.086,z+z0),.024,8)
            for j in range(5):q.base('metal',u+d*(j/4-.5),.086,z+1.001,.041,.039,.277)
        elif back:
            side.bay('base',u,-.134,.0,d,STEP,3.101,2.941,.629,4,.249,gl='wg_petrol',low=.215)
        else:
            side.base('stone',u,1.879,.002,d,4.182,.124)
            side.base('cap',u,-.164,.121,d,.187,.019)
        q.box('light',u,1.7,z+STEP-.197,1.29,.34,.051)
        side.box('ivory',u,3.562,z+1.949,d,.272,3.898)
        q.door(u,3.392,z+(.134 if not i else .057),1.08,2.31)
    studs=Wall(lettering,s*l,y,-s*pi/2)
    ytag=face_plane-.094
    for i,ch in enumerate(nm):
        z0=21.853-i*STEP
        ob=side.tag(col,ch,-s*tag_u,ytag,z0,1.759,1.849,'brasschar',.096,name=nm+' · 楼名 '+ch)
        tie_letters(studs,ob,-s*tag_u,ytag,z0,face_plane,.096)
    ornament(col,side,num,-s*tag_u,face_plane-.026,10.276,.709)
    grouped(col,nm,(x,y,0),[('中轴端塔',g),('楼梯平台',c),('转角玻璃与框窗',frames),
                            ('楼梯栏杆',rails),('塔冠',fin),('楼名与题字背栓',lettering)])

def _outer_tower(stairs,top,s,ymain):
    # At the outer end the sky strip wraps the curved shoulder. The stair behind
    # the screen is mostly hidden in the axial view; model the radius in plan.
    lo=95.088; hi=102.15; start=ymain-.164; end=ymain+11.141
    radius=1.053
    def arc(r,t):
        return (s*(hi-radius+r*cos(t)),start+radius+r*sin(t))
    def outline(offset):
        return [(s*(lo-offset),start-offset)]+[arc(radius+offset,-pi/2+i*pi/24) for i in range(13)]+[
                (s*(hi+offset),end+offset),(s*(lo-offset),end+offset)]
    stairs.slab('wall',outline(0),-.006,27.284)
    top.slab('wall',outline(.037),27.251,.189)
    top.slab('cap',outline(.085),27.437,.069)
    top.slab('roof',outline(-.176),27.504,.027)
    for i in range(8):
        a=-pi/2+i*pi/16; b=a+pi/16
        stairs.slab('wg_green',[arc(radius-.015,a),arc(radius+.055,a),
                         arc(radius+.055,b),arc(radius-.015,b)],25.127,1.299)
        if i%2==0:stairs.cyl('alum',*arc(radius+.046,a),25.758,.028,1.34,8)
        for h in (25.069,26.426):
            stairs.slab('alum',[arc(radius-.012,a),arc(radius+.081,a),
                        arc(radius+.081,b),arc(radius-.012,b)],h,.058)
    ow=Wall(stairs,s*hi,start,s*pi/2)
    ow.narrow_glass(s*(radius+.718),-.053,.15,1.426,24.943,1,25,True,
                    halves=(3,7,11,15,19,23),flip=s)
    ow.narrow_glass(s*(radius+2.485),-.054,25.093,4.966,1.333,4,1,True)
    for j in range(1,7):
        ow.seam(s*6.864,-.012,STEP*j,8.697)
    ow.pipe(s*9.631,-.135,0,26.728,depth=.146)
    ow.base('base',s*6.865,-.023,0,8.725,.068,3.49)
    for j in range(6):
        for i in range(2):
            ow.panes(s*(6.596+1.741*i),-.074,2.066+j*STEP,1.143,1.295,2,.29,openable=False)
    ow2=Wall(stairs,0,start)
    ow2.narrow_glass(s*(hi-radius-.727),-.051,20.778,1.447,4.310,1,4,True)
    ow2.narrow_glass(s*(hi-radius-2.51),-.052,25.093,5.021,1.333,4,1,True)
    ow2.seam(s*(lo+2.171),-.01,23.397,4.28)
    top.base('cap',s*96.132,ymain+9.121,27.529,.81,.736,.082)
    roof_spigot(top,s*96.132,ymain+9.121,27.603,.241)

def services(col,s,back,nm):
    # South-projecting screened wing. The facing band at v = -.331 is the
    # southernmost surface of the rear block and keeps the open passage clear.
    y=79.2 if back else 29.27
    ymain=86.87 if back else 36.52
    left=76.337;right=99.54
    w=right-left;d=ymain-y;xx=s*(left+right)/2
    g,screen,recess,top,stairs=(Geo() for _ in range(5))
    h=20.756 if back else 21.033
    g.base('wall',xx,y+d/2+.423,0,w,d-.462,h)
    wq=Wall(screen,0,y)
    v=Wall(recess,0,y)
    uv=s*(left+2.06)
    wq.base('wall',uv,.347,3.578,4.128,.844,h-3.577)
    for j in range(4):
        z=(j+1)*STEP
        v.seam(uv,-.086,z,4.136)
    a=left+4.21;b=right-.14
    pitch=(b-a)/10
    for i in range(11):
        u=s*(a+(b-a)*i/10)
        wq.base('wall',u,.398,3.5,.429,1.171,h-3.43)
        if i==10:continue
        for j in range(4):
            mid=u+s*pitch/2
            z=5.734+STEP*j
            v.panes(mid,.572,z,pitch-.377,2.836,1,.27,gl='wg_shadow',apron=False,slider=False)
            # Paired, deep white side returns and a sloped sill inside each slot.
            for k in (-1,1):
                wq.box('ivory',mid+k*(pitch-.463)/2,.199,z,.069,.743,2.986)
            v.sill(mid,.173,z-1.45,pitch-.434)
    for j in range(5):
        wq.box('wall',s*(a+b)/2,.338,3.787+j*STEP,b-a+.13,1.107,.742)
        wq.box('drip',s*(a+b)/2,.13,3.403+j*STEP,b-a+.122,.054,.031)
    wq.base('wall',xx,.013,h-1.566,w+.063,.688,1.676)
    wq.base('cap',xx,-.248,h-1.595,w+.027,.132,.051)
    holes=[(s*(left+5.657+2.981*i),.802,2.521,2.111) for i in range(6)]
    v.infill('base',xx,-.044,0,w,3.578,holes,.726)
    for u,z0,ww,hh in holes:
        v.panes(u,.123,z0+hh*.5,ww,hh,3,.321,low=.185)
    for i in range(7):
        wq.base('base',s*(left+4.167+2.981*i),-.054,0,.326,.323,3.572)
    wq.base('stone',xx,-.056,.006,w,.081,.148)
    for s2 in (-1,1):
        px=xx+s2*w*.5
        side=Wall(screen,px,y+d*.5,s2*pi/2)
        side.base('base',0,.032,0,d,.179,3.561)
        side.base('wall',0,.021,3.557,d,.19,h-3.557)
        side.base('cap',0,-.047,3.536,d,.101,.054)
        for j in range(1,5):side.seam(0,-.085,j*STEP,d-.06)
        if s2==-s: side.pipe(-s2*(d/2-.177),-.164,0,h-.078,depth=.128)
    flatroof(top,xx,y+d/2,h,w+.04,d+.23,.353)
    for i in range(3):ventcap(top,s*(left+.86+i*7.06),y+d-.78,h+.036)
    _outer_tower(stairs,top,s,ymain)
    grouped(col,nm,(xx,y+d*.5,0),[('南端附体',g),('竖向格栅',screen),('格栅内窗',recess),
            ('外端梯塔',stairs),('附楼屋面',top)])

def courtyard_annex(col,s):
    # The low wing abuts the south block. There is daylight at its north end.
    # Keep the paving open to the outside. No overhead link to the rear school.
    x=s*94.4; y=61.955; w=15.4; d=24.25
    g,b,r=Geo(),Geo(),Geo()
    g.base('wall',x,y-.132,0,w-.49,d-.264,11.76)
    for direction in (-1,1):
        v=Wall(b,x+direction*w*.5,y,direction*pi/2)
        for j in range(3):
            for i in range(5):
                v.bay('base' if j==0 else 'wall',(i-2)*d/5,.03,STEP*j,d/5,STEP,3.854,1.9,1.06,4)
            v.box('ivory',0,.039,STEP*(j+1)-.094,d,.326,.426)
        v.pipe(-d*.45,-.188,0,11.858)
    end=Wall(b,x,y+d/2,pi)
    for j,z in enumerate((2,5.88,9.78)):
        holes=[((i-1)*4.52,z-.945,3.2,1.89) for i in range(3)]
        end.infill('base' if not j else 'wall',0,-.223,j*STEP,w-.383,STEP,holes,.515)
        for u,z0,ww,hh in holes:end.panes(u,-.112,z,ww,hh,4,openable=False)
        end.box('ivory',0,-.113,STEP*(j+1)-.094,w,.353,.426)
    for k in (-1,1):
        end.base('wall',k*(w*.5-.208),-.118,.005,.445,.335,11.55)
    end.base('grey',0,-.246,.012,w-.74,.082,.249)
    flatroof(r,x,y,11.76,w,d,.612)
    parts=grouped(col,'教学配楼 · '+('东' if s==1 else '西'),(x,y,0),[('主体',g),('窗墙',b),('屋面',r)])
    parts[0]['北侧间隙']='外侧低配楼止于内院，北端与后排教学楼之间留空，未设短廊。'
    parts[0]['估读说明']='屋顶外形依据俯视与西侧航拍，层数、门窗和用途未由图纸证实。'

def canopies(col,s):
    g=Geo()
    x=88.035 if s==1 else -88.48
    y=23.51
    mat('折棚 · 浅灰防水面','DDDACA',.63,.02,.47)
    for i in range(7):
        u=x+(i-3)*3.8
        for j in (-1,1):
            v=y+5.17*j
            g.base('metal',u,v,0,.127,.122,3.829)
            g.base('concrete',u,v,.003,.231,.229,.095)
            g.base('trim',u,v,.097,.203,.205,.016)
            for dx in (-.079,.079):
                for dy in (-.08,.08):
                    g.cyl('metal',u+dx,v+dy,.119,.011,.023,6)
            g.rod('white',(u,v,2.94),(u,v-j*.91,3.704),.033)
        g.box('white',u,y,3.71,.144,11.49,.191)
        if i<6:
            for sign in (-1,1):
                t=u+1.9
                z1=3.941; z2=3.809
                v=t+sign*1.9
                p=[(t,y-5.671,z1),(v,y-5.671,z2),(v,y+5.671,z2),(t,y+5.671,z1)]
                if sign<0:p.reverse()
                lower=[(xp,yp,zp-.027) for xp,yp,zp in p]
                g.mesh('折棚 · 浅灰防水面',lower+p,
                       [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
                for j in (-1,1):
                    g.rod('alum',(t,y+j*5.67,z1-.022),(v,y+j*5.67,z2-.022),.033,8)
            g.box('ivory',t,y,3.957,.112,11.512,.082)
        g.box('drip',u,y,3.817,.077,11.406,.035)
    for j in range(7):
        g.box('cap',x,y+(j-3)*1.876,3.716,22.916,.109,.156)
    for s2 in (-1,1):
        g.box('roofedge',x,y+5.712*s2,3.783,22.942,.113,.088)
        g.box('metal',x,y+5.773*s2,3.807,22.968,.024,.125)
    g.finish(('东' if s>0 else '西')+'侧 · 浅色折面棚',col,(x,y,0))

def build():
    finishes()
    from grounds import tiled
    tiled('外廊 · 灰白地砖','BBB8AE','C5C4BB','756F65',.602,.602,.0028)
    root=collection('03 · 教学区')
    for s,back,nm,num in [(-1,False,'自强楼',1),(1,False,'卓越楼',2),(1,True,'致远楼',3),(-1,True,'明德楼',4)]:
        col=collection('0%d · '%num+nm,root)
        plant=Plant(col,nm)
        gallery(col,s,back,nm,plant)
        stair(col,s,back,nm,num,plant)
        services(col,s,back,nm)
    c=collection('院落之间 · 东西配楼',root)
    tents=collection('南侧浅棚 · 卫星图可见',root)
    for s in (-1,1):
        courtyard_annex(c,s);canopies(tents,s)
