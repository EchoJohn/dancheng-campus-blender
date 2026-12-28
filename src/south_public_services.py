"""Low red service rooms beside the ball courts and the narrow walk behind the school."""
from dc import *
from south_base import group
from south_public_parts import Wall,slab,onwall,window,light,drain
from south_public_hall import _ac
from courtyard_tools import _tube,_yz
from south_public_square import FLOOR
RED='一中·红墙'
PALE='一中·配套浅红'
COVER='一中·棚顶'
WIRE='一中·球场隔网'
CASE='一中·风华窗框'
PIPE='一中·风华管'
WOOD='一中·栽植箱'
S=-154.611
N=-149.923
L=-87.461
J=-54.426
A=-34.12
B=-25.38
R=6.157


def _west(g,col):
    # The short western range has six high horizontal grilles and four taller windows.
    h=3.669
    slab(g,PALE,L,J,S+.165,N-.169,FLOOR,h)
    south=Wall(g,0,S)
    sections=[(-85.373+2.812*i,1.782,1.938,2.831) for i in range(6)]
    sections.extend((x,1.897,1.052,2.997) for x in (-66.607,-62.901,-59.902,-56.917))
    last=L
    for i,(cx,w,z0,z1) in enumerate(sections):
        a=cx-w*.5;b=cx+w*.5
        assert a>last
        slab(g,PALE,last,a,S,S+.165,FLOOR,h)
        slab(g,PALE,a,b,S,S+.165,FLOOR,z0)
        slab(g,PALE,a,b,S,S+.165,z1,h)
        last=b
        if i<6:
            south.base('vent',cx,.131,z0,w,.098,z1-z0)
            for dx in (-1,1):
                south.base('metal',cx+dx*(w-.049)*.5,.04,z0,.045,.098,z1-z0)
            for k in range(9):
                z=z0+.052+k*.097
                _yz(g,'一中·风华百叶',a+.036,b-.036,[(S+.012,z+.018),
                    (S+.073,z+.067),(S+.073,z+.033),(S+.012,z-.015)])
            continue
        window(south,cx,z0,w,z1-z0,2,165+i,bars=(.668,),sill=False)
        if i==6:continue
        for sign in (-1,1):
            south.base('metal',cx+sign*(w-.017)*.5,-.026,z0,.033,.088,z1-z0)
        for k in range(17):
            x=a+.065+k*(w-.13)/16
            g.cyl('trim',x,S-.083,(z0+z1)*.5,.011,z1-z0,8)
        for k in range(11):
            z=z0+.021+k*(z1-z0-.042)/10
            south.rod('steel',(a,-.068,z),(b,-.068,z),.012,7)
    slab(g,PALE,last,J,S,S+.165,FLOOR,h)
    # The north wall is hidden by planting and the roof. Repeat only the high vent rhythm.
    slab(g,PALE,L,J,N-.169,N,FLOOR,h)
    for i in range(6):
        u=L+2.719+4.784*i
        g.base('vent',u,N+.019,2.192,1.537,.044,.774)
        for j in range(7):
            g.base('一中·风华百叶',u,N+.062,2.227+.109*j,1.519,.066,.037)
    slab(g,'一中·风华平屋顶',L,J,S,N,h,h+.127)
    slab(g,'roofedge',L-.043,J,S-.057,S+.183,h+.127,h+.178)
    slab(g,'roofedge',L-.043,J,N-.181,N+.076,h+.127,h+.178)
    slab(g,'roofedge',L-.043,L+.182,S+.183,N-.181,h+.127,h+.178)
    x=-60.138
    _tube(g,'cream',[(x,S+.11,3.853),(x,S-.119,3.87),(x,S-.174,2.663),
          (x-.299,S-.16,2.43),(x-.516,S-.167,2.377),(x-.987,S-.169,2.326)],[.015]*6,6)
    g.finish('球场北缘  /  西段矮屋、百叶与防护窗',col,((L+J)*.5,(S+N)*.5,0))


def _awning(g,x0,x1,y,sign,z):
    a,b=sorted((y,y+sign*1.457))
    slab(g,'trim',x0,x1,a,b,z,z+.059)
    for x in (x0+.329,(x0+x1)/2,x1-.329):
        g.rod('steel',(x,y+sign*1.264,z+.048),(x,y-.085*sign,z+.588),.021,8)
        g.base('metal',x,y+sign*1.234,z+.043,.071,.138,.067)


def _basin(g,x0,x1):
    # White external wash trough visible underneath the run of large windows.
    m='porcelain'
    center=(x0+x1)*.5
    for x in (x0+.246,center,x1-.246):
        g.base('concrete',x,N+.308,FLOOR,.208,.54,.518)
    slab(g,m,x0,x1,N,N+.716,.526,.604)
    slab(g,m,x0,x1,N,N+.081,.604,1.026)
    slab(g,m,x0,x1,N+.648,N+.716,.604,.767)
    for xa in (x0,x1-.059):
        slab(g,m,xa,xa+.059,N+.081,N+.648,.604,.791)
    g.rod('trim',(x0+.14,N+.107,.886),(x1-.14,N+.107,.886),.021,8)
    n=round((x1-x0)/.801)
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n
        _tube(g,'metal',[(x,N+.088,.884),(x,N+.181,.884),
                  (x,N+.224,.867),(x,N+.239,.833)],[.018]*4,7)
        g.cyl('metal',x,N+.144,.911,.011,.039,7)
        g.cyl('trim',x,N+.144,.938,.028,.027,8)


def _storefront(g,col,x0,x1,n,title):
    h=4.181
    slab(g,RED,x0,x1,S,N-.165,FLOOR,h)
    step=(x1-x0)/n
    w=Wall(g,0,N,pi)
    for i in range(n):
        a=x0+i*step
        b=a+step
        center=(a+b)/2
        door=(i==(n-1)//2)
        sill=.154 if door else 1.139
        slab(g,RED,a,a+.227,N-.165,N,FLOOR,h)
        slab(g,RED,b-.227,b,N-.165,N,FLOOR,h)
        slab(g,RED,a+.227,b-.227,N-.165,N,FLOOR,sill)
        slab(g,RED,a+.227,b-.227,N-.165,N,3.532,h)
        if not door:
            window(w,-center,sill,step-.454,3.532-sill,6,737+i,bars=(.645,),sill=False)
            _basin(g,a+.227,b-.227)
        else:
            window(w,-center,sill,step-.454,3.532-sill,6,841,bars=(.714,),sill=False)
            for sign in (-1,1):
                u=center+sign*.118
                g.cyl('metal',u,N+.143,1.349,.021,.671,8)
                for z in (1.048,1.651):
                    g.rod('metal',(u,N+.143,z),(u,N-.039,z),.016,7)
            _awning(g,a-.309,b+.309,N,1,3.416)
            slab(g,'concrete',a+.04,b-.04,N,N+.808,FLOOR,.154)
    # Low silver parapets and membrane seams, visible in u18_022.
    slab(g,'roof',x0,x1,S,N,h,h+.049)
    for k in range(1,4):
        y=S+(N-S)*k/4
        slab(g,'seam',x0+.081,x1-.081,y-.022,y+.022,h+.047,h+.056)
    for top in (N,S):
        shift=1 if top==N else -1
        slab(g,'roofedge',x0,x1,*sorted((top-shift*.138,top+shift*.028)),h+.049,h+.156)
    for a,b in ((x0,x0+.136),(x1-.136,x1)):
        slab(g,'cap',a,b,S+.138,N-.138,h+.049,h+.147)
    for i in range(1,n):
        x=x0+i*step
        g.cyl(PIPE,x,N+.099,2.006,.056,3.979,10)
        _tube(g,PIPE,[(x,N+.099,3.994),(x,N+.099,4.06),(x,N+.067,4.105),
             (x,N-.025,4.111)],[.056]*4,10)
        for z in (.308,1.955,3.514):
            g.cyl('metal',x,N+.099,z,.062,.028,10)
            g.rod('steel',(x,N+.078,z),(x,N-.033,z),.017,7)
    # Short side sheet over the end entrance.
    if x1==R:
        y=(S+N)*.5
        slab(g,CASE,R,R+1.431,S+.116,N-.142,3.467,3.535)
        for dy in (-1.15,1.15):
            g.rod('steel',(R+1.143,y+dy,3.529),(R-.076,y+dy,4.026),.021,7)
        # u29_017 shows a dark two-leaf entrance, about half the width of the end wall.
        ew=Wall(g,R+.127,y,pi/2)
        m='一中·超市门框'
        ew.base('glass3',0,.088,.108,2.389,.083,3.089)
        for zz in (.146,1.092,2.813,3.202):
            ew.box(m,0,.013,zz,2.414,.119,.078)
        for u in (-1.173,-.041,.041,1.173):
            for z0,z1 in ((.185,1.053),(1.131,2.774),(2.852,3.163)):
                ew.base(m,u,.006,z0,.062,.102,z1-z0)
        for u in (-.141,.141):
            ew.rod('metal',(u,-.179,1.119),(u,-.179,1.735),.017,9)
            for hz in (1.167,1.69):
                ew.rod('metal',(u,-.179,hz),(u,.066,hz),.014,7)
        for dy in (-1.031,.0,1.031):
            g.box('steel',R+.691,y+dy,3.44,1.404,.041,.069)
        slab(g,'concrete',R,R+.785,y-1.318,y+1.318,FLOOR,.126)
    g.finish('球场北缘  /  '+title+' · 北面长窗、压顶、雨篷与洗手池',col,((x0+x1)*.5,(S+N)*.5,0))


def _equipment(g,col):
    # One condenser beside the portal and one at the eastern return.
    for x in (B+1.764,R-.647):
        w=Wall(g,x,S+.703,pi/2)
        _ac(w,0,.322,4.23)
        _tube(g,'casing',[(x-.187,S+.479,4.416),(x-.714,S+.404,4.532),
             (x-1.097,S+.769,4.351),(x-1.871,S+.864,4.255)],[.027]*4,7)
    _tube(g,'一中·风华管',[(B+1.58,S+.026,4.408),(B+1.506,S-.066,3.679),
        (B+.85,S-.093,3.246),(B+.511,S-.012,3.191)],[.035]*4,8)
    for x in (A-.37,B+.442,B+5.683):
        g.rod('trim',(x,S+.024,3.364),(x,S-.107,3.379),.027,8)
        g.box('cap',x,S-.125,3.383,.168,.081,.127)
        g.box('light',x,S-.171,3.383,.136,.023,.101)
    g.finish('球场北缘  /  外机、护套及小壁灯',col,((B+R)*.5,(S+N)*.5,0))

def _mesh(w,a,b,start,top):
    # Wire pitches, measured as ordinary exterior fencing rather than a transparent dark plane.
    nx=max(1,round((b-a)/.112));nz=max(1,round((top-start)/.106))
    for i in range(1,nx):
        x=a+i*(b-a)/nx
        w.rod(WIRE,(x,.021,start),(x,.021,top),.0037,4)
    for j in range(1,nz):
        z=start+j*(top-start)/nz
        w.rod(WIRE,(a,.027,z),(b,.027,z),.0037,4)


def _court_gate(g,col):
    mid=(A+B)*.5
    w=Wall(g,mid,S-.039)
    half=(B-A)*.5
    top=3.718
    # Central through-walk below the head frame, with short wire wings on its two sides.
    for i,x in enumerate((-half+.048,-2.858,-1.641,1.641,2.858,half-.048)):
        w.base(WIRE,x,0,FLOOR,.076,.087,top-FLOOR)
        w.base('steel',x,.019,.021,.106,.133,.075)
        w.base('trim',x,.012,top,.086,.097,.019)
    for z in (2.418,top-.046):
        w.box(WIRE,0,.012,z,2*half-.007,.066,.06)
    for sign in (-1,1):
        u=(1.641+half)*.5*sign
        for z in (.087,1.602):
            w.box(WIRE,u,.011,z,half-1.641,.074,.046)
        _mesh(w,*sorted((1.641*sign,(half-.048)*sign)),.087,2.418)
        w.base(WIRE,sign*1.312,.011,2.449,.057,.062,top-2.461)
    _mesh(w,-half+.048,half-.048,2.418,top-.03)
    # A shallow sag in the upper line is visible above the fence.
    _tube(g,'一中·风华管',[(mid+half*t,S-.119,3.712+.135*t*t)
        for t in (i/12 for i in range(-12,13))],[.014]*25,6)
    for side in (-1,1):
        xx=(A if side<0 else B)+side*.581
        g.rod('steel',(mid+side*half,S-.118,3.845),(xx,S+.004,3.91),.015,7)
    g.finish('球场北缘  /  穿堂对位的钢框球网、穿行净口',col,(mid,S,0))


def _enclosure(g,x0,x1,m,shade,cols):
    y0=-152.647;y1=-149.855
    h=2.645
    k='一中·箱体边'
    slab(g,'concrete',x0-.096,x1+.096,y0-.099,y1+.101,FLOOR,.293)
    slab(g,'steel',x0-.021,x1+.021,y0-.028,y1+.032,.293,.422)
    slab(g,m,x0,x1,y0,y1,.422,h)
    slab(g,k,x0-.05,x1+.05,y0-.115,y1+.119,h,h+.083)
    _yz(g,shade,x0-.076,x1+.076,[(y0-.121,h+.083),((y0+y1)*.5,h+.289),(y1+.126,h+.083)])
    step=(x1-x0)/cols
    for j in range(cols):
        u=x0+(j+.5)*step
        g.base(k,u,y0-.031,.456,step-.014,.073,2.147)
        g.base(m,u,y0-.068,.529,step-.144,.059,1.997)
        g.base('metal',u+step*.325,y0-.109,1.397,.041,.026,.21)
        for h0 in (.661,2.196):
            for k0 in range(5):
                _yz(g,m if j%2 else '一中·箱体深绿',u-step*.309,u+step*.309,
                    [(y0-.135,h0+k0*.049),(y0-.095,h0+k0*.049+.029),
                     (y0-.091,h0+k0*.049+.01),(y0-.131,h0+k0*.049-.015)])
        if j in (2,3) and cols>5:
            g.base('cream',u,y0-.101,.977,.381,.016,.284)
    for xx in (x0,x1):
        for j in range(3):
            g.base(k,xx,y0+.126+1.273*j,.428,.069,.119,2.212)


def _utilities(g,col):
    # Two separate green enclosures, the longer of the two with a faded red sheet hood.
    _enclosure(g,-105.731,-101.298,'一中·箱体深绿','一中·箱体深绿',4)
    _enclosure(g,-99.447,-92.674,'一中·箱体鲜绿','一中·风华管',7)
    w=Wall(g,-98.764,-153.258)
    for j in range(7):
        w.base(WIRE,-7.143+2.371*j,.0,FLOOR,.054,.07,1.933)
    for z in (.077,1.909):
        w.box(WIRE,-.03,.001,z,14.237,.071,.043)
    _mesh(w,-7.143,7.083,.077,1.909)
    g.finish('球场北缘  /  西端两座绿箱、百叶和前护网',col,(-98.742,-151.548,0))


def _seat(g,x,y):
    # Four independent side rails around a square planting opening. Whitewashed trunks are shared flora.
    g.base('soil',x,y,.013,1.122,1.122,.092)
    for side in (-1,1):
        g.base(WOOD,x,y+side*.762,.061,1.933,.411,.291)
        g.base(WOOD,x+.762*side,y,.061,.411,1.113,.291)
        for j in range(4):
            d=side*(.6+.113*j)
            g.base(WOOD,x,y+d,.352,2.011,.107,.063)
            g.base(WOOD,x+d,y,.352,.107,1.093,.063)
        for d in (-1,1):
            g.base('darkbid',x+.806*d,y+.761*side,FLOOR,.252,.328,.072)
            for i in (-1,1):
                g.cyl('metal',x+.778*d,y+side*(.763+i*.119),.414,.012,.008,6)


def _walk(g,col):
    slab(g,'一中·红砖铺地',-106.15,L-.034,-154.75,-142.8,-.004,FLOOR)
    slab(g,'一中·红砖铺地',L-.034,12.46,-154.75,-142.8,-.004,FLOOR)
    for x0,x1 in ((-106.15,A-.731),(B+.741,12.46)):
        slab(g,'stone',x0,x1,-143.027,-142.8,FLOOR,.077)
        for i in range(round(x1-x0)):
            x=x0+(i+.5)*(x1-x0)/round(x1-x0)
            g.base('cap',x,-142.914,.077,(x1-x0)/round(x1-x0)-.008,.204,.025)
    g.finish('球场北缘  /  北侧红砖、树下路缘与门口衔接',col,(-39.127,-147.715,0))
    for x in (-87.333,-53.174,-35.913,-24.158,6.26):
        drain(g,x,-143.423)
    for x in (-68.026,-39.268,-10.113):
        light(g,x,-144.817)
    g.finish('球场北缘  /  夹道双头路灯与排水',col,(-39.127,-147.715,0))
    rng=random.Random(27189)
    for i,x in enumerate((-90.129,-85.531,-80.598,-75.649,-70.805,-65.869,-61.088,
                    -56.175,-51.239,-46.509,-41.541,-36.808,-22.462,-17.544,
                    -12.553,-7.671,-2.699,2.26,7.277)):
        y=-145.299+rng.uniform(-.119,.126)
        _seat(g,x,y)
        tree(col,x,y,rng.uniform(8.468,9.967),'poplar' if i%3 else 'broad',.093)
    g.finish('球场北缘  /  树池木座、拼板与金属钉',col,(-39.127,-147.715,0))
    for x,y,h in ((-90.27,-150.75,7.919),(-88.849,-152.183,3.557),(-104.256,-146.757,2.787)):
        tree(col,x,y,h,'broad',.009)
    slab(g,'soil',8.782,12.404,-154.744,-150.044,FLOOR,.082)
    hedge(col,11.957,-152.408,.654,4.52,.981,.078,'green')
    hedge(col,10.175,-154.249,2.721,.726,.593,.076,'red')
    tree(col,10.306,-151.868,4.994,'round',.077)
    g.finish('球场北缘  /  东侧窄绿地',col,(10.612,-152.179,0))


def build(parent):
    g=Geo()
    root=group(parent,'球场北侧低房与树下夹道',-43.947,-148.738)
    _walk(g,root)
    _utilities(g,group(root,'球场西端绿箱',-98.31,-151.191))
    _west(g,group(root,'红墙西段矮房',(L+J)*.5,-152.3))
    _storefront(g,group(root,'球门西侧长窗',(J+A)*.5,-152.3),J,A,4,'中段')
    _storefront(g,group(root,'球门东侧长窗',(B+R)*.5,-152.3),B,R,6,'东段')
    _equipment(g,root)
    _court_gate(g,group(root,'球场钢框网门',(A+B)*.5,S))
