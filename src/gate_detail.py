"""Details visible along Campus Road. Nominal joints, ironmongery and panel dimensions are inferred."""
from construction import *
from craft import arch,capbox,sweep,lathe,panel

def palette():
    for k,c,r,metal,gr in [
            ('南门 · 珐琅蓝','1C3273',.32,.19,.09),('南门 · 铭牌白字','F0F0E7',.39,.14,0),
            ('南门 · 锁边','4A545B',.36,.67,.14),('南门 · 门头拉丝银','A8AAA7',.32,.62,.19),
            ('南门 · 银灰蒙皮','909692',.41,.46,.27),('安全 · 弹性黑','252525',.74,0,.51),
            ('安全 · 反光黄','E5C937',.406,.05,.21),('安全 · 黑灰铸座','494E50',.57,.29,.36),
            ('南门 · 阴影黑','23282C',.46,.04,.08),('南门 · 勋带红','86291C',.33,.17,.14),
            ('南门 · 紧固螺帽','B0B2AC',.26,.73,.05),('南门 · 褐色挡条','583C34',.51,.15,.11),
            ('南门 · 透光锆白','D9DBD2',.46,.12,.15),('南门 · 减速带黄','D1AD3B',.62,.04,.37)]:
        mat(k,c,r,metal,gr)

def badges(g,x):
    """Small round crest-like relief read at road distance. Fine heraldic detail is deliberately omitted."""
    y=-3.508;z=4.012
    def disk(k,rad,dy,th):
        g.rod(k,(x,y+dy+th,z),(x,y+dy,z),rad,32)
    disk('南门 · 锁边',.224,.008,.042)
    disk('brass',.214,-.007,.024)
    disk('南门 · 勋带红',.19,-.012,.014)
    disk('南门 · 珐琅蓝',.144,-.021,.014)
    disk('南门 · 勋带红',.113,-.033,.013)
    for s in (-1,1):
        for j in range(7):
            a=.4+j*.294
            g.ball('brass',x+s*.161*sin(a),y-.021,z-.161*cos(a),.019,.013,.015,7,4)
    for j in range(4):
        g.box('brass',x,y-.04,z-.054+j*.029,.178-j*.035,.012,.014)
    g.box('brass',x,y-.039,z+.055,.05,.013,.022)

def fascia(r,col,nm,x,s):
    w=Wall(r,x,-3.368)
    r.box('南门 · 锁边',x,-3.39,4.014,5.771,.067,.677)
    panel(w,'南门 · 珐琅蓝',0,-.074,4.016,5.718,.625,.058,.022)
    for zz in (3.72,4.312):
        r.box('alum',x,-3.475,zz,5.681,.008,.009)
    # Dividing line and margins reserve the crest's full diameter.
    label(col,nm+' · 蓝牌','第一高级中学警务室',x+1.042,-3.483,4.012,3.331,.286,'南门 · 铭牌白字',0,.026,'hei')
    for j,word in enumerate(['郸 城 县 公 安 局','西 城 区 派 出 所']):
        label(col,nm+' · 门头',word,x-2.018,-3.483,4.141-j*.247,1.416,.171,'南门 · 铭牌白字',0,.026,'hei')
    badges(r,x-.961)
    # Narrow blue jamb plaque visible next to the retractable gate.
    px=x-s*3.09
    w=Wall(r,px,-3.376)
    panel(w,'trim',0,-.014,1.582,.323,1.713,.033,.022)
    panel(w,'南门 · 珐琅蓝',0,-.036,1.582,.298,1.689,.018,.016)
    for side in (-1,1):
        w.box('white',side*.131,-.047,1.582,.004,.003,1.654)
        w.box('white',0,-.047,1.582+side*.825,.265,.003,.004)
    for d,rad in [('brass',.068),('南门 · 勋带红',.054)]:
        a=.004 if d=='brass' else 0
        w.rod(d,(0,-.051+1.75*a,2.292),(0,-.059+a,2.292),rad,16)
    label(col,nm+' · 立式铭牌','\n'.join('郸城县第一高级中学警务室'),px,-3.424,1.515,.113,1.298,'南门 · 铭牌白字',0,.009,'hei')
    for side in (-1,1):
        for j in (-1,1):
            w.rod('南门 · 紧固螺帽',(side*.115,-.046,1.582+j*.801),(side*.115,-.052,1.582+j*.801),.0075,8)
    # Sheet metal beads, underside reveals, a continuous edge drip and a recessed ceiling grille.
    for d in (-1,1):
        u=x+d*3.09
        for q in (-1,1):
            r.box('南门 · 门头拉丝银',u+q*.213,-3.369,1.882,.024,.024,3.464)
            r.box('南门 · 锁边',u+q*.229,-2.624,1.888,.006,.023,3.492)
        for i in range(5):
            r.box('南门 · 锁边',u,-2.982,.625+i*.518,.464,.755,.005)
        r.base('南门 · 锁边',u,-2.984,.161,.465,.775,.021)
        r.box('南门 · 门头拉丝银',x+d*3.292,.356,4.07,.074,7.45,.198)
        r.box('南门 · 锁边',x+d*3.304,.339,3.958,.058,7.46,.021)
        for j in range(7):
            r.box('南门 · 锁边',x+d*3.332,-2.987+j*1.066,4.05,.006,.009,.196)
    for i in range(10):
        r.box('南门 · 透光锆白',x+(i-4.5)*.565,-2.601,3.627,.555,1.405,.028)
    for dx in (-1.98,1.98):
        r.cyl('南门 · 锁边',x+dx,-2.741,3.607,.091,.02,14)
        r.cyl('light',x+dx,-2.741,3.593,.072,.012,14)
    r.box('南门 · 阴影黑',x,-2.746,3.607,2.085,.228,.039)
    for a in (-1,1):r.box('light',x,-2.745+a*.043,3.582,1.973,.059,.021)
    r.box('trim',x,.58,4.054,.24,.268,.111)
    r.box('gate_matte',x,.58,4.138,.305,.312,.091)
    for j in range(7):r.box('steel',x+(j-3)*.034,.42,4.137,.014,.011,.055)

def booth_trim(g,x,s):
    w=Wall(g,x+s*.984,-2.299)
    for sign in (-1,1):
        w.box('南门 · 锁边',sign*1.463,-.012,1.926,.017,.022,1.775)
        w.box('南门 · 门头拉丝银',sign*1.495,-.029,1.894,.039,.066,1.89)
        w.box('南门 · 锁边',sign*1.438,-.053,1.907,.008,.018,1.703)
    for v in (.583,.936,2.919,3.232):
        w.box('南门 · 锁边',0,-.007,v,3.234,.013,.007)
    for i in range(5):
        u=(i-2)*.687
        for z in (.721,3.076):
            w.box('南门 · 锁边',u,-.003,z,.006,.012,.31)
    # Slender ventilation slats along the solid side elevation, folded sill flashing, rain hopper.
    w=Wall(g,x+s*2.744,.8,s*pi/2)
    w.box('南门 · 门头拉丝银',0,-.059,1.042,2.56,.189,.033)
    for i in range(7):
        w.box('南门 · 锁边',s*1.938,-.017,.926+.051*i,.656,.027,.029)
        w.box('trim',s*1.938,-.037,.946+.051*i,.686,.044,.012)
    for z in (.619,1.423,2.26,3.17):
        w.box('南门 · 锁边',s*2.286,-.007,z,.823,.014,.009)
    px=x+s*2.628
    sweep(g,'trim',[(px,4.108,.172),(px,3.979,.268),(px,3.949,.332),(px,3.949,3.268),
                    (px,3.97,3.42),(px,4.024,3.487),(px,4.024,3.876)],.046,11)
    for z in (.63,1.98,3.151):
        g.cyl('steel',px,3.949,z,.058,.032,12);g.box('steel',px,3.908,z,.031,.089,.024)
    capbox(g,'trim',px,4.016,3.792,.214,.209,.17,.024)
    # A shallow step ties the side door to the ground.
    g.base('gate_grey',x-s*2.626,2.031,.008,1.062,1.52,.061)
    g.base('gate_grey',x-s*2.538,2.031,.065,.991,1.473,.078)
    for u in range(3):g.box('南门 · 锁边',x-s*(2.913+u*.047),2.032,.144,.018,1.33,.006)

def folding(col,s,*,y=.17,start=9.801,end=19.645,n=23,prefix=""):
    g,lower,endbox=Geo(),Geo(),Geo()
    step=(end-start)/n
    # Two planes of scissors with pins and rollers. The stone bed stops at |X|=9.728 m.
    for i in range(n+1):
        x=s*(start+i*step)
        for side in (-1,1):
            yp=y+side*.212
            g.base('南门 · 锁边',x,yp,.111,.044,.041,1.406)
            g.base('alum',x,yp+side*.018,.14,.034,.017,1.306)
            g.base('metal',x,yp,.118,.063,.065,.059)
            g.base('metal',x,yp,1.433,.067,.066,.055)
            g.base('南门 · 紧固螺帽',x,yp,1.495,.077,.075,.049)
            if i<n:
                nx=x+s*step
                for j,(lo,hi) in enumerate(((.201,.823),(.823,1.367))):
                    link=yp+side*.047
                    for k in (-1,1):
                        z0,z1=(lo,hi) if k>0 else (hi,lo)
                        v=link+side*.015*k
                        g.rod('alum' if k==1 else 'metal',(x,v,z0),(nx,v,z1),.0173,8)
                    mid=x+s*step*.5
                    g.rod('南门 · 锁边',(mid,link-side*.036,(hi+lo)*.5),(mid,link+side*.036,(hi+lo)*.5),.034,10)
                    g.rod('trim',(mid,link+side*.034,(hi+lo)*.5),(mid,link+side*.047,(hi+lo)*.5),.028,10)
                if not i%2:lower.box('trim',x+s*step*.5,yp,.139,step+.021,.033,.025)
            for z in (.201,.823,1.367):
                g.rod('metal',(x,yp-side*.022,z),(x,yp+side*.087,z),.032,10)
                g.rod('南门 · 紧固螺帽',(x,yp+side*.085,z),(x,yp+side*.095,z),.022,6)
        g.box('metal',x,y,1.456,.044,.439,.056)
        g.box('alum',x,y,1.486,.027,.407,.012)
        if i%2==0 or i==n:
            lower.box('steel',x,y,.147,.074,.61,.069)
            for q in (-1,1):
                yy=y+q*.293
                lower.rod('安全 · 弹性黑',(x,yy-q*.036,.085),(x,yy+q*.036,.085),.077,16)
                lower.rod('南门 · 锁边',(x,yy+q*.029,.085),(x,yy+q*.043,.085),.048,12)
                lower.rod('trim',(x,yy+q*.041,.085),(x,yy+q*.051,.085),.029,12)
                lower.rod('steel',(x,yy+q*.047,.085),(x,yy+q*.062,.085),.016,6)
                lower.box('trim',x,yy-q*.043,.115,.031,.019,.085)
    for q in (-1,1):
        lower.box('南门 · 锁边',s*((start+end)/2+.217),y+q*.293,.010,end-start+.435,.038,.004)
        lower.box('metal',s*((start+end)/2+.218),y+q*.293,.012,end-start+.375,.015,.002)
    x=s*(end+.342)
    capbox(endbox,'南门 · 锁边',x,y,.081,.563,.764,1.555,.063)
    capbox(endbox,'南门 · 银灰蒙皮',x,y,.198,.569,.783,1.357,.069)
    capbox(endbox,'trim',x,y,1.55,.568,.784,.083,.06)
    capbox(endbox,'南门 · 门头拉丝银',x,y,1.623,.548,.755,.023,.059)
    for d in (-1,1):
        w=Wall(endbox,x,y,0 if d<0 else pi)
        panel(w,'南门 · 锁边',0,-.397,1.08,.456,.604,.028,.042)
        panel(w,'南门 · 阴影黑',0,-.413,1.08,.393,.561,.016,.029)
        for i in range(7):w.box('南门 · 锁边',0,-.401,.374+i*.039,.326,.022,.019)
        w.box('安全 · 反光黄',0,-.388,.17,.385,.018,.032)
        for q in (-1,1):
            endbox.rod('安全 · 弹性黑',(x+q*.183,y+d*.276,.085),(x+q*.183,y+d*.354,.085),.077,14)
    nm=prefix+('东' if s>0 else '西')+'伸缩门'
    obs=grouped(col,nm,(s*((start+end)/2+.207),y,0),[('双排剪叉与轴套',g),('脚轮及滑轨',lower),('圆角机头与底盘',endbox)])
    for o in obs:o['构造依据']='校园路入口街拍。剪叉排数、机头和五金按可见轮廓近似。'

def bump(g,x,y,k=0):
    """Replace boxy blocks by the shallow rounded section of a rubber speed ramp."""
    w=.489
    section=[(-.174,.008),(-.131,.028),(-.069,.047),(-.036,.052),(.044,.052),(.092,.043),(.14,.024),(.174,.008),(.174,.003),(-.174,.003)]
    n=len(section)
    v=[(x+a,y+b,z+.007) for a in (-w/2,w/2) for b,z in section]
    f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    f.extend((i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n))
    g.mesh('南门 · 减速带黄' if k%2 else '安全 · 弹性黑',v,f)
    for q in (-1,1):
        g.cyl('南门 · 锁边',x+q*.158,y,.059,.022,.005,10)
        g.cyl('南门 · 紧固螺帽',x+q*.158,y,.062,.014,.004,6)
        for j in range(3):
            g.box('安全 · 弹性黑' if k%2==0 else '安全 · 反光黄',x+q*(.023+j*.036),y,.059,.009,.066,.0035)

def castfoot(g,x,y,z=.008):
    capbox(g,'安全 · 黑灰铸座',x,y,z,.42,.455,.046,.048)
    capbox(g,'安全 · 黑灰铸座',x,y,z+.038,.365,.394,.065,.038)
    capbox(g,'南门 · 锁边',x,y,z+.099,.258,.291,.04,.023)
    for dx in (-.15,.15):
        for dy in (-.167,.167):g.cyl('steel',x+dx,y+dy,z+.109,.014,.021,6)
    capbox(g,'安全 · 黑灰铸座',x,y,z+.115,.172,.176,.477,.027)
    capbox(g,'安全 · 黑灰铸座',x,y,z+.56,.188,.189,.052,.034)
    g.box('安全 · 反光黄',x,y-.091,z+.352,.109,.012,.327)
    g.box('安全 · 反光黄',x,y+.091,z+.352,.109,.012,.327)

def bollards(c):
    g,t,b=Geo(),Geo(),Geo()
    for y,count,spacing in [(11.83,19,2.047),(-11.67,27,1.917)]:
        for i in range(-(count//2),count//2+1):
            if y<0 and abs(i*spacing)<10.3:continue
            x=i*spacing;z=.008 if abs(x)<19.76 else .007
            lathe(g,'stone',x,y,[(.243,z-.004),(.249,z+.009),(.249,z+.031),(.238,z+.043),(.218,z+.047),(.199,z+.072),(.119,z+.098),(.111,z+.142)],24)
            lathe(g,'gate_grey',x,y,[(.122,z+.078),(.149,z+.086),(.154,z+.1),(.145,z+.114),(.128,z+.115)],22)
            g.ball('gate_grey',x,y,z+.259,.198,n=24,rings=15)
    for s in [-1,1]:
        for j in range(3):
            u=s*(11.456+4.164*j)
            for y in (-10.09,-6.204,-2.269):
                castfoot(t,u,y)
                for h in (.257,.491):t.rod('南门 · 锁边',(u,y-.128,h),(u,y+.128,h),.056,12)
            for h in (.257,.491):t.rod('gate_matte',(u,-10.188,h),(u,-2.19,h),.038,12)
            if j!=1:
                for i in range(5):
                    v=-2.135+i*.336
                    arch(t,'metal',(u,v),(u,v+.294),.682,.197,.017,.085,4,8)
                for z in (.211,.529):t.rod('gate_matte',(u,-2.238,z),(u,-.37,z),.028,10)
                castfoot(t,u,-.46)
        # Keep the speed ramp clear of the heavy posts.
        for j in range(21):bump(b,s*(10.083+j*.495),-4.435,j)
        for i in range(4):
            a=(s*9.846,-2.448-i*2.341);d=(a[0],a[1]-2.178)
            arch(t,('安全 · 反光黄','安全 · 弹性黑'),a,d,.419,.006,.039,.131,7,12,7)
            for x,y in (a,d):t.cyl('安全 · 黑灰铸座',x,y,.02,.068,.025,10)
    # The street-facing row has rounded corners and small gaps, following the filmed forecourt.
    span=19.42/10
    for i in range(10):
        a=(-9.71+span*i+.084,-11.936);d=(a[0]+span-.168,a[1])
        arch(t,('安全 · 反光黄','安全 · 弹性黑'),a,d,.414,.006,.038,.124,7,12,7)
        for x,y in (a,d):t.cyl('安全 · 黑灰铸座',x,y,.02,.069,.025,10)
    grouped(c,'广场球墩',(0,0,0),[('花岗岩座与球顶',g),('双管导向与弯管护栏',t),('拼装式减速带',b)])

def stonework(c):
    # Rebated coping and two-diameter drip profile on the planter, hardware behind the raised gold type.
    g=Geo()
    for s in (-1,1):
        for i in range(20):
            x=(i-9.5)*.973
            g.base('花坛 · 条石压顶',x,s*2.063,.311,.967,.195,.036)
            g.box('gate_dark',x,s*2.159,.315,.96,.006,.006)
        for j in range(4):
            g.base('花坛 · 条石压顶',s*9.646,(j-1.5)*.98,.311,.179,.974,.036)
        for i in range(6):
            x=s*(.823+1.55*i)
            g.rod('南门 · 锁边',(x,-2.151,.099),(x,-2.158,.099),.023,10)
            g.rod('南门 · 阴影黑',(x,-2.158,.099),(x,-2.16,.099),.014,10)
    g.finish('校名石 · 花池滴水、侧石排水眼',c,bevel=.0023)
    a=Geo()
    for ob in list(c.objects):
        if not ob.name.startswith('镏金题字'):continue
        me=ob.data
        p=np.array([v.co[:] for v in me.vertices])
        roots=list(range(len(p)))
        def root(i):
            while roots[i]!=i:
                roots[i]=roots[roots[i]];i=roots[i]
            return i
        for e in me.edges:
            i,j=e.vertices;roots[root(i)]=root(j)
        by_island={}
        for f in me.polygons:
            if f.normal.z>-.8:continue
            key=root(f.vertices[0])
            by_island.setdefault(key,[]).append(f)
        # Centre each stud on an actual back-cap triangle, one or two per detached brush stroke.
        for facets in by_island.values():
            positions=[]
            for face in sorted(facets,key=lambda q:-q.area)[:18]:
                wp=ob.matrix_basis@face.center
                if any((wp-p0).length<.132 for p0 in positions):continue
                n=Vector((0,-cos(.123),sin(.123)))
                a.rod('南门 · 褐色挡条',wp-.021*n,wp+.007*n,min(.009,.26*math.sqrt(face.area)),8)
                positions.append(wp)
                if len(positions)>=2:break
    if a.f:a.finish('校名石 · 铜字背衬固定件',c)
