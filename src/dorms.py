"""郸城县第一高级中学北区的两组学生公寓。

局部米制坐标。依据建筑端墙照片、西看台全景、航拍和冬季屋面投影。
两组各三排，东端围合两座小院。层高、遮挡面和院内陈设为外观推断。
"""
from dc import *
from math import pi, sin, cos, tau
import random
from north_parts import bevel_box, ring, tube
import north_ac
from north_yard import bed as _bed, yard


WEST = 37.9
BAY = 7.4
EAST = WEST + 8 * BAY
END = 109.4
DEPTH = 9.20                # 中线至窗墙边
PITCH = 38.55
Y = [277.70 + i * PITCH for i in range(6)]
# 以冬季影像的进深和楼间距定标，四幅地面斜视照片交叉复核。
# 见 尺度校核/photo_fit.py。楼层标高按照片拟合值取整，未经实测。
FLOORS = (.25, 4., 7.6, 11.2, 14.8, 18.4)
ROOF = 22.
TOP = 23.60
NAME_Y = 4.115-DEPTH
NUMBER_Z = 9.40
NAME_STEP = 3.55
STAIR = WEST + BAY * 2.25
GLASS = ('glass', 'glass2', 'ds_smoke', 'ds_smoke', 'glass', 'ds_fog')


def _materials():
    north_ac.finishes()
    for key, col, rough, metal, grain in [
        ('ds_oxide', '904D41', .75, 0, .46),
        ('ds_lower', '793C31', .78, 0, .36),
        ('ds_trim', '844036', .68, 0, .2),
        ('ds_smoke', '4F6167', .22, .19, 0),
        ('ds_fog', '788B8E', .28, .10, 0),
        ('ds_frame', 'D2D0CB', .37, .39, .16),
        ('ds_fan', '656C69', .42, .16, .15),
        ('ds_dark', '1F2726', .87, .01, 0),
        ('ds_door', 'DDD8C9', .52, .18, .14),
        ('ds_backdoor', '357990', .43, .12, .15),
        ('ds_window', 'BCC3BF', .43, .32, .09),
        ('ds_joint', '6A4439', .74, .01, .06),
        ('ds_shadow', 'A59887', .77, .01, .06),
        ('ds_steel', '728081', .34, .58, .11),
        ('ds_stripe', '48474A', .63, .1, 0),
        ('ds_walk', 'BEAFA0', .81, 0, .46),
        ('ds_porch', 'D4CEC3', .68, 0, .48),
        ('ds_blue', '497C96', .52, .1, .1),
    ]:
        mat(key, col, rough, metal, grain)


def _side(g, m, x, out, z, w, d, h):
    """一排楼的局部南向窗墙，out 沿立面的外法线递增。"""
    g.box(m, x, -DEPTH - out, z, w, d, h)


def _guard(g,x,plane,bottom,width,height):
    """首层局部斜撑防护栏，按西南角实景的单向斜条和外围框估读。"""
    y = -DEPTH-plane-.023
    for side in (-1,1):
        g.box('ds_frame',x+side*(width-.032)/2,y,bottom+height/2,.032,.034,height)
        g.box('ds_frame',x,y,bottom+height/2+side*(height-.032)/2,width-.064,.034,.032)
    for j in range(-6,9):
        xa = .204*j
        low = max(0.,-xa/.486)
        high = min(height,(width-xa)/.486)
        if high-low < .08:
            continue
        p = (x-width/2+xa+low*.486,y,bottom+low)
        q = (x-width/2+xa+high*.486,y,bottom+high)
        g.rod('ds_frame',p,q,.010,6)


def _window(g,rng,x,start,width,bottom,height,narrow,ground,top,guard=False):
    center = bottom+height/2
    plane = start-.139
    frame = .040 if narrow else .048
    clear = width-2*frame
    _side(g,'ds_dark',x,plane-.086,center,width+.020,.022,height+.009)
    for j in (-1,1):
        _side(g,'alum',x+j*(width-frame)/2,plane,center,frame,.092,height)
        _side(g,'ds_frame',x,plane,center+j*(height-frame)/2,clear,.092,frame)
    if narrow:
        # 窄扇的玻璃、窗扇、执手绕同一竖铰链转动。
        a = rng.choice((0.,0.,0.,-.51,.39,-.32)) if not ground else 0.
        hinge = (1 if a>0 else -1)*clear/2
        size = clear-.0024
        h = height-2*frame-.002
        def sash(m,u,v,z,w,d,hh):
            g.box(m,x+hinge+(u-hinge)*cos(a)-v*sin(a),
                  -DEPTH-plane+(u-hinge)*sin(a)+v*cos(a),z,w,d,hh,a)
        sash(rng.choice(GLASS),0,0,center,size-.044,.021,h-.047)
        for k in (-1,1):
            sash('ds_window',k*(size-.028)/2,0,center,.028,.044,h)
            sash('ds_window',0,0,center+k*(h-.028)/2,size-.056,.044,.028)
        if a:
            for k in (-1,1):
                g.cyl('ds_steel',x+hinge,-DEPTH-plane-.017,center+k*h*.393,.013,.091,6)
            sash('ds_steel',-hinge*.937,-.029,center-.103,.015,.023,.115)
    else:
        cross = bottom+height-.522
        upper_h = bottom+height-frame-cross-.027
        _side(g,rng.choice(('ds_fog','ds_smoke','glass2')),x,plane-.009,
              cross+.027+upper_h/2,clear+.012,.024,upper_h)
        _side(g,'alum',x,plane+.012,cross,clear,.083,.054)
        lower_h = cross-bottom-frame-.027
        lower_z = bottom+frame+lower_h/2
        opening = rng.choice((0.,0.,0.,0.,0.,.136,.293,.47,.594)) if not ground else 0.
        shifted = rng.choice((-1,1))
        for k in (-1,1):
            width_leaf = clear/2+.012
            cx = x+k*(clear-width_leaf)/2
            if k==shifted:
                cx -= k*opening
            depth = plane+.022*k
            _side(g,rng.choice(GLASS),cx,depth,lower_z,width_leaf-.048,.018,lower_h-.055)
            for s in (-1,1):
                _side(g,'ds_window',cx+s*(width_leaf-.03)/2,depth,
                      lower_z,.03,.034,lower_h-.0025)
                _side(g,'ds_window',cx,depth,lower_z+s*(lower_h/2-.01625),
                      width_leaf-.06,.034,.03)
            if k==1:
                _side(g,'ds_steel',cx+width_leaf/2-.017,depth+.020,
                      lower_z-.118,.013,.011,.105)
        if ground and guard:
            _guard(g,x,start,bottom,width,height-.52)
        if not top:
            # 红色过梁略退进，周边留在阴影里的细缝，避免窗顶出现悬浮黑线。
            _side(g,'ds_joint',x,start+.004,bottom+height+.164,width,.014,.32)
            _side(g,'ds_trim',x,start+.014,bottom+height+.158,width-.033,.019,.284)
    sill = 'cap' if top or narrow else 'ds_trim'
    _side(g,sill,x,start-.062,bottom-.019,width+.027,.237,.044)
    _side(g,'ds_window' if top or narrow else 'ds_joint',
          x,start+.049,bottom-.043,width+.012,.018,.011)


def _lobby(g,x):
    """院内次入口，首层两扇窄窗让位给灰色门前平台和蓝色门框。"""
    _side(g,'ds_lower',x,-.139,3.534,2.88,.455,.932)
    _side(g,'ds_dark',x,-.252,1.659,2.875,.106,2.818)
    for s in (-1,1):
        _side(g,'ds_lower',x+s*1.352,-.037,1.659,.176,.29,2.818)
        _side(g,'ds_backdoor',x+s*1.216,-.093,1.659,.096,.171,2.818)
        _side(g,'teal',x+s*.581,-.102,1.424,1.142,.048,2.299)
        _side(g,'ds_steel',x+s*.582,-.07,.441,1.102,.044,.274)
        _side(g,'ds_blue',x+s*.038,-.056,1.426,.072,.055,2.352)
        _side(g,'metal',x+s*.155,.042,1.416,.038,.036,.724)
        for h in (1.117,1.714):
            g.rod('metal',(x+s*.155,-DEPTH+.095,h),(x+s*.155,-DEPTH-.047,h),.015,7)
    _side(g,'ds_backdoor',x,-.03,2.622,2.343,.124,.082)
    _side(g,'glass',x,-.099,2.849,2.344,.042,.372)
    _side(g,'ds_backdoor',x,-.061,3.049,2.391,.124,.057)
    _side(g,'stone',x,.8075,.125,4.764,1.245,.25)
    _side(g,'ds_porch',x,1.582,.069,4.79,.304,.138)
    for s in (-1,1):
        _side(g,'ds_steel',x,.854+s*.501,.252,4.691,.012,.006)


def _half_bay(g,rng,x,left,single,door,guard):
    width = BAY*.5
    whole = 2.26
    inner = width-whole
    side = 1 if left else -1
    main_x = x-side*inner/2
    slot_x = x+side*whole/2
    for floor,z in enumerate(FLOORS):
        top = floor==5
        ground = floor==0
        z1 = ROOF-.136 if top else FLOORS[floor+1]
        for narrow,cx,w in ((False,main_x,whole),(True,slot_x,inner)):
            if ground and narrow and door:
                continue
            face = 'ds_lower' if ground else 'wall' if top or narrow else 'ds_oxide'
            off = 0 if top else (-.115 if narrow else .067)
            window_w = .55 if narrow else 1.612
            window_h = 1.56 if narrow else 2.016
            lo = z+(1.163 if narrow else .942)
            hi = lo+window_h
            # 四块实体窗间墙围合洞口。上亮和活动扇分别前后错开。
            thickness = .366+off
            mid = off-thickness/2
            _side(g,face,cx,mid,(z+lo)/2,w,thickness,lo-z)
            _side(g,face,cx,mid,(z1+hi)/2,w,thickness,z1-hi)
            for j in (-1,1):
                _side(g,face,cx+j*(window_w+w)/4,mid,
                      (lo+hi)/2,(w-window_w)/2,thickness,window_h)
            _window(g,rng,cx,off,window_w,lo,window_h,narrow,ground,top,guard)
            if not narrow and not top and not ground:
                _side(g,'ds_joint',cx,off+.001,z+.034,w-.011,.006,.013)
        if not ground and (left or single):
            sx = slot_x if single else slot_x+inner/2
            span = (1 if single else 2)*inner-.026
            _side(g,'wall',sx,.089,z-.038,span,.637,.104)
            _side(g,'ds_shadow',sx,.367,z-.089,span-.063,.018,.012)
            _side(g,'cap',sx,.398,z-.006,span+.009,.029,.037)
    # 每单元窗间实墙在六层以上收成米白竖向压条。
    edge = x-side*width/2
    if WEST+.05<edge<EAST-.05 and left:
        _side(g,'ivory',edge,.0595,(TOP+FLOORS[-1])*.5+.005,.167,.119,TOP-FLOORS[-1]-.014)
        _side(g,'cap',edge,.061,TOP+.037,.192,.166,.067)


def _rooms(index,n,seed,door=False):
    g = Geo()
    rng = random.Random(seed)
    for j in range(index,index+n):
        x = WEST+(j+.5)*BAY/2
        _half_bay(g,rng,x,not j%2,n==1,door,j in (0,5,14))
    if door:
        _lobby(g,WEST+2.5*BAY)
    return g


def _vent_cap(g,x,y):
    """既有短风帽细化为套管、外翻压圈、防雨罩和四根撑片。"""
    z=ROOF
    bevel_box(g,'stone',x,y,z+.072,.465,.474,.156,.011)
    g.cyl('ds_steel',x,y,z+.184,.179,.073,12,.124)
    g.cyl('trim',x,y,z+.337,.094,.331,12)
    for a in range(4):
        t=tau*a/4
        u,v=cos(t),sin(t)
        g.cyl('ds_steel',x+.135*u,y+.135*v,z+.176,.013,.051,6)
        g.box('ds_steel',x+.093*u,y+.093*v,z+.531,.014,.025,.113,t)
    g.cyl('ds_steel',x,y,z+.469,.102,.046,12)
    g.cyl('ds_vent',x,y,z+.505,.082,.016,12)
    g.cyl('ds_frame',x,y,z+.591,.173,.034,12)
    g.cyl('trim',x,y,z+.641,.174,.076,12,.052)
    g.cyl('ds_grille',x,y,z+.679,.053,.014,12)


def _shell():
    g = Geo()
    length = EAST - WEST
    x = (WEST + EAST) / 2
    g.base('stone', x-.045, 0, 0, length + .09, 2 * DEPTH + .37, .25)
    # 内层体块提供压暗的洞口背板，外表面均由分层窗墙构成。
    g.base('ds_lower', x + .18, 0, .25, length - .36, 2 * (DEPTH - .366), ROOF - .386)
    g.base('roof', x, 0, ROOF - .136, length, 2 * DEPTH-.022, .136)
    for k in (-1, 1):
        g.base('wall', x, k * (DEPTH - .112), ROOF, length, .224, TOP - ROOF)
        g.base('cap', x, k * (DEPTH - .114), TOP, length, .29, .073)
        g.base('cap', x+.116, k * (DEPTH - .267), ROOF, length-.232, .086, .19)
    g.base('wall', WEST + .108, 0, ROOF, .216, 2 * DEPTH - .448, TOP - ROOF)
    g.base('cap', WEST + .103, 0, TOP, .277, 2 * DEPTH - .518, .073)
    # 女儿墙内防水反坎、金属压条、伸缩分缝。
    for s in (-1,1):
        g.box('ds_steel',x+.12,s*(DEPTH-.304),ROOF+.178,length-.27,.034,.042)
        g.box('ds_frame',x,s*(DEPTH+.025),TOP-.032,length-.03,.022,.087)
        for j in range(1,16):
            xx=WEST+j*BAY*.5
            g.box('ds_shadow',xx,s*(DEPTH-.114),TOP+.075,.010,.284,.009)
    # 中脊处沿两侧铺设搭接卷材。横向伸缩缝，搭口细线和帽座错开排水篦子。
    for j in range(1,8):
        g.base('seam',WEST+BAY*j,0,ROOF,.042,2*DEPTH-.66,.012)
    g.base('seam',x,0,ROOF-.003,length-.46,.052,.018)
    for k in (-1,1):
        for i in range(1,9):
            g.base('seam',x+.106,k*i*.976,ROOF-.008,length-.282,.014,.013)
        for j in (0,1,3,4,5,6):
            _vent_cap(g,WEST+BAY*(j+.5)-.672,k*(DEPTH-.835))
    return g


def _west_door(g,p,width,small=False):
    """白色对开门、北端蓝门，两侧见西山墙楼号特写。"""
    m = 'ds_backdoor' if small else 'ds_door'
    high = 2.572 if small else 2.71
    clear = width-.131
    # 洞口的压口、两层门框和门后暗缝，均嵌在首层实体墙内。
    g.base('ds_dark',WEST+.174,p,.25,.049,width+.038,high-.239)
    for k in (-1,1):
        g.base(m,WEST+.028,p+k*(width/2-.031),.251,.157,.073,high-.251)
        g.base(m,WEST-.025,p+k*(width/2+.011),.256,.046,.043,high-.222)
    g.box(m,WEST+.027,p,high-.03,.159,width-.118,.069)
    g.box(m,WEST-.028,p,high+.01,.052,width+.062,.053)
    leaves = [(p,clear-.010)] if small else [(p+k*clear/4,clear/2-.009) for k in (-1,1)]
    for cy,w in leaves:
        bevel_box(g,m,WEST+.017,cy,(high+.205)*.5,.062,w,high-.349,.005)
        # 门扇下部的防踢片与三道合页。
        g.box('ds_blue' if small else 'ds_porch',WEST-.016,cy,.426,.009,w-.058,.198)
        sign = -1 if cy<=p else 1
        hinge = cy+sign*(w/2+.002)
        for z in (.622,high-.791,high-.276):
            g.cyl('ds_steel',WEST-.021,hinge,z,.014,.134,8)
        if small:
            dy=cy+w/2-.104
            g.box('steel',WEST-.025,dy,1.264,.026,.061,.193)
            tube(g,'metal',[(WEST-.029,dy,1.307),(WEST-.091,dy,1.307),
                            (WEST-.105,dy-.018,1.307),(WEST-.105,dy-.148,1.307)],.012,7)
        else:
            dy=p+sign*.112
            for dz in (-.123,.123):
                g.box('ds_shadow',WEST-.028,dy,1.384+dz,.036,.056,.057)
            tube(g,'ds_steel',[(WEST-.034,dy,1.261),(WEST-.081,dy,1.261),
                                (WEST-.094,dy,1.274),(WEST-.094,dy,1.494),
                                (WEST-.081,dy,1.507),(WEST-.034,dy,1.507)],.015,8)
    if small:
        g.box('trim',WEST-.411,p,high+.351,.87,width+.486,.072)
        g.box('ds_steel',WEST-.849,p,high+.342,.029,width+.508,.104)
        for k in (-1,1):
            dy=p+k*(width/2+.115)
            g.rod('ds_steel',(WEST-.014,dy,high+.149),(WEST-.499,dy,high+.319),.023,6)
    else:
        # 无法辨清牌面，保留托框、磨砂面板及侧边小牌的体量。
        g.box('ds_steel',WEST-.037,p,high+.459,.087,width+.688,.543)
        g.box('ds_shadow',WEST-.081,p,high+.459,.029,width+.598,.464)
        g.box('ds_frame',WEST-.024,p-width/2-.391,high-.441,.047,.321,.236)
        for a in (-1,1):
            for b in (-1,1):
                q=p+a*(width/2+.252)
                hz=high+.459+.188*b
                g.rod('metal',(WEST-.09,q,hz),(WEST-.103,q,hz),.011,7)
        g.rod('ds_steel',(WEST-.054,p-.064,1.21),(WEST-.010,p-.064,1.21),.023,8)
        g.box('ds_steel',WEST-.075,p,high+.065,.229,width+.147,.043)
    # 门前散水处留有两级，止滑条沿横向连续铺设。
    w=width+.558
    g.base('stone',WEST-.409,p,.000,.638,w,.250)
    g.base('concrete',WEST-.901,p,.000,.346,w,.126)
    g.box('ds_steel',WEST-.048,p,.258,.246,width-.039,.023)
    for d,h in ((.728,.25),(1.074,.126)):
        for off in (.045,.088):
            g.box('ds_shadow',WEST-d+off,p,h+.0008,.015,w-.071,.0048)
    return high


def _west_end():
    g = Geo()
    # 每个首层门洞由左右两边的实墙和过梁围合。
    gap = 1.63
    wn = DEPTH-gap/2-.366
    for sign in (-1,1):
        p = sign*(DEPTH-.366+gap/2)/2
        small = sign>0
        cy,w = (7.815,1.114) if small else (NAME_Y,1.908)
        high = _west_door(g,cy,w,small)
        for y0,y1 in ((p-wn/2,cy-w/2),(cy+w/2,p+wn/2)):
            g.base('ds_lower',WEST+.116,(y0+y1)/2,.25,.249,y1-y0,FLOORS[1]-.25)
        g.base('ds_lower',WEST+.116,cy,high,.249,w,FLOORS[1]-high)
        g.base('wall',WEST+.116,p,FLOORS[1],.249,wn,ROOF-.136-FLOORS[1])
        # 端墙浅饰面延伸到转角，遮住窗墙在山墙一侧露出的赭红色剖口。
        g.base('wall',WEST-.00425,sign*(DEPTH-.183),FLOORS[1],
               .0085,.366,ROOF-.136-FLOORS[1])
        for z in (*FLOORS[1:],ROOF):
            for dz in (.066,.483):
                g.box('ds_stripe',WEST-.015,p+sign*.175,z+dz,.036,wn+.338,.032)
                if z<ROOF:
                    g.box('ds_stripe',WEST+.084,sign*(gap/2-.002),
                          z+dz,.182,.021,.030)
    # 端墙窗带中交替的固定亮窗和可移下扇，玻璃、窗框和墙后暗层分开。
    bottom=.93
    top=ROOF-.37
    span=(top-bottom)/6
    g.base('wall',WEST+.177,0,top,.356,gap,.234)
    g.base('ds_lower',WEST+.171,0,.25,.359,gap,bottom-.25)
    g.base('ds_dark',WEST+.312,0,bottom,.042,gap+.052,top-bottom)
    for p in (-.78,.78):
        g.base('ds_window',WEST+.183,p,bottom,.111,.071,top-bottom)
    for i in range(6):
        z=bottom+span*i
        split=z+1.59
        g.box('ds_frame',WEST+.183,0,z,.107,gap-.053,.071)
        g.box('ds_frame',WEST+.185,0,split,.102,gap-.047,.083)
        g.box('ds_steel',WEST+.193,0,split+.068,.044,gap-.066,.016)
        g.box('ds_frame',WEST+.163,0,(split+z+span)/2,.083,.058,span-1.59-.076)
        for k in (-1,1):
            g.box(('glass3','glass','teal','glass2')[(2*i+k//2)%4],
                  WEST+.214,k*.373,(split+z+span)/2,.028,.721,span-1.59-.066)
            offset=(.0,.274,.318,.0,.359,.148)[i] if k<0 else 0.
            x = WEST+.178+k*.023
            y = k*.366+offset
            g.box(GLASS[(i+k)%len(GLASS)],x,y,z+.795,.021,.687,1.454)
            for q in (-1,1):
                g.box('ds_window',x,y+q*.354,z+.795,.041,.032,1.511)
                g.box('ds_window',x,y,z+.795+q*.737,.041,.676,.037)
    g.box('alum',WEST+.174,0,top-.026,.101,gap-.053,.062)
    g.box('cap',WEST+.065,0,bottom-.035,.321,gap+.083,.081)
    # 楼号圆圈为有截面的连续金属杆，文字仍是分开的对象。
    ring(g,'brass',(WEST-.043,NAME_Y,NUMBER_Z),(0,1,0),(0,0,1),.595,.040,48,8)
    return g


def _roof_portal(g,x,y,sign,w):
    """屋面出口带反坎、泛水、雨披、锁舌和两侧贴脸。"""
    def yy(t):
        return y+sign*t
    g.base('stone',x,yy(.138),ROOF-.006,w+.246,.504,.124)
    g.base('steel',x,yy(.019),ROOF+.108,w,.064,2.102)
    bevel_box(g,'grey',x,yy(.062),ROOF+1.151,w-.111,.048,2.036,.005)
    for k in (-1,1):
        g.base('ds_steel',x+k*(w/2-.02),yy(.056),ROOF+.117,.057,.095,2.12)
        g.cyl('ds_steel',x+w/2-.047,yy(.09),ROOF+1.079+.708*k,.014,.101,7)
    g.box('trim',x,yy(.09),ROOF+2.247,w+.154,.271,.032)
    g.box('ds_steel',x,yy(.22),ROOF+2.227,w+.144,.022,.048)
    hx=x-w/2+.132
    g.box('ds_steel',hx,yy(.089),ROOF+1.085,.063,.015,.166)
    tube(g,'metal',[(hx,yy(.088),ROOF+1.11),(hx,yy(.154),ROOF+1.11),
                    (hx+.015,yy(.17),ROOF+1.11),(hx+.141,yy(.17),ROOF+1.11)],.012,8)
    # 下部百叶板用有实际外挑的折片，保持板后暗缝。
    g.box('ds_vent',x,yy(.087),ROOF+.422,w*.504,.014,.286)
    for i in range(7):
        z=ROOF+.311+.037*i
        pts=[(x+k*w*.254,yy(.091 if dz>0 else .111),z+dz)
             for k,dz in ((-1,-.013),(1,-.013),(1,.013),(-1,.013))]
        g.face('ds_grille',pts if sign<0 else pts[::-1])


def _porch(g,x,outer):
    """门前平台与挑檐，北外墙首层靠绿带，改为窗下墙。"""
    width=BAY/2
    if outer:
        _side(g,'stone',x,.285,.125,width,.200,.25)
        _side(g,'ds_lower',x,.002,2.125,width,.736,3.75)
        for k in (-1,1):
            _side(g,'glass',x+k*.531,.385,2.036,1.055,.062,2.175)
            _side(g,'ds_fog',x+k*.531,.421,2.878,1.047,.024,.474)
        for k in (-1,0,1):
            _side(g,'alum',x+k*1.06,.441,2.036,.068,.077,2.222)
        for z in (.951,2.653,3.12):
            _side(g,'ds_frame',x,.453,z,2.195,.082,.064)
        _side(g,'cap',x,.438,.881,2.306,.194,.091)
        return
    # 砖垛的两端也有勒脚，平台内侧接到主体的散水基座。
    _side(g,'stone',x,.255,.125,3.12,.140,.25)
    for k in (-1,1):
        _side(g,'stone',x+k*1.705,.342,.125,.29,.314,.25)
    # 门扇退在砖垛内，外包铝框分出上亮和中缝。
    _side(g,'ds_lower',x,.064,3.458,width,.86,1.084)
    _side(g,'ds_dark',x,.167,1.579,2.59,.167,2.664)
    for k in (-1,1):
        _side(g,'ds_lower',x+k*1.563,.064,1.583,.574,.86,2.666)
        _side(g,'ds_steel',x+k*1.229,.386,1.575,.096,.127,2.659)
        _side(g,'teal',x+k*.607,.355,1.439,1.142,.067,2.313)
        _side(g,'ds_steel',x+k*.607,.386,.381,1.116,.038,.16)
        for dx in (.039,1.162):
            _side(g,'ds_window',x+k*dx,.387,1.438,.045,.076,2.348)
        for z in (.296,2.58):
            _side(g,'ds_frame',x+k*.604,.391,z,1.091,.072,.053)
        for z in (.535,2.34):
            g.cyl('ds_steel',x+k*1.181,-DEPTH-.422,z,.019,.142,7)
        _side(g,'glass2',x+k*.607,.382,2.769,1.183,.054,.263)
        # 拉手回弯贴到玻璃门的金属底座。
        hx=x+k*.148
        for z in (1.135,1.763):
            _side(g,'ds_steel',hx,.391,z,.061,.025,.084)
        tube(g,'metal',[(hx,-DEPTH-.398,1.135),(hx,-DEPTH-.484,1.135),
                        (hx,-DEPTH-.501,1.158),(hx,-DEPTH-.501,1.741),
                        (hx,-DEPTH-.484,1.763),(hx,-DEPTH-.398,1.763)],.017,8)
    _side(g,'ds_frame',x,.414,2.766,.067,.091,.288)
    for z in (2.623,2.89):
        _side(g,'ds_frame',x,.407,z,2.406,.095,.063)
    _side(g,'trim',x,1.02,3.145,3.61,1.31,.13)
    _side(g,'ds_frame',x,1.076,3.218,3.641,1.294,.034)
    _side(g,'ds_steel',x,1.707,3.174,3.656,.038,.112)
    _side(g,'ds_stripe',x,1.606,3.079,3.566,.026,.012)
    for k in (-1,1):
        _side(g,'ds_steel',x+k*1.774,1.097,3.079,.034,1.231,.067)
        g.cyl('ds_steel',x+k*.689,-DEPTH-1.037,3.073,.126,.028,12)
        g.cyl('light',x+k*.689,-DEPTH-1.037,3.056,.105,.014,12)
    _side(g,'stone',x,1.065,.125,3.12,1.48,.25)
    _side(g,'concrete',x,1.98,.061,3.12,.35,.122)
    _side(g,'ds_steel',x,.404,.257,2.445,.183,.018)
    for z,o in ((.25,1.805),(.122,2.155)):
        for off in (.049,.093):
            _side(g,'ds_shadow',x,o-off,z+.001,3.052,.018,.005)
    # 端头和灯下扁支撑均与挑板连接。
    for k in (-1,1):
        _side(g,'ds_steel',x+k*1.636,.792,3.058,.064,.677,.078)


def _stair(outer=False):
    """西段两开间后的楼梯塔。两侧包板夹住半层穿插的高窗。"""
    g = Geo()
    x = STAIR
    w = BAY/2
    _porch(g,x,outer)
    retreat=.116 if outer else 0.
    def face(m,dx,t,z,width,depth,height):
        _side(g,m,x+dx,t-retreat,z,width,depth,height)
    # 首层以上的浅灰复合板和细框窗。每两扇分格和层高相应。
    _side(g,'grey',x,.024-retreat/2,12.996,w,.784-retreat,17.992)
    face('ds_dark',0,.42,13.876,1.93,.042,19.733)
    for s in (-1,1):
        face('trim',s*1.377,.405,14.55,.933,.501,21.076)
        face('ds_frame',s*.918,.532,13.919,.058,.259,19.752)
        face('ds_steel',s*1.811,.654,14.533,.025,.022,20.986)
        for z in FLOORS[2:]+(ROOF,):
            face('ds_steel',s*1.377,.656,z,.842,.01,.012)
    for j in range(11):
        z = 4.02+j*1.795
        face('alum',0,.531,z,1.845,.121,.083 if j%2 else .124)
        for k in (-1,1):
            face(('glass2','teal','glass','ds_smoke','glass3')[(j+k)%5],
                 k*.45,.463,z+.893,.877,.052,1.734)
        face('ds_window',0,.524,z+.897,.058,.078,1.724)
        if not j%2:
            face('ds_frame',0,.51,z+1.334,1.784,.069,.041)
            for k in (-1,1):
                face('ds_window',k*.451,.495,z+1.54,.826,.031,.334)
                face(('ds_smoke','glass')[(j//2+(k+1)//2)%2],
                     k*.451,.515,z+1.54,.754,.024,.263)
    face('trim',0,.518,4.036,1.838,.293,.116)
    face('grey',0,.425,24.263,w-.008,.42,1.15)
    face('ds_steel',0,.54,23.713,1.824,.143,.066)
    # 楼梯塔、卷材顶和屋面出口。
    y = -DEPTH+3.72
    g.base('wall',x,y,ROOF-.062,w+.023,8.258,2.792)
    g.base('roof',x,y,ROOF+2.73,w+.16,8.41,.104)
    for dx in (-1,1):
        g.base('cap',x+dx*(w/2+.03),y,ROOF+2.831,.118,8.47,.129)
        g.base('trim',x+dx*(w/2+.04),y+.195,ROOF-.004,.104,7.79,.225)
        g.base('ds_steel',x+dx*(w/2+.079),y+.192,ROOF+.204,.056,7.803,.044)
    for dy in (-1,1):
        g.base('cap',x,y+dy*4.18,ROOF+2.831,w-.062,.105,.129)
    for j in (-1,0,1):
        g.box('seam',x,y+j*1.939,ROOF+2.836,w-.098,.034,.011)
    _roof_portal(g,x,y+4.129,1,1.319)
    return g


LINK_WEST = 99.9
END_DEPTH = 7.31


def _glass_grid(g,side,start,cy,span,n,floor,phase,door=False):
    """东翼及连楼的多联窗。带上亮窗、错层压条、侧壁和窗台滴水。"""
    z=FLOORS[floor]
    h=2.44 if door else 2.18
    sill=z+(.02 if door else .79)
    pane=span/n
    def pos(d):
        return start+side*d
    g.box('ds_dark',pos(.011),cy,sill+h/2,.047,span+.084,h+.122)
    for j in range(n):
        py=cy-span*.5+(j+.5)*pane
        color=GLASS[(phase+floor*5+j*2+(j>1))%len(GLASS)]
        depth=.057+.017*(j%2)
        g.box('teal' if door and j in (1,2) else color,pos(depth),py,
              sill+(h-.39)/2,.027,pane-.031,h-.402)
        g.box('ds_fog' if (phase+j+floor)%5 else 'glass2',pos(.068),py,
              sill+h-.194,.024,pane-.044,.354)
        # 活动扇四周细边和窗锁，有规律地在固定窗之间换向。
        if not door and j==(phase+floor)%n:
            for k in (-1,1):
                g.box('ds_window',pos(.09),py+k*(pane/2-.056),
                      sill+(h-.39)/2,.049,.034,h-.467)
                g.box('ds_window',pos(.091),py,sill+(h-.39)/2+k*(h-.504)/2,
                      .045,pane-.143,.036)
            g.box('ds_steel',pos(.123),py+pane/2-.057,sill+.783,.026,.017,.119)
    for j in range(n+1):
        g.box('alum',pos(.106),cy-span*.5+j*pane,sill+h/2,.084,.056,h)
    for dz in (.022,h-.39,h-.024):
        g.box('alum',pos(.114),cy,sill+dz,.105,span+.088,.059)
    for k in (-1,1):
        g.box('ivory' if floor else 'ds_trim',pos(.051),cy+k*(span/2+.076),
              sill+h/2,.129,.091,h+.156)
        g.box('ds_frame',pos(.123),cy+k*(span/2+.049),sill+h/2,.072,.025,h+.078)
    if not door:
        g.box('cap',pos(.126),cy,sill-.062,.248,span+.212,.084)
        g.box('ds_shadow',pos(.225),cy,sill-.104,.016,span+.152,.013)
        g.box('ds_frame',pos(.084),cy,sill+h+.041,.186,span+.215,.047)
    else:
        for k in (-1,1):
            g.box('ds_steel',pos(.078),cy+k*pane/2,sill+.173,.066,pane-.075,.274)
            hy=cy+k*.148
            for dz in (.862,1.444):
                g.box('ds_steel',pos(.084),hy,sill+dz,.063,.078,.091)
            tube(g,'metal',[(pos(.104),hy,sill+.862),(pos(.198),hy,sill+.862),
                            (pos(.211),hy,sill+.876),(pos(.211),hy,sill+1.43),
                            (pos(.198),hy,sill+1.444),(pos(.104),hy,sill+1.444)],.018,8)
            for z in (sill+.314,sill+1.748):
                g.cyl('ds_steel',pos(.138),cy+k*(pane-.042),z,.014,.148,8)


def _east_body():
    g = Geo()
    width = END-EAST
    mx = (EAST+END)/2
    for m, z, h in [('stone', 0, .25), ('ds_lower', .25, 3.75), ('wall', 4., ROOF-4.15)]:
        g.base(m, mx-.12, 0, z, width-.24, END_DEPTH*2, h)
    g.base('roof', mx, 0, ROOF-.15, width, END_DEPTH*2, .15)
    g.base('wall', END-.112, 0, ROOF, .224, END_DEPTH*2, TOP-ROOF)
    g.base('cap', END-.118, 0, TOP, .28, END_DEPTH*2, .073)
    for j in (-1, 1):
        # 连廊旁短墙与外窗端柱。
        cx = (LINK_WEST + EAST)/2
        g.base('wall', cx, j*(END_DEPTH-.109), ROOF, LINK_WEST-EAST, .218, TOP-ROOF)
        g.base('cap', cx, j*(END_DEPTH-.112), TOP, LINK_WEST-EAST, .286, .073)
        for floor in range(6):
            _glass_grid(g, 1, END-.241, j*4.66, 3.83, 4, floor, j*7)
        g.base('ivory', END-.129, j*2.25, .016, .29, .357, ROOF-.084)
        g.base('wall', END-.127, j*6.975, .016, .307, .62, ROOF-.084)
    # 东侧楼梯间窄竖窗。
    g.base('ds_stripe', END-.136, 0, .64, .247, 2.43, ROOF-.933)
    for f in range(12):
        h = (ROOF-1.066)/12
        g.base(('teal', 'glass', 'glass2')[f%3], END-.016, 0, .70 + f*h, .042, 2.35, h-.046)
        g.box('alum', END+.004, 0, .688 + f*h, .107, 2.4, .059)
    for dy in (-1.17, 0, 1.17):
        g.base('alum', END+.001, dy, .671, .086, .077, ROOF-1.02)
    # 校内建筑右端可见少量的折板和外露端壁。
    for j in (-1,1):
        g.base('wall', EAST+.087, j*(DEPTH+END_DEPTH)/2, 0,
               .174, DEPTH-END_DEPTH, TOP)
        g.base('cap', EAST+.104, j*(DEPTH+END_DEPTH+.034)/2, TOP,
               .208, DEPTH-END_DEPTH-.028, .073)
    return g


def _end_face(north=False):
    """最外排朝向餐厅与北路的一侧，有横向组合窗和端头小塔。"""
    g = Geo()
    y = -END_DEPTH
    cx = (LINK_WEST+END-.224)/2
    g.base('wall', cx, y+.113, ROOF, END-LINK_WEST-.224, .226, TOP-ROOF)
    g.base('cap', cx-.017, y+.113, TOP, END-LINK_WEST-.258, .287, .073)
    for j,z in enumerate(FLOORS):
        x = 100.48
        g.box('glass3', x, y-.027, z+1.782, 6.243, .088, 2.025)
        for k in range(6):
            p = x + (k-2.5)*1.022
            g.box(GLASS[(k+j)%len(GLASS)], p, y-.085, z+1.784, 1., .036, 1.942)
        for k in range(7):
            g.box('alum', x+(k-3)*1.022, y-.127, z+1.78, .058, .102, 2.021)
        for dh in (.811, 2.335, 2.768):
            g.box('alum', x, y-.118, z+dh, 6.195, .087, .057)
        g.box('wall', x, y-.177, z+.706, 6.48, .426, .104)
    # 东侧偏出的楼梯间，竖向玻璃窗带一直延伸至顶层。
    x, y = 106.92, -8.73
    g.base('wall', x, y+.71, 0, 4.944, 1.42, ROOF-.031)
    g.base('wall', x, y+1.926, ROOF-.031, 4.948, 3.899, TOP-ROOF+.086)
    g.base('roof', x, y+1.926, TOP+.055, 4.967, 3.91, .105)
    g.base('glass3', x+.762, y-.031, .9, 1.808, .061, ROOF-.39)
    for j in range(12):
        g.box('teal' if j%3 else 'glass', x+.762, y-.076, 1.79+j*1.784, 1.728, .034, 1.735)
        g.box('alum', x+.762, y-.129, .914+j*1.784, 1.765, .063, .059)
    for dx in (-.863,0,.863):
        g.base('alum', x+.762+dx, y-.121, .891, .063, .1, ROOF-.53)
    if north:
        g.v = [(x,-y,z) for x,y,z in g.v]
        g.f = [tuple(reversed(face)) for face in g.f]
    return g


def _roof_east():
    g = Geo()
    x, y = 94.67, 5.36
    g.base('wall', x, y, ROOF-.045, 4.146, 8.03, 2.455)
    g.base('roof', x, y, ROOF+2.41, 4.28, 8.165, .081)
    for j in (-1, 1):
        g.base('cap', x+j*2.085, y, ROOF+2.49, .111, 8.21, .127)
        g.base('cap', x, y+j*4.04, ROOF+2.49, 4.059, .142, .127)
    _roof_portal(g,x,y-4.015,-1,1.147)
    for k in (-1,1):
        g.base('trim',x+k*2.095,y-.075,ROOF,.112,7.823,.208)
        g.base('ds_steel',x+k*2.129,y-.071,ROOF+.19,.071,7.826,.045)
    for j in (-1,0,1):
        g.box('seam',x,y+j*1.926,ROOF+2.493,4.01,.034,.011)
    return g


def _link_pipe(g,x,y,s):
    """以中间边柱为基准贴设雨水管，靠门的侧面留出净空。"""
    xx=x+s*.134
    g.cyl('ds_pvc',xx,y,11.071,.055,21.416,10)
    g.cyl('ds_pvc',xx,y,21.811,.061,.1,10,.113)
    g.box('ds_pvc',x+s*.087,y,21.918,.212,.26,.158)
    g.box('ds_grille',x+s*.089,y,21.991,.233,.271,.038)
    g.box('ds_vent',x+s*.107,y,22.009,.144,.206,.013)
    for z in FLOORS:
        g.box('ds_frame',x+s*.083,y,z+.567,.145,.139,.041)
        g.cyl('ds_frame',xx,y,z+.57,.064,.068,10)
        g.cyl('ds_pvc',xx,y,z+.941,.060,.083,10)
    tube(g,'ds_pvc',[(xx,y,.363),(xx+s*.014,y,.31),
                     (xx+s*.11,y,.234),(xx+s*.148,y,.174)],.055,8)
    g.box('ds_steel',xx+s*.194,y,.027,.275,.361,.034)
    for k in range(-3,4):
        g.box('ds_frame',xx+s*.194,y+k*.044,.043,.226,.018,.011)


def _connector():
    """三排宿舍从东端相接，玻璃连楼采用共享网格。"""
    g=Geo()
    mx=(END+LINK_WEST)/2
    span=PITCH-2*END_DEPTH
    w=END-LINK_WEST
    for m,z,h in [('stone',0,.25),('ds_lower',.25,3.75),('wall',4.,ROOF-4.15)]:
        g.base(m,mx,0,z,w-.567,span,h)
    g.base('roof',mx,0,ROOF-.15,w,span,.15)
    for j in (-1,1):
        pos=mx+j*w*.5
        g.base('wall',pos-j*.112,0,ROOF,.224,span,TOP-ROOF)
        g.base('cap',pos-j*.115,0,TOP,.272,span,.073)
        g.base('trim',pos-j*.239,0,ROOF-.006,.063,span-.016,.201)
        g.base('ds_steel',pos-j*.263,0,ROOF+.172,.041,span-.024,.032)
        for q in range(5):
            py=(q-2)*(span-.656)/4
            g.base('wall',pos-j*.128,py,.013,.336,.65,ROOF-.072)
            for k in (-1,1):
                g.box('ds_shadow',pos+j*.039,py+k*.257,12.907,.017,.014,17.789)
        _link_pipe(g,pos,0,j)
        for floor,z in enumerate(FLOORS):
            for b in range(4):
                py=(b-1.5)*(span-.656)/4
                door=j==-1 and floor==0 and b==1
                _glass_grid(g,j,pos-j*.284,py,4.58,4,floor,b,door)
                if door:
                    g.base('stone',pos-.567,py,0,1.45,5.117,.25)
                    g.base('concrete',pos-1.472,py,0,.36,5.117,.126)
                    g.base('trim',pos-.832,py,3.226,2.01,5.149,.126)
                    g.box('ds_steel',pos-1.832,py,3.278,.073,5.154,.13)
                    for k in (-1,1):
                        g.box('ds_shadow',pos-1.207+k*.026,py,.251,.015,5.019,.005)
                        g.box('ds_shadow',pos-1.567+k*.026,py,.127,.015,5.019,.005)
                        g.cyl('ds_steel',pos-.842,py+k*1.3,3.216,.14,.032,14)
                        g.cyl('light',pos-.842,py+k*1.3,3.199,.109,.014,14)
                        g.box('ds_steel',pos-.857,py+k*2.512,3.2,1.647,.073,.084)
            g.box('ivory',pos-j*.181,0,z+3.183,.237,span-.646,.144)
            g.box('ds_shadow',pos-j*.065,0,z+3.132,.026,span-.667,.016)
    for i in range(-4,5):
        g.base('seam',mx+i*.973,0,ROOF-.007,.014,span-.021,.012)
    for p in (-.27,.27):
        g.base('seam', mx, p*span, ROOF, w-.53, .046, .015)
    return g


def _trees(col, i, yy, hedge_y, seed):
    rng = random.Random(seed)
    # 院内沿两侧墙下有树穴、低篱、及让出入口的硬质铺地。
    kind = 'green' if i%3 else 'lime'
    for x,w in [(42.57,10.02),(74.973,31.191)]:
        hedge(col,x,yy+hedge_y,w,.742,.69,.085,kind)
    # 一字形矮篱在入口附近分成两支，露出院景照片中可见的三角草坪。
    for s in (-1,1):
        for j in range(4):
            x=49.187+s*(1.612-.396*j)
            hedge(col,x,yy+hedge_y*(1.059-.477*j),.754,.892,
                  .654+.04*j,.085,'lime' if j<2 else kind)
    for k,x in enumerate((39.95,46.24,60.16,66.83,74.17,81.42,89.02)):
        kind = rng.choice(['broad', 'poplar', 'poplar', 'round'])
        h = rng.uniform(5,8) if kind=='poplar' else rng.uniform(4.25,6.94)
        tree(col, x+rng.uniform(-.22,.22), yy+rng.uniform(-.13,.13), h, kind, .088)
        if (i+k)%3==0:
            tree(col, x+2.03, yy, rng.uniform(1.47,2.22), 'shrub', .088)


def _yard():
    return yard(PITCH-2*DEPTH)


def _grounds(site):
    soil = Geo()
    for i in range(5):
        y = (Y[i]+Y[i+1])*.5
        for k in (-1, 1):
            _trees(site, i, y + k*6.468, -1.148*k, 238+i*3+k)
    for i, y in enumerate(Y):
        _bed(soil, 36.78, y+2.034, 1.46, 9.154)
        hedge(site, 36.78, y+2.034, 1.298, 8.946, .68, .086, 'green')
        for k in (0., 5.29):
            tree(site, 36.722, y+k, 5.4+(i%3)*.835, 'poplar', .084)
    # 最南排外的林带，南侧路沿与车位由校园总图另建。
    _bed(soil, 67.22, 267.03, 58.431, 1.836)
    hedge(site, 67.21, 266.702, 58.03, .752, .72, .085, 'green')
    for j in range(10):
        tree(site, 40.85 + j*5.824, 267.28, 6+(j*5%7)*.55, 'poplar' if j%3 else 'round', .088)
    soil.finish('公寓西侧 · 树穴与南侧绿带', site, (70.,374.,0))


# 头两栋按端墙金字特写及操场照片判读。其余暂保留金色圈号，便于日后核实再补。
DORM_NAMES = ('揽月楼', '毓秀楼', '', '', '', '')
DORM_SOURCES = (
    'https://bkimg.cdn.bcebos.com/pic/e1fe9925bc315c6034a8fc526de8dc1349540923d94e',
    'https://pic1.zhimg.com/v2-c167117df2466879a9643d9c473fcf42_r.jpg?source=1940ef5c',
)


def build():
    _materials()
    top = collection('07 · 学生公寓')
    site = collection('07.7 · 庭院与步道', top)
    links = collection('07.8 · 东侧连楼', top)
    cache = {}

    def instance(key, title, col, cx, cy, factory, flip=False):
        if key not in cache:
            obj = factory().finish(title, col, (cx, 0, 0))
            obj.location.y = cy
            cache[key] = obj
        else:
            src = cache[key]
            obj = dupe(src, title, col, (cx-src.location.x, cy-src.location.y, 0))
        obj.rotation_euler.z = pi if flip else 0
        return obj

    for i, cy in enumerate(Y):
        col = collection(f'07.{i+1} · {i+1}号学生公寓', top)
        prefix = f'公寓{i+1} · '
        cx = (WEST+EAST)/2
        def part(key, subtitle, pivot, factory, flip=False):
            return instance(key, prefix+subtitle, col, pivot, cy, factory, flip)
        shell = part('shell', '主楼与屋面', cx, _shell)
        shell['楼层'] = 6
        shell['尺度说明'] = '按卫星影像近似定位，结合四张实景照估算。标准层高约 3.6 m，女儿墙顶约 23.7 m'
        if DORM_NAMES[i]:
            shell['楼名说明'] = f'按西山墙照片判读为{DORM_NAMES[i]}，未核对校方书面台账'
            if i < len(DORM_SOURCES):
                shell['楼名参考'] = DORM_SOURCES[i]
        else:
            shell['楼名说明'] = '资料中的楼名未辨清，立面仅标注楼号'
        part('west', '西端山墙与竖向长窗', WEST, _west_end)
        part('east', '东翼窗墙', (EAST+END)/2, _east_body)
        if i % 3 != 1:
            part('outer_end'+str(i%3), '东翼端部转角', (EAST+END)/2,
                 lambda: _end_face(i%3 == 2))
        if i % 3 != 0:
            part('roof2', '第二屋面梯室', 94.67, _roof_east)
        for north in (False, True):
            side_name = '北面' if north else '南面'
            stair = north == (i%3 != 1)
            door = not stair and (north or i != 0)
            part('west_bays', side_name+'西段 · 窗墙和空调', WEST+BAY,
                 lambda: _rooms(0,4,815), north)
            part('east_bays', side_name+'东段 · 窗墙和空调', WEST+5.5*BAY,
                 lambda: _rooms(6,10,303), north)
            if stair:
                outer = north and i==5
                part('outer_stair' if outer else 'stair', side_name+' · 门廊与楼梯塔',
                     STAIR, lambda: _stair(outer), north)
                part('single', side_name+' · 梯间旁窗', WEST+2.75*BAY,
                     lambda: _rooms(5,1,997), north)
            else:
                part('lobby' if door else 'full', side_name+' · 中段窗墙', WEST+2.5*BAY,
                     lambda: _rooms(4,2,659,door), north)
            for j in range(8):
                single = stair and j==2
                portal = door and j==2
                px = WEST+BAY*(j+.5)
                if single:
                    px += 2.98 if north else .72
                key = 'ac_one' if single else 'ac_door' if portal else 'ac_two'
                part(key,side_name+f' · 空调与立管 {j+1:02d}',px,
                     lambda: north_ac.stack(px,DEPTH,FLOORS,ROOF,single,portal),north)
        for k, char in enumerate(DORM_NAMES[i]):
            label(col, prefix+'西山墙金字 '+char, char, WEST-.04, cy+NAME_Y,
                  NUMBER_Z+NAME_STEP*(3-k), .984, 1.302, m='brass', a=-pi/2, depth=.072)
        label(col, prefix+'圈号', str(i+1), WEST-.043, cy+NAME_Y, NUMBER_Z,
              .51, .82, m='brass', a=-pi/2, depth=.083, font='bold')
        if i < 5:
            yc = cy+PITCH/2
            instance('yard', f'宿舍庭院 {i+1} · 铺装与长凳', site, 67.83, yc, _yard)
            if i%3 != 2:
                instance('link', f'东侧连楼 · {i+1}号至{i+2}号', links, (LINK_WEST+END)/2, yc, _connector)
    _grounds(site)
