"""Procedurally branched planting using reusable meshes. Midribs and hooked ends follow the blades in 3D."""
from dc import *
from craft import sweep,lathe,capbox

def blade(g,k,root,az,el,length,width,roll=.0,curl=.082,rich=False):
    """Cupped oval/lanceolate lamina. The first vertex attaches to the shoot."""
    a,b=cos(az),sin(az);c,d=cos(el),sin(el)
    forward=Vector((c*a,c*b,d));side=Vector((-b,a,0))
    out=forward.cross(side)
    side=side*cos(roll)+out*sin(roll);out=forward.cross(side)
    org=Vector(root);forward*=length;side*=width*.5
    k1=org+forward*.344+out*(width*.118)
    k2=org+forward*.705+out*(width*.097-length*curl*.29)
    end=org+forward+out*(width*.062-length*curl)
    nt=out*width
    if rich:
        verts=[org,k1-side*.916-nt*.137,k1+nt*.026,k1+side*.982-nt*.122,
               k2-side*.716-nt*.155,k2+nt*.023,k2+side*.84-nt*.126,end]
        faces=[(0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3),(4,7,5),(5,7,6)]
    else:
        mid=(k1+k2)*.5+nt*.034
        verts=[org,k1-side*.998-nt*.165,mid,k1+side*.94-nt*.145,end]
        faces=[(0,1,2),(0,2,3),(1,4,2),(2,4,3)]
    if not hasattr(g,'_lamina'):g._lamina=[[],[],[]]
    g._lamina[int(rich)].append(len(g.v))
    g.mesh(k,verts,faces,True)

def finish_blades(g,name,c):
    # Accurate leaf-local coordinates for the main vein and its side branches.
    # z permits a zero mask on stems and other geometry in the same mesh.
    indices=getattr(g,'_lamina',None)
    if indices:del g._lamina
    ob=g.finish(name,c)
    if indices:
        uv=np.zeros((len(ob.data.vertices),3),dtype=np.float32)
        for ix,shape in zip(indices,(
            [(0,0),(-.489,.344),(0,.524),(.479,.344),(0,1)],
            [(0,0),(-.458,.344),(0,.344),(.491,.344),(-.358,.705),(0,.705),(.42,.705),(0,1)],
            [(-.49,0),(.49,0),(-.38,.35),(.38,.35),(-.297,.72),(.297,.72),(0,1)])):
            if not ix:continue
            inds=np.asarray(ix,dtype=np.int32)[:,None]+np.arange(len(shape),dtype=np.int32)
            uv[inds,:2]=shape
            uv[inds,2]=1.
        ob.data.attributes.new('dc_blade','FLOAT_VECTOR','POINT').data.foreach_set('vector',uv.ravel())
    return ob

def cuticle(nt,b,hsv):
    # Folded leaves use the central rib as their physical axis. Secondary veins
    # taper slightly towards the tip. Distances here are local, not world UVs.
    def shader(typ,**kw):return node(nt,'ShaderNode'+typ,0,0,**kw)
    def mathop(name,a,t=.0):
        x=shader('Math',operation=name)
        for src,plug in zip((a,t),x.inputs):
            if isinstance(src,(int,float)):plug.default_value=src
            else:nt.links.new(src,plug)
        return x.outputs[0]
    a=shader('Attribute',attribute_name='dc_blade');a.label='叶片横向 / 叶柄至叶尖 / 叶片遮罩'
    xy=shader('SeparateXYZ');nt.links.new(a.outputs['Vector'],xy.inputs[0])
    u,v,valid=xy.outputs
    side=mathop('ABSOLUTE',u)
    width=mathop('SUBTRACT',.022,mathop('MULTIPLY',v,.014))
    main=mathop('MAXIMUM',0.,mathop('SUBTRACT',1.,mathop('DIVIDE',side,width)))
    t=mathop('SUBTRACT',v,mathop('MULTIPLY',side,.585))
    waves=mathop('SINE',mathop('MULTIPLY',t,26.9))
    fine=mathop('POWER',mathop('ABSOLUTE',waves),39.)
    pattern=mathop('MULTIPLY',valid,mathop('ADD',main,mathop('MULTIPLY',fine,.281)))
    bump=shader('Bump');bump.label='中脉与侧脉'
    bump.inputs['Strength'].default_value=.212;bump.inputs['Distance'].default_value=.00038
    nt.links.new(pattern,bump.inputs['Height'])
    if b.inputs['Normal'].is_linked:nt.links.new(b.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    nt.links.new(bump.outputs[0],b.inputs['Normal'])
    color=shader('MixRGB',blend_type='MULTIPLY')
    color.inputs[2].default_value=(1.58,1.45,1.19,1.)
    nt.links.new(pattern,color.inputs[0]);nt.links.new(hsv.outputs['Color'],color.inputs[1])
    nt.links.new(color.outputs[0],b.inputs['Base Color'])

def spray(g,R,kind,center,az,level,hero):
    """Thinner shoots and pairs of leaves grow from individual tips rather than a free particle cloud."""
    shrub=kind=='shrub'
    span={'broad':.621,'poplar':.491,'round':.607,'red':.616,'shrub':.847}[kind]
    size={'broad':.225,'poplar':.192,'round':.181,'red':.186,'shrub':.357}[kind]
    base=Vector(center)
    shoots=7 if hero else 5
    t0=R.uniform(-.33,.25)
    for i in range(shoots):
        angle=az+i*2.399963+R.uniform(-.426,.426)
        z=R.uniform(-.35,.77) if i else .95
        l=span*R.uniform(.54,1.04)
        r=l*sqrt(1.-z*z)
        tip=base+Vector((cos(angle)*r,sin(angle)*r,z*l))
        if hero:
            mid=base.lerp(tip,.51)+Vector((-.056*sin(angle),.056*cos(angle),-.046))
            sweep(g,'tree_bark',[base,mid,tip],[.011,.0062,.0024],4)
        else:
            mid=base.lerp(tip,.51)
            g.rod('tree_bark',base,tip,.009,3,.0029)
        leaves=8 if hero else 7
        for j in range(leaves):
            t=(j+.5)/leaves
            frac=.091+.918*t
            pt=base.lerp(mid,frac/.51) if frac<.51 else mid.lerp(tip,(frac-.51)/.49)
            ang=angle+((1 if j%2 else -1)*R.uniform(.781,1.787) if j!=leaves-1 else 0)
            elev=R.uniform(-.41,.92)+z*.35+level*.068+t0
            length=size*R.uniform(.645,1.37)*(1-.24*t**3)
            w=length*R.uniform(.42,.72) if kind!='broad' else length*R.uniform(.65,.961)
            tone=R.gauss(1.83+level*1.68+t*.86+z*.491,1.16)
            k=kind+' LEAF '+str(min(6,max(0,round(tone))))
            blade(g,k,pt,ang,elev,length,w,R.uniform(-1.1,1.1),R.uniform(.019,.224),hero or j%5==1)

def paint_base(g,R,kind,anchor):
    # A flared root crown, arresting the hard cylinder/tray intersection in the earlier specimens.
    if kind in ('red','shrub','conifer'):return
    n=8 if kind=='broad' else 6
    for i in range(n):
        a=i*tau/n+R.uniform(-.14,.14);r=R.uniform(.22,.371)
        b=Vector((cos(a),sin(a),0))
        t=anchor(.38)+b*.101
        sweep(g,'tree_paint',[t,anchor(.127)+b*.157,(b.x*r,b.y*r,-.021)],
              [.062,.079,.031],7)

def conifer(g,R):
    g.rod('tree_bark',(0,0,-.021),(0,0,7.81),.15,11,.016)
    for j in range(15):
        h=.81+j*.481
        spread=(1-j/15)**.79*1.17+.114
        count=round(6+(14-j)*.274)
        for i in range(count):
            a=(i+R.random()*.63)*tau/count+j
            p=Vector((0,0,h))
            d=Vector((cos(a),sin(a),0))
            q=p+d*spread*R.uniform(.72,1.173)+Vector((0,0,R.uniform(-.12,.29)))
            g.rod('tree_bark',p,q,.035,5,.008)
            for k in range(1,7):
                base=p.lerp(q,k/7)
                for sign in (-1,1):
                    an=a+sign*R.uniform(.62,1.27)
                    tip=base+Vector((.37*cos(an),.37*sin(an),R.uniform(.144,.426)))*(1.23-k*.081)
                    g.rod('tree_bark',base,tip,.008,3,.0025)
                    for j0 in range(6):
                        org=base.lerp(tip,.18+.151*j0)
                        az=an+(-1 if j0%2==0 else 1)*R.uniform(.46,1.24)
                        key='conifer LEAF '+str(R.choice((1,1,2,2,3,3,4,4,5)))
                        blade(g,key,org,az,R.uniform(.35,1.334),R.uniform(.164,.38),R.uniform(.062,.146),R.uniform(-1.,1.),.053)
    for i in range(24):
        a=i*2.39
        blade(g,'conifer LEAF 4',(0,0,7.61+i*.009),a,.919,.397,.139,.1,.022)

def hedge_unit(c,kind,num):
    R=random.Random(131852+num*381+sum(map(ord,kind)))
    g=Geo();p=kind+' LEAF ';red=kind=='photinia'
    # Rooted, open, woody interior with alternating branchlets. Every visible part is
    # a leaf or twig. Normalized units are scaled per linked plant bed in flora.py.
    trunks=[];nr,nc=(8,5) if red else (8,4)
    for i in range(nr):
        for j in range(nc):
            x=(i+R.uniform(.34,.66))/nr-.5;y=(j+R.uniform(.31,.69))/nc-.5
            origin=Vector((x*.94,y*.87,-.025))
            tip=Vector((x*.958,y*.913,R.uniform(.443,.622)))
            g.rod('植栽 · 嫩枝',origin,tip,.013 if red else .009,5,.0046)
            trunks.append((origin,tip))
            # A low shade layer also breaks up gaps below the clipped leaf surface.
            for k in range(6):
                a=R.uniform(-.48,.48)+k*2.398
                e=R.uniform(.0,.69)
                pt=origin.lerp(tip,R.uniform(.51,.97))
                v=pt+Vector((cos(a)*.135,sin(a)*.115,.142))
                g.rod('植栽 · 嫩枝',pt,v,.004,3,.0017)
                for m in range(4):
                    t=pt.lerp(v,(m+1)*.25)
                    ln=R.uniform(.091,.177)
                    blade(g,p+str(R.choice((0,1,1,1,2))),t,a+(m-1.55)*1.92,
                          e+R.uniform(-.51,.66),ln,ln*R.uniform(.39,.69),R.uniform(-1,1),.185)
    # Sprout distribution is stratified separately on each face. Propagate from
    # the nearest trunk towards the clipped surface, with bronzed young tips.
    samples=[(0,19,14),(1,20,9),(-1,20,9),(2,11,6),(-2,11,6)] if red else [
              (0,15,8),(1,14,6),(-1,14,6),(2,7,5),(-2,7,5)]
    for face,u,v in samples:
        for j in range(u*v):
            a=R.uniform(0,tau)
            s=(j%u+R.uniform(.03,.97))/u-.5
            t=(j//u+R.uniform(.03,.97))/v-.5
            if face==0:
                x=s*.988;y=t*.903;z=R.uniform(.853,.948)-max(0,abs(y)-.31)*.48
                d=Vector((.035*cos(a),.04*sin(a),.983))
            else:
                sg=1 if face>0 else -1
                z=.536+t*.746
                depth=sg*(R.uniform(.435,.489)-max(0,z-.727)*.341-max(0,.28-z)*.257)
                if abs(face)==1:
                    x=s*.993;y=depth;d=Vector((.1*cos(a),sg*.846,.461))
                else:
                    x=depth;y=s*.91;d=Vector((sg*.895,.078*sin(a),.382))
            end=Vector((x,y,z))+d*R.uniform(.009,.044)
            k0=min(nr-1,max(0,int((x+.5)*nr)))*nc+min(nc-1,max(0,int((y+.5)*nc)))
            o,q=trunks[k0]
            root=q if z>.68 else o.lerp(q,R.uniform(.52,.86)*min(1,max(.27,z/q.z)))
            twig=end.lerp(root,.385)
            g.rod('植栽 · 嫩枝',root,twig,.005,3,.0032)
            g.rod('植栽 · 嫩枝',twig,end,.0036,3,.0019)
            tip_col=red and (z>.724 or R.random()<.205) and R.random()<.742
            n=7 if red else 6
            for i in range(n):
                h=(i+.78)/n
                pt=twig.lerp(end,h)
                ang=a+i*2.3999+R.uniform(-.346,.273)
                if face and i%2==0:
                    ang=atan2(d.y,d.x)+R.uniform(-1.497,1.497)
                l=R.uniform(.069,.123) if red else R.uniform(.078,.148)
                color=round(.75+z*1.857+h*1.21+R.gauss(.0,.886))
                if tip_col and i>2:color=R.choice((4,4,5,5,5,6))
                elif red:color=min(3,color)
                k=p+str(min(6,max(0,color)))
                blade(g,k,pt,ang,R.uniform(-.584,1.091)+.135*h,l,l*R.uniform(.392,.594),
                      R.uniform(-1.079,1.058),R.uniform(.053,.288),red or i%4==0)
    return finish_blades(g,'修剪绿篱 · '+kind+' %d'%num,c)

def solar_details(g):
    # Bracket feet and a grid of monocrystalline cells, whose surface follows the panel angle.
    for xx in (-.144,.144):
        for yy in (-.144,.144):
            g.cyl('metal',xx,yy,.083,.032,.029,12)
            g.cyl('steel',xx,yy,.106,.019,.031,6)
    lathe(g,'trim',0,0,[(.139,.087),(.14,.127),(.114,.169),(.111,.274)],14)
    for x in (-.349,0,.349):
        g.rod('alum',(x,-.311,6.747),(x,.311,6.921),.0048,5)
    for j in range(1,5):
        y=-.311+j*.1244
        g.rod('alum',(-.488,y,6.834+y*.28),(.488,y,6.834+y*.28),.0033,5)
    for i in (-1,1):
        g.box('lamp_blue',i*.087,0,5.329,.077,.145,.15)
        for j in range(5):g.box('trim',i*(1.59+(j-2)*.087),0,6.065,.023,.208,.043)
        g.rod('steel',(i*.057,0,6.484),(i*.08,0,6.484),.016,6)
