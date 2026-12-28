"""Clipped crowns identified in the arms of the southern court and the flagstaff photo."""
from dc import *
from courtyard_tools import _tube,_blade

CACHE={}


def _form(col,tall,variant):
    import flora
    if 'tree_bark' not in MATS:flora.material_pool()
    rng=random.Random(822791+22*tall+29*variant)
    g=Geo()
    # Normalised specimen. The taller trees have a clean stem and a high crown.
    crown=.664 if tall else .544
    up=(.252,.281,.243)[variant] if tall else .369
    spread=(.209,.194,.225)[variant] if tall else .413*(1+.039*variant)
    reach=spread*(.969+.019*variant)
    kind=('round','round','broad')[variant] if tall else ('shrub','green')[variant]
    count=22 if tall else 18
    levels=15 if tall else 13
    def wood(z):
        return Vector((.008*sin(11*z+variant),.007*sin(16*z),z))
    _tube(g,'tree_bark',[wood(t) for t in (0,.051,.193,.238,.309,crown)],
          [.029,.023,.017,.016,.013,.008],9)
    for i in range(7):
        a=2.399*i
        t=.286+.014*i if tall else .108+.011*i
        p=wood(t)
        q=Vector((spread*.316*cos(a),reach*.319*sin(a),crown-up*.722))
        r=Vector((q.x*1.878,q.y*1.723,crown-up*.407))
        _tube(g,'tree_bark',[p,q,r],[.012,.008,.003],6)
    # Inner layer absorbs light behind the exterior leaves. Its edge is irregular along every meridian.
    def position(t,a,scale=1.):
        f=math.sqrt(max(0.,1.-abs(t)**(2.527 if tall else 2.183)))
        lobes=1+.054*sin(6*a+1.322*t+variant)+.033*cos(12*a-2.199*t)+.039*cos(9*t+variant)
        return Vector((spread*f*lobes*cos(a)*scale,reach*f*lobes*sin(a)*scale,crown+up*t*scale))
    vertices=[(0.,0.,crown-up)]
    for j in range(levels):
        t=-cos(pi*(j+1)/(levels+1))
        for k in range(count):
            p=position(t,tau*(k+rng.uniform(-.132,.164))/count,rng.uniform(.926,1.016))
            vertices.append(tuple(p))
    vertices.append((0.,0.,crown+up))
    end=len(vertices)-1
    faces=[]
    for i in range(count):
        a=1+i;b=1+(i+1)%count
        faces.extend(((0,b,a),(end,a+count*(levels-1),b+count*(levels-1))))
        for j in range(levels-1):
            u=a+j*count;v=b+j*count
            faces.extend(((u,v,v+count),(u,v+count,u+count)))
    m0=kind+' LEAF 0'
    g.mesh(m0,vertices,faces)
    for i in range(len(faces)):
        j=i-len(faces)
        g.mi[j]=g.slot(kind+' LEAF '+str(rng.choice((0,0,1,1,2))))
    # Tight whorls at staggered heights, with short shoots emerging beyond the clipped plane.
    lamina=[]
    shoot_count=453 if tall else 362
    for i in range(shoot_count):
        t=(i+.53)/shoot_count*2-1
        a=2.399963*i+rng.uniform(-.094,.096)
        p=position(t,a,.876)
        q=position(t,a,rng.uniform(.979,1.084))
        g.rod('植栽 · 嫩枝',p,q,.00334 if tall else .00624,4,.0016 if tall else .00305)
        for j in range(6):
            u=a+(j-2.44)*.596+rng.uniform(-.162,.178)
            tilt=t*.711+rng.uniform(-.266,.943)
            width=spread*rng.uniform(.071,.128)
            length=spread*rng.uniform(.172,.275)
            base=q if j>1 else p.lerp(q,.661)
            shade=int(max(0,min(6.,3.948+1.19*t+rng.uniform(-2.15,1.917))))
            lamina.append(len(g.v))
            _blade(g,kind+' LEAF '+str(shade),base,u,tilt,length,width)
    name='一中修剪  /  '+('高干树冠' if tall else '球灌')+' · '+str(variant+1)
    ob=g.finish(name,col)
    # Use the shared vein shader's stem/leaf mask while retaining closed six-point leaf prisms.
    uv=np.zeros((len(ob.data.vertices),3),np.float32)
    idx=np.array(lamina,dtype=np.int32)[:,None]+np.arange(6)[None,:]
    uv[idx]=[(0.,0.,1.),(-.51,.413,1.),(0.,1.,1.),(.51,.413,1.),(0.,.413,1.),(0.,.413,1.)]
    ob.data.attributes.new('dc_blade','FLOAT_VECTOR','POINT').data.foreach_set('vector',uv.ravel())
    ob['植栽类型']='修剪乔木' if tall else '修剪球灌'
    return ob


def clipped(col,x,y,h,z,tall=False,stretch=1.):
    rng=random.Random((round(x*100)*310683+round(y*100)*71897)&0xffffffff)
    key=(tall,rng.randrange(2 if not tall else 3))
    ob=CACHE.get(key)
    if ob is None or ob.name not in bpy.data.objects:
        ob=CACHE[key]=_form(col,*key)
    else:ob=dupe(ob,ob.data.name,col)
    ob.location=(x,y,z)
    ob.scale=(h*stretch*rng.uniform(.905,1.058),h*stretch*rng.uniform(.942,1.084),h)
    ob.rotation_euler[2]=rng.uniform(0,tau)
