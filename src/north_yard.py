"""学生公寓五处楼间铺装。主路灯、边石、长凳与小庭院按一组重复放置。"""
from math import tau,cos,sin,pi
from dc import Geo
from north_parts import bevel_box,ring,tube


def bed(g,x,y,w,d):
    """树穴的直段每米分块压顶，角部竖向边材贯通。"""
    g.base('grass',x,y,.009,w,d,.079)
    for k in (-1,1):
        xx=x+k*(w+.135)*.5
        yy=y+k*(d+.136)*.5
        g.base('concrete',xx,y,.012,.135,d+.271,.114)
        g.base('concrete',x,yy,.012,w,.136,.114)
        n=max(1,round(w))
        for j in range(n):
            bevel_box(g,'cap',x+w*((j+.5)/n-.5),yy,.139,w/n-.007,.143,.034,.004)
        n=max(1,round(d+.271))
        for j in range(n):
            bevel_box(g,'cap',xx,y+(d+.271)*((j+.5)/n-.5),.139,
                      .136,(d+.271)/n-.007,.034,.004)


def _field(g,m,x0,x1,y0,y1,nx,ny):
    """浅铺装连片网格，方砖四边倒棱。最外一圈顶点接到基层。"""
    step=(x1-x0)/nx
    pitch=(y1-y0)/ny
    verts=[(x0+i*step,y0+j*pitch,.013)
           for j in range(ny+1) for i in range(nx+1)]
    faces=[]
    for i in range(nx):
        for j in range(ny):
            p=j*(nx+1)+i
            q=len(verts)
            verts.extend((x0+i*step+u,y0+j*pitch+v,.021)
                         for u,v in ((.005,.005),(step-.005,.005),
                                     (step-.005,pitch-.005),(.005,pitch-.005)))
            faces.extend([(p,p+1,q+1,q), (p+1,p+nx+2,q+2,q+1),
                          (p+nx+2,p+nx+1,q+3,q+2), (p+nx+1,p,q,q+3),
                          (q,q+1,q+2,q+3)])
    g.mesh(m,verts,faces)


def _bench(g,x,y):
    for k in (-1,1):
        xx=x+k*.807
        bevel_box(g,'concrete',xx,y,.205,.173,.464,.384,.009)
        g.box('ds_steel',xx,y,.4,.153,.478,.037)
        for s in (-1,1):
            g.cyl('ds_steel',xx,y+s*.206,.481,.013,.008,7)
            g.box('ds_steel',xx,y+s*.233,.354,.069,.024,.105)
            g.rod('metal',(xx,y+s*.227,.338),(xx,y+s*.254,.338),.016,7)
    for k in range(5):
        bevel_box(g,'wood',x,y+(k-2)*.102,.449,2.08,.089,.066,.006)


def _banner(g,x,y,k):
    """双面窄幅色旗，边绳位于上下两道横杆之间。未转录不可辨文字。"""
    verts=[]
    faces=[]
    nx=6
    levels=(3.322,3.514,3.66,3.961,4.171,4.235,4.396)
    for j,z in enumerate(levels):
        envelope=sin(pi*(z-levels[0])/(levels[-1]-levels[0]))
        for i in range(nx+1):
            u=i/nx
            bow=.039*envelope*sin(pi*(u*.912+.12*k))
            verts.append((x+k*(.073+.548*u),y+bow,z))
            if i and j:
                p=j*(nx+1)+i
                face=(p-nx-2,p-nx-1,p,p-1)
                faces.append(face if k>0 else face[::-1])
    offset=len(g.f)
    g.mesh('ds_blue',verts,faces)
    for j,m in enumerate(('ds_blue','ds_porch','cream','rose' if k<0 else 'ds_walk',
                          'ds_frame','ds_blue')):
        for i in range(nx):
            g.mi[offset+j*nx+i]=g.slot(m)
    for index in (0,nx):
        tube(g,'ds_porch',[(x1,y1,z1) for x1,y1,z1 in verts[index::nx+1]],.006,5)


def _lamp(g,x,y,k):
    # 立柱锚板和法兰。
    bevel_box(g,'ds_steel',x,y,.044,.343,.352,.062,.009)
    g.cyl('ds_blue',x,y,.483,.116,.839,12)
    for i in (-1,1):
        for j in (-1,1):
            g.cyl('metal',x+.126*i,y+.125*j,.086,.016,.036,6)
    g.cyl('white',x,y,3.56,.084,5.411,12,.053)
    for z,r,h in ((.109,.128,.045),(.858,.124,.049),(.923,.097,.048),
                  (5.451,.081,.061),(5.931,.079,.084),(6.258,.059,.041)):
        g.cyl('ds_frame',x,y,z,r,h,12)
    tube(g,'white',[(x,y,5.893),(x,y-k*.639,6.261),(x,y-k*.865,6.38),
                    (x,y-k*1.041,6.436),(x,y-k*1.267,6.473)],.042,8)
    tube(g,'white',[(x,y,5.477),(x,y-k*.18,5.764),(x,y-k*.487,6.108),
                    (x,y-k*.668,6.28)],.027,8)
    ly=y-k*1.239
    g.ball('ds_blue',x,ly,6.462,.161,.424,.094,12,5)
    g.ball('light',x,ly-k*.043,6.392,.124,.291,.056,12,5)
    for z in (3.303,4.414):
        g.box('alum',x,y,z,1.346,.044,.048)
        g.cyl('ds_frame',x,y,z,.087,.075,10)
        for side in (-1,1):
            g.box('ds_steel',x+side*.68,y,z,.022,.061,.066)
    for side in (-1,1):
        _banner(g,x,y,side)


def _cover(g,x,y):
    """球墨铸铁检查井。井盖刻线低于防滑凸点。"""
    g.cyl('stone',x,y,.023,.357,.016,36)
    g.cyl('steel',x,y,.032,.302,.012,32)
    g.cyl('ds_steel',x,y,.038,.276,.009,32)
    ring(g,'ds_grille',(x,y,.042),(1,0,0),(0,1,0),.256,.006,32,5)
    ring(g,'steel',(x,y,.042),(1,0,0),(0,1,0),.093,.005,16,5)
    for i in range(16):
        t=tau*i/16
        for d in (.139,.204):
            g.box('ds_grille',x+d*cos(t),y+d*sin(t),.044,.034,.013,.008,t+.5)
    for k in (-1,1):
        g.box('ds_dark',x+.238*k,y,.044,.019,.068,.006)


def _inlet(g,x,y):
    g.base('ds_steel',x,y,.015,1.06,.196,.014)
    g.base('steel',x,y,.027,1.012,.163,.009)
    for i in range(-10,11):
        g.base('ds_grille',x+.047*i,y,.034,.022,.172,.012)


def yard(span):
    g=Geo()
    west,east=35.82,99.89
    cx=(west+east)/2
    w=east-west
    g.base('ds_walk',cx,0,-.008,w,span,.021)
    _field(g,'paver',west,east,-2.675,2.675,107,9)
    for k in (-1,1):
        # 浅色收边下的十字通路，留出树池两侧和每个门前的铺装。
        g.base('ds_porch',cx,k*2.759,.013,w,.168,.009)
        g.base('ds_shadow',cx,k*2.832,.021,w-.034,.017,.004)
        a,b=sorted((k*2.847,k*7.848))
        for x1,x2,n in ((51.68,58.57,19),(91.68,94.534,8)):
            _field(g,'ds_walk',x1,x2,a,b,n,14)
            for x in (x1-.07,x2+.07):
                g.base('ds_porch',x,k*5.346,.013,.14,5.004,.01)
        bed(g,44.375,k*6.468,13.67,3.514)
        bed(g,74.981,k*6.468,31.338,3.514)
        for x in (43.54,65.42,82.28):
            _bench(g,x,k*3.632)
        for x in (50.606,78.468):
            _lamp(g,x,k*4.212,k)
        _cover(g,56.079,6.824*k)
        _inlet(g,53.07,k*7.576)
        _inlet(g,57.58,k*7.576)
    _cover(g,87.62,-.38)
    return g
