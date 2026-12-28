"""The equatorial dial, school motto stone and planted stone plinths."""
from dc import *
from courtyard_tools import _tube, _lathe


def sundial(col):
    # The top of the inclined face points south. At noon the shadow of the pin
    # is on the near (north) edge for the viewer in baike_42.
    g=Geo()
    center=Vector((0.,203.38,1.692))
    phi=math.radians(33.65)
    X=Vector((-1,0,0));N=Vector((0,cos(phi),sin(phi)));Y=N.cross(X)
    def pt(x,y,z):return tuple(center+x*X+y*Y+z*N)
    def circle(r,t,h):return pt(r*cos(t),r*sin(t),h)
    o=0,203.38,0
    _lathe(g,'苑·granite',0.,203.26,[(.652,.027),(.652,.118),(.629,.148)],48)
    _lathe(g,'苑·stone',0.,203.26,[(.629,.148),(.605,.192),(.586,.202)],48)
    g.base('苑·stone',0,203.26,.202,.741,.685,.072)
    g.base('ivory',0,203.26,.274,.661,.591,.078)
    g.base('苑·stone',0,203.26,.352,.554,.482,.792)
    g.base('ivory',0,203.26,1.103,.627,.584,.088)
    g.ball('苑·stone',0,203.075,1.332,.402,.353,.346,24,10)
    # Three staggered rows of volutes on the actual conical stone support.
    section=[(.298,-.537),(.338,-.516),(.366,-.48),(.455,-.382),(.541,-.274),
             (.609,-.166),(.657,-.081),(.664,-.069),(.645,-.052),(.485,-.042)]
    n=80
    verts=[circle(r,k*tau/n,h) for r,h in section for k in range(n)]
    faces=[]
    for i in range(len(section)-1):
        for k in range(n):
            a=i*n+k;b=i*n+(k+1)%n
            faces.append((a,b,b+n,a+n))
    g.sm.extend(range(len(g.f),len(g.f)+len(faces)))
    faces+=[tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))]
    g.mesh('苑·stone',verts,faces)
    def radius(h):
        for (q,u),(r,v) in zip(section,section[1:]):
            if h<=v:return q+(r-q)*(h-u)/(v-u)
        return section[-1][0]
    for row,(axis,count) in enumerate(((-.431,12),(-.278,15),(-.132,17))):
        for k in range(count):
            angle=tau*(k+.5*row)/count
            flip=-1 if (k+row)%3==0 else 1
            pts=[];weights=[]
            for j in range(27):
                t=j/26
                a=flip*t*(tau*1.265)-1.07
                span=.098-.088*t
                h=axis+span*.748*sin(a)
                r=radius(h)
                pts.append(circle(r+.006,angle+span*cos(a)/r,h))
                weights.append(.0155+.0125*sin(pi*t)**.78)
            _tube(g,'white',pts,weights,8)
    g.rod('苑·stone',pt(0,0,-.079),pt(0,0,-.026),.563,88,.546)
    g.rod('white',pt(0,0,-.027),pt(0,0,.017),.544,96,.533)
    g.rod('metal',pt(0,0,.016),pt(0,0,.735),.0075,12,.0041)
    g.rod('bronze',pt(0,0,.017),pt(0,0,.033),.017,16,.011)
    g.finish('惜时  /  汉白玉卷云纹晷座、晷面与晷针',col,o)
    for r in (.094,.130,.245,.324,.416,.466,.498):
        path=[circle(r,k*tau/100,.01715) for k in range(100)]
        _tube(g,'苑·sun',path,[.00246]*100,5,True)
    for i in range(240):
        t=pi/2+i*tau/240
        g.rod('苑·sun',circle(.417,t,.0171),circle(.466,t,.0171),.0024 if i%10 else .003,5)
        if i%20==10:
            g.rod('苑·sun',circle(.244,t,.0171),circle(.325,t,.0171),.00252,5)
    ob=g.finish('惜时  /  七圈刻度、十二时辰分隔与外刻线',col,o)
    ob['判读']='baike_42 近侧朱线的间距对应整圈约 240 格，模型按 240 格近似。'
    ob['外圈细分']=240
    def char(text,t,r,size):
        ob=label(col,'晷盘 · '+text,text,*circle(r,t,.0176),size,size,'苑·sun',pi,.004,'hei')
        u=-sin(t)*X+cos(t)*Y
        v=-cos(t)*X-sin(t)*Y
        ob.rotation_euler=Matrix((u,v,N)).transposed().to_euler()
    for i,c in enumerate('子丑寅卯辰巳午未申酉戌亥'):
        t=pi/2-i*tau/12.
        char(c,t,.283,.046)
    # The two characters below 午 are the most legible in the outer band.
    char('正',-pi/2,.351,.027)
    char('午',-pi/2,.388,.027)
    label(col,'惜时  /  晷台题字','时 惜',0,203.504,.785,.395,.148,'brass',pi,.018)


def _cut_character(block,letter):
    """Use the closed glyph as a temporary engraving tool, retaining the recessed faces.

    All transforms and colour boundaries are baked into the resulting editable stone.
    No Boolean dependencies or fonts are needed in the delivered scene.
    """
    cut=block.modifiers.new('刻字','BOOLEAN')
    cut.operation='DIFFERENCE'
    cut.solver='EXACT'
    cut.object=letter
    cut.material_mode='TRANSFER'
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    output=bpy.data.meshes.new_from_object(block.evaluated_get(dg),depsgraph=dg)
    old=block.data
    key=old.name
    block.modifiers.remove(cut)
    block.data=output
    bpy.data.objects.remove(letter,do_unlink=True)
    if not old.users:bpy.data.meshes.remove(old)
    output.name=key
    output.update()


def book(col):
    g=Geo()
    y0=185.46
    o=(0,y0,0)
    g.base('苑·travertine',0,y0,.236,5.519,2.371,.189)
    g.base('苑·peach',0,y0,.424,5.239,2.104,.284)
    g.base('苑·页边',0,y0,.706,5.081,2.013,.061)
    g.finish('校训石  /  素石下座与压顶',col,o,.012)
    # A shallow vertical fold in the front; the book edges roll into the top.
    # Inside each letter field the face is an exact plane, enabling controlled carving.
    sx=.087;sz=.0805
    def Y(x,z):
        spine=max(0,1-abs(x)/.492)**3
        rounding=max(0,(abs(x)-2.21)/.25)**3
        return y0-.984+sx*abs(x)+sz*(z-.74)+.179*spine+.066*rounding
    def top(t):
        u=abs(t)
        return 3.57-.241*u*u-.236*math.exp(-u*u*63)+.068*sin(u*pi*3.65)+.022*cos(3*pi*t)+.021*t
    # No separate stick-on vertical bars. A bevel is carried around both outer edges.
    rings=[]
    for i in range(-36,37):
        t=i/36
        base=2.456*t
        h=top(t)
        outer=2.292*t
        rings.append([(base,Y(base,.731),.731),(base,y0+.906,.731),
             (outer,y0+.712,h-.146),(outer,y0+.696,h-.077),
             (outer,y0+.644,h-.035),(outer,y0+.547,h-.013),
             (outer,Y(outer,h)+.121,h),(outer,Y(outer,h)+.058,h-.008),
             (outer,Y(outer,h)+.019,h-.035),(outer,Y(outer,h-.088),h-.088)])
    n=len(rings[0]);last=(len(rings)-1)*n
    vert=[v for row in rings for v in row];faces=[]
    for i in range(len(rings)-1):
        for k in range(n):
            a=i*n+k;b=i*n+(k+1)%n
            if 1<k<n-1:g.sm.append(len(faces))
            faces.append((a,b,b+n,a+n))
    faces.extend([tuple(reversed(range(n))),tuple(last+k for k in range(n))])
    g.mesh('苑·peach',vert,faces)
    ob=g.finish('校训石  /  书页形石刻 · 自强不息  追求卓越',col,o)
    for s,text in ((1,'自强不息'),(-1,'追求卓越')):
        for k,c in enumerate(text):
            z=3.144-.593*k
            x=s*(1.159+.012*k)
            a=math.atan(s*sx)
            tilt=math.atan(sz*cos(a))
            # The cutter crosses the polish by 12 mm and projects beyond it by 30 mm.
            normal=Vector((sin(a)*cos(tilt),-cos(a)*cos(tilt),sin(tilt)))
            p=Vector((x,Y(x,z),z))+.009*normal
            cutter=label(col,'字模 · '+c,c,*p,.442,.462,'苑·刻漆',a,.042,'kai',tilt)
            _cut_character(ob,cutter)
    ob['题字']='右起两列，自强不息，追求卓越。颜色为凹槽内的独立材质。'
    ob['凹刻深度_m']=.012
    ob['依据']='个人摄影 st1_000，细节、用字和红色填漆按照片，书脊与厚度为估读。'
