"""Southern teaching courts. Curved central stone plaza, asphalt wings and shaded noticeboards."""
from dc import *
from south_base import group
from south_public_clips import clipped
from south_public_parts import Wall,slab,onwall,drain,light
from courtyard_tools import _tube,_lathe,_yz
from south_public_square import FLOOR
X0=-106.15;X1=106.30
Y0=-136.30;Y1=-53.
ASP='一中·路面'; STONE='一中·广场石'; TRIM='一中·广场边'
BRICK='一中·红砖铺地'; WOOD='一中·栽植箱'
LEFT=-24.384
RIGHT=26.006
LOW=-94.882
HIGH=-59.157
RADIUS=6.97


def _plaza(inset):
    a=LEFT+inset;b=RIGHT-inset;c=LOW+inset;d=HIGH-inset
    r=RADIUS-inset
    # Start at the southern tangent, run counterclockwise. 16 subdivisions per corner.
    path=[]
    for x,y,t in ((b-r,c+r,-pi/2),(b-r,d-r,0.),(a+r,d-r,pi/2),(a+r,c+r,pi)):
        path.extend((x+r*cos(t+pi*j/32),y+r*sin(t+pi*j/32)) for j in range(17))
    return path


def _court(col):
    g=Geo()
    # Split the large ground surface into abutting slabs so all finished paving is at +.008.
    outer=_plaza(0.)
    inner=_plaza(.164)
    g.slab(STONE,inner,-.004,.012)
    for i in range(0,len(outer),17):
        p=outer[i:i+17];q=inner[i:i+17]
        for j in range(16):
            g.slab(TRIM,[p[j],p[j+1],q[j+1],q[j]],-.004,.012)
        k=(i+17)%len(outer)
        g.slab(TRIM,[p[-1],outer[k],inner[k],q[-1]],-.004,.012)
    # The two halves terminate on vertical tangencies and reach the flanks of the office.
    for x0,x1 in ((X0,-34.32),(35.088,X1)):
        slab(g,ASP,x0,x1,Y0,-136.103,-.004,FLOOR)
        slab(g,BRICK,x0,x1,-136.103,-132.165,-.004,FLOOR)
        slab(g,ASP,x0,x1,-132.165,-94.627,-.004,FLOOR)
        slab(g,TRIM,x0,x1,-94.627,-94.417,-.004,FLOOR)
        slab(g,BRICK,x0,x1,-94.417,-89.804,-.004,FLOOR)
        slab(g,ASP,x0,x1,-89.804,-62.238,-.004,FLOOR)
        slab(g,BRICK,x0,x1,-62.238,-58.267,-.004,FLOOR)
        slab(g,TRIM,x0,x1,-58.267,-58.089,-.004,FLOOR)
        slab(g,ASP,x0,x1,-58.089,Y1,-.004,FLOOR)
    # On each side the run-out is a straight stretch of asphalt flush with the grey border.
    l=-34.32;r=35.088
    slab(g,ASP,l,r,Y0,LOW,-.004,FLOOR)
    slab(g,ASP,l,r,HIGH,Y1,-.004,FLOOR)
    g.slab(ASP,[(l,LOW),outer[-1]]+list(reversed(outer[34:-1]))+[(l,HIGH)],-.004,.012)
    g.slab(ASP,[outer[0],(r,LOW),(r,HIGH)]+list(reversed(outer[1:34])),-.004,.012)
    g.finish('一中前院  /  靠门广场、圆角灰石锁边与教学楼散水',col,(.6,-89.902,0))
    # Thin ochre guidance stripes are visible in the east passage photograph.
    for x in (-29.81,30.457):
        g.base('一中·导线',x,-113.794,FLOOR,.088,11.035,.002)
    for x,y in ((-39.567,-94.941),(42.019,-94.968),(76.231,-94.982),(-82.514,-94.993),
                (-49.758,-112.195),(47.208,-112.187),(-93.708,-112.213),(89.471,-112.194),
                (-24.321,-105.98),(24.908,-105.928),(-44.635,-64.788),(44.951,-64.768),
                (-89.152,-64.761),(89.387,-64.774),(-18.361,-58.712),(18.951,-58.683)):
        drain(g,x,y)
    for x,y in ((-6.116,-65.829),(4.263,-70.561),(-29.399,-101.653),(32.597,-107.145)):
        g.cyl(TRIM,x,y,FLOOR+.003,.322,.006,24)
        g.cyl('stone',x,y,FLOOR+.007,.284,.003,24)
        for s in (-1,1):
            g.base('metal',x+.216*s,y,FLOOR+.008,.017,.055,.003)
    g.finish('一中前院  /  雨水口、检查井与通道浅黄引导线',col,(0.,-90.,0))


def _planter(g,col,x,y,angle,index):
    w=Wall(g,x,y,angle)
    # Low stained planter with individual rails and a recessed front panel.
    for side in (-1,1):
        for u in (-.775,.775):
            w.base('darkbid',u,.27*side,FLOOR,.151,.124,.064)
            w.base(WOOD,u,.29*side,.066,.108,.091,.406)
        w.base(WOOD,0,.29*side,.067,1.443,.061,.402)
        for h in (.103,.414):
            w.box('darkbid',0,.323*side,h,1.413,.019,.019)
        w.base(WOOD,.786*side,0,.068,.071,.485,.391)
        w.base(WOOD,0,.281*side,.466,1.739,.128,.071)
        w.base(WOOD,.795*side,0,.463,.121,.434,.069)
    w.base('soil',0,0,.094,1.533,.553,.367)
    for u in (-.371,.371):
        tx,ty,zz=w.p(u,0,.458)
        clipped(col,tx,ty,.801 if u<0 else .682,zz)


def _planters(parent):
    c=group(parent,'前院木花箱',.75,-78.42)
    g=Geo()
    for i,x in enumerate((LEFT+.638,RIGHT-.638)):
        for j,y in enumerate((-68.473,-77.984,-86.316)):
            _planter(g,c,x,y,pi*.5,i*4+j)
    for j,x in enumerate((-15.48,-7.52,8.482,16.597)):
        _planter(g,c,x,LOW+.619,0,j)
    for i,x in enumerate((-92.054,-83.283,-74.563,-65.84,-57.131,-48.42,-39.759,
                          41.251,49.91,58.562,67.248,75.938,84.619,93.294)):
        _planter(g,c,x,-93.832,0,i)
    g.finish('一中前院  /  路肩与广场木花箱',c,(.48,-78.644,0))


def _panel(w,u,z,span,i):
    # Approximate framed paper / photo fields with plain coloured insets only.
    if i%3==0:
        w.base('一中·白纸',u,-.064,z,span-.139,.023,.956)
        w.base('一中·栏头',u,-.079,z+.861,span-.122,.012,.096)
        for j in range(19):
            w.base('一中·栏底',u+(j-9)*(span-.226)/19,-.081,z+.05,.013,.012,.791)
        for j in range(7):
            w.base('一中·栏底',u,-.082,z+.103+j*.111,span-.155,.013,.012)
    elif i%3==1:
        w.base('一中·公告底',u,-.064,z,span-.137,.023,.969)
        w.base('一中·公告栏蓝',u,-.081,z+.762,span-.115,.018,.181)
        for j in range(4):
            x=u+(j-1.5)*(span-.227)/4
            w.base('一中·白纸',x,-.081,z+.061,(span-.239)/4-.037,.022,.626)
            w.base('一中·公告图',x,-.095,z+.321,(span-.239)/4-.094,.014,.313)
    else:
        w.base('一中·白纸',u,-.064,z,span-.139,.023,.952)
        w.base('一中·栏头',u,-.079,z+.827,span-.164,.012,.122)
        w.base('一中·栏底',u,-.078,z+.085,span*.309,.014,.643)
        for s in (-1,1):
            w.base('一中·公告底',u+span*.317*s,-.079,z+.092,span*.259,.014,.642)
            w.base('一中·公告图',u+span*.317*s,-.091,z+.421,span*.202,.015,.249)


def _noticeboard(g,col,x,y,n,span,index):
    w=Wall(g,x,y,pi)
    blue='一中·栏柱'; rim='一中·栏框'
    total=n*span
    for j in range(n+1):
        u=j*span-total*.5
        w.base('stone',u,0,.051,.311,.406,.048)
        w.base(blue,u,0,.099,.122,.188,2.102)
        for sign in (-1,1):
            w.rod('metal',(u+sign*.099,0,.098),(u+sign*.099,0,.122),.019,6)
        w.base(blue,u,0,2.123,.151,.626,.084)
        w.rod(blue,(u,0,1.998),(u,-.318,2.169),.026,7)
        w.rod(blue,(u,0,1.998),(u,.293,2.169),.026,7)
        if j==n:continue
        u+=span*.5
        w.base('一中·栏底',u,.033,.55,span-.122,.111,1.165)
        w.base('steel',u,-.039,.576,span-.166,.041,1.073)
        for side in (-1,1):
            w.base(rim,u+side*(span*.5-.091),-.038,.541,.057,.166,1.181)
        for z in (.525,1.646):
            w.base(rim,u,-.032,z,span-.224,.17,.078)
        _panel(w,u,.648,span-.19,j+index)
        for side in (-1,1):
            w.base('metal',u+(span*.5-.247)*side,-.121,.547,.123,.033,.043)
        w.base(rim,u,.016,.433,span-.134,.076,.097)
        for k in range(14):
            w.box('steel',u+(k-6.5)*((span-.261)/14),-.025,.479,.064,.014,.016)
    # A broad silver hood projects in front of the blue posts.
    w.base('metal',0,0,2.207,total+.528,.872,.069)
    w.base(rim,0,-.432,2.167,total+.515,.038,.108)
    w.base('trim',0,-.126,2.274,total+.491,.593,.031)
    if n>4:
        u=total*.5+.563
        w.base('stone',u,0,.048,1.031,.264,.061)
        w.base(rim,u,.021,.109,.988,.121,1.607)
        w.base(blue,u,-.068,.131,.982,.06,.379)
        for j in range(4):
            w.base('一中·公告栏蓝',u,-.102,.213+j*.077,.974,.017,.033)
        for sign in (-1,1):
            w.base('trim',u+sign*.428,-.044,.57,.021,.019,1.079)

def _planting(g,x0,x1,y0,y1,radius):
    # Continuous masonry kerb with radiused returns. The tops are single solids per segment.
    def path(offset):
        a=x0+offset;b=x1-offset;c=y0+offset;d=y1-offset;r=radius-offset
        points=[]
        for x,y,t in ((b-r,c+r,-pi/2),(b-r,d-r,0.),(a+r,d-r,pi/2),(a+r,c+r,pi)):
            points.extend((x+r*cos(t+pi*i/16),y+r*sin(t+pi*i/16)) for i in range(9))
        return points
    p=path(0.);q=path(.161)
    g.slab('soil',q,FLOOR,.061)
    for j in range(len(p)):
        g.slab('cap' if j%9 else 'stone',[p[j-1],p[j],q[j],q[j-1]],FLOOR,.096)


def _north(parent,g,side):
    rng=random.Random(43689+side)
    c=group(parent,('西' if side<0 else '东')+'前排教学树池',side*69,-67.221)
    dx=.385
    def pos(x):return dx+side*x
    _planting(g,*sorted((pos(34.347),pos(102.472))),-74.934,-62.264,3.671)
    g.finish('一中前院  /  前排弧角树池与路缘'+str(side),c,(pos(68.61),-66.009,0))
    for a,b,y,h,colour in ((38.,98.61,-62.96,.683,'red'),
        (39.,98.,-64.222,.901,'green'),(38.41,97.48,-72.777,.737,'green')):
        hedge(c,pos((a+b)/2),y,b-a,.968,h,.064,colour)
    for x in (35.26,101.48):
        hedge(c,pos(x),-68.47,.86,6.157,.722,.064,'red')
    for x in (38.016,98.524):
        tree(c,pos(x),-66.743,9.669,'broad',.064)
        tree(c,pos(x),-71.336,7.353,'round',.064)
        for d in (-1,1):
            tree(c,pos(x+1.607*d),-68.467,2.159,'shrub',.064)
            tree(c,pos(x+1.139*d),-64.71,1.416,'shrub',.064)
    for i in range(9):
        x=44.285+5.969*i
        clipped(c,pos(x),-65.698+rng.uniform(-.15,.18),rng.uniform(5.378,6.053),.064,True)
        if i%2:
            tree(c,pos(x+.817),-71.246,4.018,'red',.064)
        for j in (-1,1):
            tree(c,pos(x+1.374*j),-66.819,.985+.047*(i%3),'shrub',.064)
    # The long pale blue strips in the oblique view are kept simple and independently selectable.
    w=Wall(g,pos(68.23),-68.349,pi)
    for i in range(17):
        u=(i-8)*2.727
        w.base('一中·栏柱',u,0,.07,.112,.169,2.338)
        w.base('stone',u,.004,.069,.238,.31,.129)
        if i<16:
            w.base('一中·公告底',u+1.3635,.005,.539,2.615,.084,1.721)
            for h in (.504,2.241):
                w.base('一中·栏框',u+1.3635,0,h,2.613,.129,.066)
    w.base('trim',0,-.022,2.398,44.102,.612,.079)
    g.finish('一中前院  /  树后长条淡蓝展面'+str(side),c,(pos(68.23),-68.46,0))


def _rear(parent,g,side):
    c=group(parent,('西' if side<0 else '东')+'后排教学绿带',side*68.5,-115.48)
    rng=random.Random(15779+side)
    dx=.342
    def pos(x):return dx+side*x
    _planting(g,*sorted((pos(35.598),pos(102.493))),-117.633,-112.763,.827)
    g.finish('一中前院  /  后排低缘树池'+str(side),c,(pos(68.44),-115.67,0))
    for x0,x1 in ((36.547,53.6),(74.023,101.437)):
        hedge(c,pos((x0+x1)*.5),-113.486,x1-x0,1.081,.459,.069,'green')
        hedge(c,pos((x0+x1)*.5),-114.483,x1-x0,.892,.508,.069,'lime')
    hedge(c,pos(68.89),-116.914,62.57,.841,.566,.069,'green')
    hedge(c,pos(64.18),-114.26,17.549,.737,.398,.069,'green')
    for j in range(12):
        u=42.504+5.103*j
        h=((8.69 if side<0 else 9.357) if not j else rng.uniform(5.624,6.402))
        clipped(c,pos(u),-115.53+rng.uniform(-.286,.21),h,.067,True,1.177 if j else .965)
        if j in (2,5,8,10):
            tree(c,pos(u+1.971),-116.503,3.547,'red',.066)
        if j<3 or j>=7:clipped(c,pos(u+1.485),-114.572,rng.uniform(1.451,1.907),.066)
    for i,(x,h) in enumerate(((37.263,1.889),(39.04,1.653),(41.41,1.398))):
        clipped(c,pos(x),-115.307-.745*(i%2),h,.069)
    _noticeboard(g,c,pos(63.714),-113.153,6,2.782,side)
    g.finish('一中前院  /  教学楼六格蓝脚橱窗'+str(side),c,(pos(63.714),-113.153,0))


def _office(parent,g,side):
    c=group(parent,('西' if side<0 else '东')+'办公楼前花池',side*15.84,-110.42)
    def pos(x):return .36+side*x
    _planting(g,*sorted((pos(8.021),pos(23.484))),-112.377,-107.894,.531)
    g.finish('一中前院  /  办公楼花池边石'+str(side),c,(pos(16.14),-109.84,0))
    hedge(c,pos(16.029),-111.737,13.776,.695,.421,.069,'red')
    hedge(c,pos(15.964),-108.939,14.195,.868,.462,.069,'green')
    for k in (10.224,19.746,22.199):
        clipped(c,pos(k),-110.317,1.447,.069)
    # Relative to the 16.16 m name wall, the two dark crowns are spaced 0.43 of
    # its visible width and rise about two fifths of the way up the office in t3_019.
    clipped(c,pos(17.258 if side<0 else 17.646),-109.761,
            13.461 if side<0 else 13.346,.069,True,1.237 if side<0 else 1.214)
    tree(c,pos(14.182),-111.082,2.981,'red',.069)
    _noticeboard(g,c,pos(15.385),-108.293,4,3.039,side)
    g.finish('一中前院  /  办公楼四格蓝脚橱窗'+str(side),c,(pos(15.385),-108.293,0))


def build(parent):
    col=group(parent,'一中教学广场与夹院',.587,-95.131)
    _court(col)
    _planters(col)
    g=Geo()
    for side in (-1,1):
        _north(col,g,side)
        _rear(col,g,side)
        _office(col,g,side)
