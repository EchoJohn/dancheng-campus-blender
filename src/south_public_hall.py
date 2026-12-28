"""Feng Hua Yuan. Exterior survey by rectifying st3_038 against the jogs of the roof."""
from dc import *
from south_base import group
from south_public_parts import Wall, window, slab, onwall, light, drain, sphere_stop
from courtyard_tools import _tube, _yz, _lathe
import random

W=20.31
E=103.80
N=-158.97
S=-194.45
LEFT=29.09
RIGHT=63.15
FRONT=-154.54
TOP=15.29
PAVE=.008
CENTRE=(62.,-174.22,0)
B='一中·风华面砖'
P='一中·风华粉墙'
M='一中·风华门厅'
CAP='一中·风华封边'
EDGE='一中·风华檐底'
BASE='一中·风华腰脚'
FRAME='一中·风华窗框'


def _end(g,col,title,bev=0.):
    return g.finish('风华苑  /  '+title,col,CENTRE,bev)


def _screen(w,material,left,right,lo,hi,bands,seed):
    """Solid spandrels and jambs around true window openings, measured in wall-local units."""
    last=lo
    for j,(z0,z1,openings) in enumerate(bands):
        assert last<=z0<z1<=hi
        if last<z0:onwall(w,material,left,right,0,.165,last,z0)
        prev=left
        for k,op in enumerate(sorted(openings)):
            a,b,n,*opts=op
            assert prev<=a<b<=right,(prev,a,b,right)
            if prev<a:onwall(w,material,prev,a,0,.165,z0,z1)
            window(w,(a+b)*.5,z0,b-a,z1-z0,n,seed+j*71+k*29,
                   openings=tuple(opts),bars=(.491,.753))
            prev=b
        if prev<right:onwall(w,material,prev,right,0,.165,z0,z1)
        last=z1
    if last<hi:onwall(w,material,left,right,0,.165,last,hi)


def _body(g,col):
    # Extended hall with a recessed lobby. Rear mass is kept opaque after the inner reveal.
    slab(g,'concrete',W+.044,E-.049,S+.045,N-.037,-.024,.221)
    slab(g,B,W+.165,E-.165,S+.165,N-.165,.221,TOP)
    slab(g,B,LEFT+.165,RIGHT-.165,N-.165,FRONT-.165,4.951,TOP)
    for x0,x1 in ((LEFT,35.066),(57.913,RIGHT)):
        slab(g,P,x0+.165,x1-.165,N-.165,FRONT-.165,.173,4.951)
        slab(g,P,x0,x1,FRONT-.165,FRONT,.181,TOP)
        slab(g,M,x0+.001,x1-.001,FRONT-.159,FRONT+.014,.008,.181)
    # The two tall white towers have double narrow lights in their short returns.
    for x,sign in ((LEFT,-1),(RIGHT,1)):
        w=Wall(g,x,(N+FRONT)*.5,sign*pi/2)
        ab=(FRONT-N-.165)*.5
        openings=[(-1.684,-.134,2),(.134,1.684,2)]
        _screen(w,P,-(FRONT-N)/2+(.165 if sign<0 else 0),
                (FRONT-N)/2-(.165 if sign>0 else 0),.169,TOP,
                [(z,z+3.099,openings) for z in (1.112,5.964,10.448)],88+sign)
    north=Wall(g,0,FRONT,pi)
    # Counts 3 / 10 / 10 / 3 are visible in both original photographs.
    opening=[(-57.48,-55.073,3),(-54.675,-46.797,10,4),
             (-46.351,-38.474,10,5),(-38.062,-35.504,3)]
    upper=[(-57.48,-55.073,3,1),(-54.675,-46.797,10,1,6),
           (-46.351,-38.474,10,1,3,9),(-38.062,-35.504,3)]
    _screen(north,B,-57.913,-35.066,4.951,TOP,
            [(5.976,9.126,opening),(10.456,13.622,upper)],149)
    # Right of the gold name is the supermarket. It has two equal divided lights per floor.
    front=Wall(g,0,N,pi)
    wests=[(-27.762,-25.91,2),(-24.535,-22.581,2)]
    _screen(front,B,-LEFT,-W,4.801,TOP,[(5.954,9.089,wests),(10.469,13.577,wests)],212)
    slab(g,B,W,22.014,N-.165,N,.192,4.801)
    slab(g,B,27.968,LEFT,N-.165,N,.192,4.801)
    slab(g,B,22.014,27.968,N-.165,N,3.932,4.801)
    # Eastern service wing: the first part is visible left of the entrance in st3_038;
    # other bays and the rear use the spacing of the visible upper-storey windows.
    east=[]
    for k in range(13):
        u=-65.087-3.055*k
        east.append((u-1.02,u+1.02,2))
    _screen(front,B,-E,-RIGHT,.194,TOP,[(1.034,4.147,east),(5.937,9.079,east),
                                      (10.465,13.574,east)],291)
    _end(g,col,'北面 · 三层红砖、竖字墙、三列与十列推拉长窗')
    west=Wall(g,W,(S+N)*.5,-pi/2)
    east=Wall(g,E,(S+N)*.5,pi/2)
    extent=(N-S)*.5-.165
    # A view from the basketball courts resolves the wide five-light units on the west.
    west_bays=[(-12.844+6.686*i,4.747,5) for i in range(4)]+[(12.403,1.826,2),(15.469,1.826,2)]
    east_bays=[((i-2.5)*5.672,2.789,3) for i in range(6)]
    for k,(w,bays) in enumerate(((west,west_bays),(east,east_bays))):
        bands=[]
        for j,z in enumerate((1.042,5.925,10.448)):
            openings=[]
            for i,(c,width,n) in enumerate(bays):
                extra=[(i+j)%n] if not (i+j+k)%4 else []
                openings.append((c-width*.5,c+width*.5,n,*extra))
            bands.append((z,z+3.126,openings))
        _screen(w,B,-extent,extent,.176,TOP,bands,343+k)
        # The warm white stone surrounds run uninterrupted through the spandrels.
        for c,width,n in bays:
            for bottom,top in ((4.168,5.925),(9.051,10.448)):
                w.base(P,c,-.035,bottom,width,.074,top-bottom)
            for sign in (-1,1):
                w.base(P,c+sign*(width+.104)/2,-.043,.886,.212,.113,12.861)
            for z in (.886,13.574):w.base(P,c,-.042,z,width-.108,.106,.156)
    for j in (0,1,2,4):
        c=west_bays[j][0]
        _ac(west,c,-.11,8.772,True)
        # The four paired condensers have protective box cages visible from the court.
        for sign in (-1,1):
            for v in (-.115,-.728):
                west.base('metal',c+sign*.61,v,8.721,.028,.031,1.405)
            for k in range(4):
                west.box('metal',c+sign*.61,-.428,8.71+k*.466,.022,.597,.021)
        for k in range(4):
            west.box('metal',c,-.731,8.71+k*.466,1.224,.022,.021)
        for d in (-.305,0,.305):
            west.base('metal',c+d,-.741,8.712,.012,.012,1.395)
    # The last west condenser has a long bowed drain line.
    _tube(g,'steel',[west.p(11.978-.749*sin(t*pi),-.275,8.94-1.617*t)
               for t in (j/11 for j in range(12))],[.024]*12,7)
    back=Wall(g,0,S)
    # Stair zones line up with the two small roof hatches.
    for i,(x0,x1,n,cols,wide) in enumerate(((W,29.74,1,2,1.765),
              (29.74,78.984,8,5,4.131),(78.984,88.33,2,2,1.747),(88.33,E,5,2,1.776))):
        bays=[]
        for j,z in enumerate((1.09,5.921,10.47)):
            r=[]
            for k in range(n):
                u=x0+(x1-x0)*(k+.5)/n if i else 27.514
                w0=wide*.5
                r.append((u-w0,u+w0,cols))
                if i==0 and j:
                    bottom=(4.17,9.001)[j-1]
                    back.base(P,u,-.033,bottom,wide,.074,z-bottom)
            bays.append((z,z+3.08,r))
        _screen(back,B,x0,x1,.174,TOP,bays,54+i)
    _end(g,col,'东侧、南面与球场边西立面')
    for sign,x in ((-1,W),(1,E)):
        x0,x1=sorted((x+sign*.018,x-sign*.163))
        slab(g,BASE,x0,x1,S+.167,N-.166,.005,.176)
    slab(g,BASE,W,E,S-.021,S+.164,.004,.174)
    for a,b in ((W,22.014),(27.968,LEFT),(RIGHT,E)):
        slab(g,BASE,a,b,N-.162,N+.019,.008,.194)
    for x,d in ((LEFT,-1),(RIGHT,1)):
        slab(g,BASE,*sorted((x+d*.018,x-d*.158)),N,FRONT-.166,.008,.169)
    _end(g,col,'勒脚、侧墙基座及转角收头')


def _entry(g,col):
    # Visible lobby only. Slit joints of the floor continue behind the three front piers.
    low=.338
    slab(g,M,35.069,57.91,N-.169,FRONT+.316,.006,low)
    slab(g,M,38.107,56.458,FRONT+.316,-151.057,.009,low)
    slab(g,'stone',38.098,56.467,-151.057,-150.738,.004,.174)
    slab(g,M,38.079,56.486,-150.765,-150.727,.171,.192)
    for y in (-156.851,-154.627,-151.302):
        slab(g,'darkbid',38.146,56.423,y-.044,y+.044,low-.009,low+.003)
    # Side passages and the sheltered return at the top of the stairs.
    for x0,x1 in ((35.066,35.633),(37.997,38.487),(54.633,55.087),(57.425,57.913)):
        slab(g,B,x0,x1,FRONT-.617,FRONT,low,4.137)
    for a,b in ((35.633,37.997),(55.087,57.425)):
        slab(g,B,a,b,FRONT-.617,FRONT,2.808,4.137)
        slab(g,P,a-.057,b+.057,FRONT-.62,FRONT+.032,2.666,2.812)
        for x,s in ((a,-1),(b,1)):
            slab(g,P,*sorted((x-.012*s,x+.086*s)),FRONT-.613,FRONT+.024,low-.002,2.666)
    # Brick spandrels stop at each soffit instead of masking the entrance with a flat glass sheet.
    for x0,x1 in ((35.066,38.487),(54.633,57.913)):
        slab(g,B,x0,x1,FRONT-.613,FRONT,4.137,4.951)
    slab(g,'cream',35.069,57.91,N-.163,FRONT-.617,4.846,4.951)
    slab(g,'cream',38.487,54.633,FRONT-.617,FRONT,4.846,4.951)
    for x in (35.153,57.824):
        slab(g,P,x-.10,x+.10,N-.172,FRONT-.604,low,4.846)
    for x in (38.309,46.827,54.879):
        g.base(P,x,FRONT-.313,.473,.535,.635,4.846-.473)
        g.base('darkbid',x,FRONT-.316,low-.005,.55,.65,.145)
    # Pale stone dado and a dark pair of sliding gates at the back of the opening.
    for x0,x1 in ((35.072,44.229),(49.226,57.908)):
        slab(g,P,x0,x1,N-.165,N-.018,1.426,4.849)
        slab(g,BASE,x0,x1,N-.165,N-.015,low,1.426)
        slab(g,'darkbid',x0+.002,x1-.002,N-.007,N+.009,low,.481)
        slab(g,'cap',x0+.002,x1-.002,N-.021,N+.009,1.397,1.448)
    slab(g,P,44.229,49.226,N-.165,N-.018,3.458,4.846)
    slab(g,'glass3',44.229,49.226,N-.159,N-.097,low,3.458)
    for k in range(33):
        u=44.262+k*.154
        slab(g,EDGE,u-.016,u+.016,N-.105,N-.027,low,3.431)
    for h in (.418,1.422,3.425):
        slab(g,'steel',44.228,49.225,N-.097,N-.021,h-.028,h+.028)
    for x in (45.36,48.12):
        slab(g,'alum',x-.017,x+.017,N-.028,N+.034,1.128,1.659)
    _end(g,col,'入口 · 后退前厅、双侧门洞、墙裙与地坪嵌条')
    # Red double-bay portico with a dark metal drip and three piers.
    y0=-150.981
    for x in (38.057,47.116,56.197):
        g.base(B,x,y0,.008,.626,.796,4.108)
        g.base(P,x,y0-.413,.013,.598,.122,4.1)
    slab(g,B,37.744,56.510,y0-.398,y0+.398,4.116,5.569)
    for u in (37.744,55.972):slab(g,B,u,u+.538,FRONT,y0-.398,4.116,5.568)
    slab(g,P,38.282,55.972,FRONT,y0-.398,4.836,5.563)
    slab(g,CAP,37.624,56.63,FRONT-.044,-150.453,5.569,5.748)
    slab(g,'cap',37.714,56.54,FRONT-.022,-150.519,5.742,5.787)
    for x in (35.082,56.539):slab(g,M,x,x+2.345,FRONT-.011,-153.20,4.361,4.553)
    for x in (38.004,56.248):
        g.cyl('一中·风华管',x,-150.541,2.691,.061,5.318,12)
        g.cyl('cap',x,-150.542,.229,.073,.425,12)
        for k in range(3):
            g.cyl('metal',x,-150.541,.435+2.16*k,.068,.029,12)
            g.rod('steel',(x,-150.541,.437+2.16*k),(x,-150.68,.437+2.16*k),.017,6)
        _tube(g,'一中·风华管',[(x,-150.541,5.35),(x,-150.541,5.451),
              (x,-150.553,5.508),(x,-150.586,5.542),(x,-150.716,5.544)],[.061]*5,12)
    for x in (40.73,44.159,50.304,53.132):
        for y in (-153.321,-151.939):
            g.base('steel',x,y,4.803,1.123,.136,.04)
            g.base('light',x,y,4.788,1.055,.103,.022)
        for z in (4.462,4.498):
            g.base(EDGE,x,-155.802,z,.79,.029,.024)
        for dx in (-.352,.352):
            g.rod(EDGE,(x+dx,-155.802,4.463),(x+dx,-155.802,4.855),.013,6)
    _end(g,col,'门廊 · 双跨砖框、压边板、落水与灯带',.003)
    # The name reads 风华苑 in the two independent viewpoints.
    for i,c in enumerate('风华苑'):
        o=label(col,'风华苑  /  竖题 · '+c,c,32.018,FRONT+.034,13.576-3.246*i,
                (1.667,1.488,1.652)[i],(1.504,1.906,1.775)[i],'一中·风华金字',pi,.084,'kai')
        o['依据']='st3_038 与 dorm1_003，两视角均读作风华苑。'

def _ac(w,u,v,z,twin=True):
    count=2 if twin else 1
    h=.603*count+.067
    for dx in (-.354,.354):
        w.base('一中·金属夹',u+dx,v-.261,z,.069,.556,.077)
    w.base('casing',u,v-.235,z+.077,.961,.424,h)
    w.base('trim',u,v-.239,z+.077+h,.975,.444,.032)
    w.box('drip',u+.313,v-.449,z+h*.51,.016,.009,h-.062)
    w.box('wg_blue',u+.394,v-.451,z+h-.064,.121,.011,.048)
    for j in range(count):
        x=u-.088
        ht=z+.411+j*.603
        w.rod('vent',(x,v-.444,ht),(x,v-.467,ht),.269,24)
        w.rod('metal',(x,v-.468,ht),(x,v-.488,ht),.046,16)
        for i in range(-6,7):
            w.box('一中·风华百叶',x,v-.479,ht+i*.039,2*sqrt(.264**2-(i*.039)**2),.016,.017)
        for i in (-1,1):
            w.box('trim',x+i*.128,v-.494,ht,.015,.014,.462)
    w.rod('metal',(u+.411,v-.24,z+.159),(u+.571,v+.129,z+.284),.03,8)


def _roof(g,col):
    # Parapet follows all three segments of the northern setback.
    slab(g,'一中·风华平屋顶',W,E,S,N,TOP,15.332)
    slab(g,'一中·风华平屋顶',LEFT,RIGHT,N,FRONT,TOP,15.332)
    outline=[(W,S),(E,S),(E,N),(RIGHT,N),(RIGHT,FRONT),(LEFT,FRONT),(LEFT,N),(W,N)]
    for z0,z1,over,inset,mat0 in (
        (15.332,15.456,.024,.261,EDGE),(15.456,15.654,.089,.258,CAP),
        (15.654,15.733,.057,.256,EDGE),(15.733,15.796,.138,.315,'roofedge')):
        for j,(p,q) in enumerate(zip(outline,outline[1:]+outline[:1])):
            x0,y0=p;x1,y1=q
            if y0==y1:
                sy=1 if x0<x1 else -1
                slab(g,mat0,min(x0,x1)-over,max(x0,x1)+over,
                     *sorted((y0-over*sy,y0+inset*sy)),z0,z1)
            else:
                sx=1 if y0>y1 else -1
                a=min(y0,y1)
                b=max(y0,y1)
                slab(g,mat0,*sorted((x0-over*sx,x0+inset*sx)),
                     a+(over if a==N else inset),b-inset,z0,z1)
    _end(g,col,'屋面 · 北折檐、两重灰线与内挑收口')
    for k,(x0,x1) in enumerate(((W+.267,29.728),(79.143,88.362))):
        y0,y1=S+.272,-187.214
        # The west stairhead has two paired square lights and no south-facing opening.
        slab(g,B,x0+.165,x1,y0,y1,15.332,17.556)
        west=Wall(g,x0,(y0+y1)/2,-pi/2)
        _screen(west,B,-(y1-y0)/2,(y1-y0)/2,15.332,17.556,
                [(16.071,16.923,[(-2.156,-.63,2),(.876,2.362,2)])],872+k)
        # The two upper roof pads sit slightly down inside a slender flashing.
        slab(g,'一中·风华平屋顶',x0,x1,y0,y1,17.556,17.609)
        for a,b in ((x0,x0+.235),(x1-.235,x1)):
            slab(g,EDGE,a,b,y0,y1,17.609,17.832)
            slab(g,'roofedge',a-.074,b+.074,y0-.078,y1+.078,17.832,17.91)
        for a,b in ((y0,y0+.236),(y1-.236,y1)):
            slab(g,EDGE,x0+.235,x1-.235,a,b,17.609,17.832)
            slab(g,'roofedge',x0+.309,x1-.309,a-.078,b+.078,17.832,17.91)
        Wall(g,x1-1.726,y1,pi).door(0,-.033,15.355,1.092,2.035)
    # A dark square upstand and two duct-sized white runs can be located in the aerial.
    x0,x1,y0,y1=83.521,88.263,-179.765,-176.689
    for a,b in ((x0,x0+.213),(x1-.213,x1)):
        slab(g,'concrete',a,b,y0,y1,15.332,16.101)
        slab(g,'cap',a-.023,b+.023,y0-.023,y1+.023,16.101,16.18)
    for a,b in ((y0,y0+.214),(y1-.214,y1)):
        slab(g,'concrete',x0+.213,x1-.213,a,b,15.332,16.101)
        slab(g,'cap',x0+.236,x1-.236,a-.023,b+.023,16.101,16.18)
    slab(g,'vent',x0+.212,x1-.212,y0+.215,y1-.215,15.332,15.767)
    for k in range(26):
        g.base('steel',83.826+.164*k,(y0+y1)/2,15.767,.067,y1-y0-.447,.079)
    for y in (-171.793,-182.159):
        for offset in (-1.752,0.,1.752):
            g.base('concrete',79.992,y+offset,15.332,1.844,.194,.189)
            g.base('metal',79.992,y+offset,15.521,1.782,.151,.111)
        g.base('trim',79.992,y,15.632,1.545,4.368,.929)
        for i in range(5):
            g.base('alum',79.992,y+1.072*(i-2),15.601,1.615,.043,.991)
        for side in (-1,1):
            g.base('vent',79.992,y+side*2.197,15.714,1.394,.033,.742)
            for j in range(7):
                g.base('一中·风华百叶',79.992,y+side*2.231,15.774+j*.097,1.361,.071,.028)
    _end(g,col,'屋面 · 两端高出间、方形翻边与两段通风管')
    for x in (33.919,40.261,51.117,65.872,74.308,93.52):
        _lathe(g,'cap',x,-192.567,[(.154,15.332),(.154,15.64),(.085,15.702),
                  (.079,15.88),(.108,15.894),(.107,15.93)],10)
    for x,y in ((40.028,-156.782),(52.003,-156.567),(65.192,-160.139)):
        _ac(Wall(g,x,y),0,.0,15.332)
    _end(g,col,'屋面 · 近女儿墙机组与小管帽')


def _pipework(g,col):
    for x,y in ((29.619,FRONT),(62.804,FRONT),(103.379,N)):
        yt=y+.129
        path=[(x,yt+.218,.176),(x,yt+.068,.242),(x,yt+.009,.312),(x,yt,.401),
              (x,yt,14.931),(x,yt-.01,15.004),(x,yt-.087,15.079),(x,yt-.273,15.078)]
        _tube(g,'casing',path,[.074]*len(path),12)
        for j in range(8):
            h=.563+j*1.984
            g.rod('metal',(x,yt,h),(x,y-.01,h),.023,6)
            g.cyl('trim',x,yt,h,.079,.022,12)
            if j in (2,5):g.cyl('alum',x,yt,h+.115,.087,.101,12)
    # The supermarket end has a masonry-coloured drop, unlike the bright pipe beside the gold letters.
    x=W+.354
    _tube(g,'一中·风华管',[(x,N+.182,.157),(x,N+.109,.262),
        (x,N+.096,14.586),(x,N+.072,14.697),(x,N-.057,14.749)],[.061]*5,10)
    for z in (.58,3.923,7.221,10.628,13.939):
        g.cyl('metal',x,N+.096,z,.065,.022,10)
        g.rod('steel',(x,N+.072,z),(x,N-.034,z),.013,6)
    # Paired insulated refrigerant lines descend from the lip of the main roof.
    for x,y,sign in ((26.966,N,1),(42.104,FRONT,-1),(50.943,FRONT,1)):
        for t in (-1,1):
            p=[(x+.05*t,y-1.647,15.39),(x+.06*t,y-.638,15.449),
               (x+.068*t,y-.52,15.568),(x+.075*t,y-.335,15.848),
               (x+.087*t,y+.095,15.869),(x+.081*t,y+.211,15.769)]
            p.extend((x+.084*t+sign*(.248*q+.163*t*sin(pi*q)),
                       y+.205-.173*q,15.712-2.355*q) for q in [i/10 for i in range(11)])
            p.append((x+sign*.251,y-.074,13.318))
            _tube(g,'cream',p,[.019]*len(p),7)
    _end(g,col,'墙面 · 白色立管、抱箍、越檐线组')
    front=Wall(g,0,FRONT,pi)
    for x,y,z in ((40.074,-150.774,5.787),(50.324,-150.967,5.787),
                  (36.572,-153.752,4.553)):
        w=Wall(g,x,y,pi)
        _ac(w,0,.369,z)
        if x<38:
            pts=[(x-1.38*t, y-.42*t, z+.102+.675*sin(pi*t)) for t in [i/16 for i in range(17)]]
            pts.append((35.061,FRONT-.011,4.428))
            _tube(g,'casing',pts,[.026]*len(pts),8)
        else:
            _tube(g,'casing',[(x-.455,y-.611,z+.176),(x-.665,y-.779,z+.065),
                     (x-.767,FRONT+.512,z+.059),(x-.796,FRONT-.025,z+.924)],[.028]*4,7)
    _end(g,col,'门廊挑顶 · 三组冷凝器与铜管护套')

def _curve(g,material,slices,y0,y1):
    """Closed bent sheet. Each section is (x, underside, upper face)."""
    points=[(x,y,z) for x,z0,z1 in slices for y,z in
            ((y0,z0),(y1,z0),(y1,z1),(y0,z1))]
    n=len(points)
    faces=[(3,2,1,0),(n-4,n-3,n-2,n-1)]
    for i in range(0,n-4,4):
        for j in range(4):
            a=i+j
            b=i+(j+1)%4
            faces.append((a,b,b+4,a+4))
    g.mesh(material,points,faces)


def _market(g,col):
    # The doorway sits on a light ledge. A narrow recessed lintel carries the four red letters.
    frame='一中·超市门框'
    a,b=22.014,27.968
    slab(g,M,W+.083,28.97,N,-157.69,.008,.195)
    slab(g,'cap',W+.119,28.963,-157.69,-157.369,.008,.099)
    slab(g,'一中·窗内暗',a,b,N-.161,N-.122,.19,3.932)
    for x in (a,b):
        g.base(P,x,N+.019,.197,.118,.219,3.828)
    for z,d in ((.228,.089),(2.838,.077),(3.864,.072)):
        g.box(frame,(a+b)/2,N-.017,z,b-a-.111,.159,d)
    span=(b-a-.181)/6
    for i in range(7):
        u=a+.091+i*span
        for lo,hi in ((.2725,2.7995),(2.8765,3.828)):
            g.base(frame,u,N-.017,lo,.055,.151,hi-lo)
        if i<6:
            centre=u+span*.5
            g.base('glass3',centre,N-.043,2.875,span-.042,.044,.956)
            g.base('wg_shadow' if i in (0,5) else 'glass3',
                   centre,N-(.077 if i in (2,3) else .051),.269,span-.04,.033,2.534)
            g.base('steel',centre,N-.012,.289,span-.06,.133,.137)
            if i in (2,3):
                x=u+.092 if i==3 else u+span-.092
                g.cyl('alum',x,N+.146,1.421,.019,.753,10)
                for z in (1.081,1.736):
                    g.rod('metal',(x,N+.145,z),(x,N-.071,z),.014,8)
    slab(g,'stone',a+.011,b-.011,N+.053,N+.114,3.906,3.995)
    g.box('一中·窗内暗',(a+b)/2,N+.029,3.367,2.275,.078,.53)
    label(col,'风华苑  /  校园超市 · 橱窗字','校园超市',24.976,N+.116,3.367,
          2.139,.484,'一中·超市字',pi,.103,'hei')
    # Shallow older glass canopy with exposed cantilevers.
    for i in range(6):
        x=20.687+1.456*i
        g.box('steel',x,N+.635,4.057,.075,1.309,.107)
        g.rod(EDGE,(x,N+.026,3.831),(x,N+.924,4.037),.026,8)
        g.base('metal',x,N+.028,3.791,.123,.064,.311)
        if i<5:g.base('wg_curtain',x+.728,N+.629,4.111,1.443,1.249,.029)
    g.box('steel',24.326,N+1.274,4.113,7.397,.062,.089)
    _end(g,col,'超市 · 花岗岩踏步、推拉门、挑臂玻璃雨篷')
    canvas='一中·超市帆布'
    edge='一中·超市收边'
    cx=24.787; r=4.063; y0=-158.756; y1=-154.448
    def arch(t):return 3.217-.632*t*t
    ts=[k/24 for k in range(-24,25)]
    ys=[y0+(y1-y0)*j/6 for j in range(7)]
    # A continuous green barrel roof, not a row of solid green blocks.
    _curve(g,canvas,[(cx+t*r,arch(t)-.022,arch(t)) for t in ts],y0,y1)
    for y in ys:
        _tube(g,'metal',[(cx+(r-.045)*t,y,arch(t)-.05) for t in ts],[.033]*len(ts),7)
        _tube(g,edge,[(cx+r*t,y,arch(t)+.001) for t in ts],[.012]*len(ts),6)
    # Scalloped valances at each end, with short radiused lobes.
    for d,y in ((1,y1),(-1,y0)):
        pieces=[]
        for i in range(40*6+1):
            f=i/240
            z=2.413+.049*(1-sin((i%6)*pi/6))
            pieces.append((cx+(2*f-1)*r,z,arch(2*f-1)-.008))
        _curve(g,canvas,pieces,*sorted((y+.018*d,y-.004*d)))
        _tube(g,edge,[(x,y+.017*d,z) for x,z,h in pieces],[.008]*len(pieces),6)
        g.box('metal',cx,y-d*.042,2.483,8.073,.044,.033)
    for side in (-1,1):
        xp=cx+side*(r-.071)
        g.base(edge,xp+side*.069,(y0+y1)/2,2.415,.028,y1-y0-.007,.16)
        for i,y in enumerate(ys):
            z=.195 if y<-157.69 else (.099 if y<-157.369 else PAVE)
            g.base('metal',xp,y,z+.053,.052,.052,2.491-z)
            g.base('steel',xp+.002,y,z,.075,.088,.061)
            for level in (.481,2.27):
                g.box('trim',xp,y,level,.076,.074,.092)
            if i:
                for sign in (-1,1):
                    q=xp+side*(.048+.016*sign)
                    g.rod('trim',(q,ys[i-1],1.371+sign*.919),(q,y,1.371-sign*.919),.019,6)
                yy=(y+ys[i-1])*.5
                g.rod('metal',(xp,yy,1.371),(xp+side*.097,yy,1.371),.032,10)
    _end(g,col,'超市 · 绿帆布拱棚、花边、折叠侧架与销轴')


def _forecourt(g,col):
    # Only the strip of red paving between the teaching lane and the dining hall.
    slab(g,'一中·红砖铺地',19.779,104.239,N,-142.8,-.006,PAVE)
    for left,right in ((19.73,37.172),(57.711,104.279)):
        slab(g,'stone',left,right,-143.136,-142.916,.004,.071)
        pieces=round((right-left)/1.09)
        length=(right-left)/pieces
        for j in range(pieces):
            g.base('一中·广场边',left+(j+.5)*length,-143.014,.071,length-.008,.204,.021)
    light(g,35.904,-143.726)
    for x in (31.393,31.929):sphere_stop(g,x,-143.439)
    for x in (21.46,59.28,82.914,101.45):drain(g,x,-143.499)
    for x,y in ((24.682,-151.344),(33.183,-144.023),(68.33,-145.816),(90.161,-152.328)):
        g.cyl('stone',x,y,.01,.399,.011,20)
        g.cyl('一中·排水',x,y,.016,.341,.008,20)
        g.cyl('metal',x,y,.021,.323,.005,20)
        for side in (-1,1):g.base('steel',x+side*.211,y,.023,.022,.065,.004)
    _end(g,col,'铺地 · 红砖、路缘、球墩、井篦与双臂灯')


def build(parent):
    col=group(parent,'风华苑',*CENTRE[:2])
    g=Geo()
    _body(g,col)
    _entry(g,col)
    _roof(g,col)
    _pipework(g,col)
    _market(g,group(col,'校园超市',24.82,-156.71))
    _forecourt(g,group(parent,'餐厅北侧铺地',61.91,-147.31))
