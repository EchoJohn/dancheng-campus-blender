"""郸城一高 | shared metric geometry tools. Run in Blender's bundled Python."""
import bpy, math, os, random, pathlib
from math import sin, cos, pi, tau, sqrt, atan2
from mathutils import Vector, Matrix, Euler
from array import array
import numpy as np

HERE=pathlib.Path(__file__).resolve().parent
BASE=HERE.parent
MATS={}
PLANTS=[]
FONTS={}
LETTER_MESHES={}
TEMPLATES={}
STATS={}
RECTANGLES={}

def collection(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent if parent is not None else bpy.context.scene.collection).children.link(c)
    return c

def lin(c):
    v=tuple(int(c.lstrip('#')[i:i+2],16)/255 for i in (0,2,4)) if isinstance(c,str) else c[:3]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1.,)

def scale_rgb(c,x):
    return tuple(v*x for v in c[:3])+(1.,)

def node(nt,typ,x,y,**props):
    a=nt.nodes.new(typ)
    a.location=(x,y)
    for k,v in props.items(): setattr(a,k,v)
    return a

def mat(key,hexcolor,rough=.65,metal=0,grain=0):
    if key in MATS: return MATS[key]
    m=MATS[key]=bpy.data.materials.new(key)
    m.use_nodes=True
    c=m.diffuse_color=lin(hexcolor)
    m.metallic=metal
    m.roughness=rough
    nt=m.node_tree
    b=next(z for z in nt.nodes if z.type=='BSDF_PRINCIPLED')
    b.location=(120,100)
    b.inputs['Base Color'].default_value=c
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    if grain:
        pos=node(nt,'ShaderNodeNewGeometry',-1120,140)
        tex=node(nt,'ShaderNodeTexNoise',-890,220)
        tex.inputs['Scale'].default_value=.56 if key not in ('soil','roof','asphalt','grass') else .92
        tex.inputs['Detail'].default_value=4.
        tex.inputs['Roughness'].default_value=.7
        ramp=node(nt,'ShaderNodeValToRGB',-590,230)
        for el,p,pw in zip(ramp.color_ramp.elements,[.265,.735],[1-.40*grain,1+.31*grain]):
            el.position=p; el.color=scale_rgb(c,pw)
        nt.links.new(pos.outputs['Position'],tex.inputs['Vector'])
        nt.links.new(tex.outputs['Fac'],ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'],b.inputs['Base Color'])
        if grain>=.42:
            micro=node(nt,'ShaderNodeTexNoise',-866,-146)
            micro.inputs['Scale'].default_value=35. if key=='grass' else 81.
            micro.inputs['Detail'].default_value=2
            micro.inputs['Roughness'].default_value=.68
            bump=node(nt,'ShaderNodeBump',-200,-130)
            bump.inputs['Strength'].default_value=grain*.54
            bump.inputs['Distance'].default_value=.013 if key=='grass' else .003
            nt.links.new(pos.outputs['Position'],micro.inputs['Vector'])
            nt.links.new(micro.outputs['Fac'],bump.inputs['Height'])
            nt.links.new(bump.outputs['Normal'],b.inputs['Normal'])
    return m

def bsdf(m):
    if isinstance(m,str): m=MATS[m]
    return next(z for z in m.node_tree.nodes if z.type=='BSDF_PRINCIPLED')

def init():
    sc=bpy.context.scene
    sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length=1.; sc.unit_settings.length_unit='METERS'
    sc.render.fps=25
    sc['模型用途']='郸城县第一高级中学 · 北校区 | 公开影像外观复原 | 非测绘成果'
    sc['基准']='南界中轴为 (0,0,0) · X 向校园东侧 · Y 沿广场往北 · Z 向上 · 1 BU = 1 m'
    for k,c,r,mt,g in [
        ('wall','ECEBE6',.76,0,.21),('ivory','EAE4D7',.75,0,.3),('red','AC4838',.72,0,.29),('brick','923D32',.72,0,.34),
        ('base','8E382B',.71,0,.33),('cream','E3D4B9',.77,0,.28),('stone','949492',.60,0,.61),
        ('grey','BBBAB6',.70,0,.28),('roof','57585D',.74,0,.85),('cap','C6C6C2',.58,.08,.25),('black','1F2123',.5,0,0),
        ('white','F7F6F2',.48,.04,0),('alum','DDE0E0',.32,.43,0),('metal','A9B0B3',.30,.77,0),
        ('steel','424D51',.45,.67,0),('brass','E4B763',.27,.72,0),('bronze','79603D',.32,.67,0),
        ('glass','304752',.19,.24,0),('glass2','58717D',.24,.25,0),('glass3','142028',.27,.09,0),
        ('teal','24646B',.17,.37,0),('seam','686762',.78,0,0),('concrete','A7A49E',.72,0,.5),('paver','C7BDA9',.66,0,.34),
        ('rose','B48272',.71,0,.34),('asphalt','696A6C',.81,0,.74),('grass','63843D',.83,0,.85),('soil','614937',.86,0,.86),
        ('wood','86542F',.62,0,.55),('pool','215954',.13,.29,.4),('signred','C92222',.52,.12,0),('signblue','1076A6',.45,.09,0),
        ('paint','EAE9E0',.68,0,0),('vermilion','CF201B',.63,0,0),('trim','AFB7B8',.39,.44,0),('light','FFF5D4',.42,.12,0)]:
        mat(k,c,r,mt,g)
    for k in ['glass','glass2','glass3','teal']:
        b=bsdf(k)
        b.inputs['Coat Weight'].default_value=.4 if k!='glass3' else .09
        b.inputs['Coat Roughness'].default_value=.16
    b=bsdf('light')
    b.inputs['Emission Color'].default_value=lin('FFF0CC');b.inputs['Emission Strength'].default_value=.28

def dupe(obj,name,col,offset=(0,0,0)):
    o=obj.copy(); o.data=obj.data; o.name=name
    col.objects.link(o);o.location=Vector(obj.location)+Vector(offset)
    return o

class Geo:
    """Parts of a building as editable, material-indexed polygon batches."""
    __slots__=('v','f','mi','materials','sm','starts','_lamina')
    def __init__(self):
        self.v=[]; self.f=[]; self.mi=[]; self.materials={}; self.sm=[];self.starts=[]
        if hasattr(self,'_lamina'):del self._lamina
    def slot(self,m):
        return self.materials.setdefault(m,len(self.materials))
    def mesh(self,m,verts,faces,smooth=False):
        i=len(self.v); k=self.slot(m)
        self.v.extend(verts)
        for face in faces:
            if smooth: self.sm.append(len(self.f))
            self.f.append(tuple(i+j for j in face)); self.mi.append(k)
    def face(self,m,points):
        s=len(self.v); self.v.extend(points)
        self.f.append(tuple(range(s,len(self.v)))); self.mi.append(self.slot(m))
    def box(self,m,x,y,z,w,d,h,a=0):
        if min(w,d,h)<=0: raise ValueError(f'Nonpositive dimensions {w,d,h} {m} at {x,y,z}')
        i=len(self.v)
        # Only reserve solid rectangular panels for the 1.24 mm facade fitting pass.
        # Thin foil, track liners and gaskets retain their own modelled offsets.
        if min(w,d,h)>.0026 and abs(sin(2*a))<.000001:self.starts.append(i)
        k=self.slot(m)
        lo=z-h*.5; hi=z+h*.5
        w*=.5; d*=.5
        if a:
            u,v=cos(a),sin(a)
            xy=[(x+u*i1-v*j1,y+v*i1+u*j1) for i1,j1 in [(-w,-d),(w,-d),(w,d),(-w,d)]]
            self.v.extend([(p,q,t) for t in (lo,hi) for p,q in xy])
        else:
            x0=x-w; x1=x+w; y0=y-d; y1=y+d
            self.v.extend([(x0,y0,lo),(x1,y0,lo),(x1,y1,lo),(x0,y1,lo),
                           (x0,y0,hi),(x1,y0,hi),(x1,y1,hi),(x0,y1,hi)])
        self.f.extend([(i,i+3,i+2,i+1),(i+4,i+5,i+6,i+7),(i,i+1,i+5,i+4),
                       (i+1,i+2,i+6,i+5),(i+2,i+3,i+7,i+6),(i+3,i,i+4,i+7)])
        self.mi.extend([k]*6)
    def base(self,m,x,y,z,w,d,h,a=0): self.box(m,x,y,z+h*.5,w,d,h,a)
    def slab(self,m,points,z,h):
        p=list(points)
        if p[0]==p[-1]: p.pop()
        if sum(u[0]*v[1]-u[1]*v[0] for u,v in zip(p,p[1:]+p[:1]))<0: p.reverse()
        n=len(p)
        f=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        f.extend([(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
        self.mesh(m,[(x,y,u) for u in (z,z+h) for x,y in p],f)
    def rod(self,m,p,q,r,n=10,r2=None):
        if r2 is None: r2=r
        p=Vector(p); q=Vector(q)
        a=q-p
        if a.length_squared<1e-14: return
        a.normalize()
        u=Vector((1,0,0)) if abs(a.z)>.9999999 else Vector((-a.y,a.x,0)).normalized()
        v=a.cross(u)
        vecs=[cos(tau*i/n)*u+sin(tau*i/n)*v for i in range(n)]
        verts=[tuple(p+r*t) for t in vecs]
        if r2==0:
            verts.append(tuple(q))
            sides=[(i,(i+1)%n,n) for i in range(n)]
            ends=[tuple(reversed(range(n)))]
        else:
            verts.extend([tuple(q+r2*t) for t in vecs])
            sides=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
            ends=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        if n>6: self.sm.extend(range(len(self.f),len(self.f)+n))
        self.mesh(m,verts,sides+ends)
    def cyl(self,m,x,y,z,r,h,n=32,r2=None):
        self.rod(m,(x,y,z-h*.5),(x,y,z+h*.5),r,n,r2)
    def ball(self,m,x,y,z,rx,ry=None,rz=None,n=12,rings=6):
        if ry==None: ry=rx
        if rz==None: rz=rx
        verts=[(x,y,z-rz)]
        for j in range(1,rings):
            v=pi*j/rings
            verts.extend([(x+rx*sin(v)*cos(tau*i/n),y+ry*sin(v)*sin(tau*i/n),z-rz*cos(v)) for i in range(n)])
        top=len(verts); verts.append((x,y,z+rz))
        idx=lambda i,j:1+j*n+i%n
        f=[]
        for i in range(n):
            f.extend([(0,idx(i+1,0),idx(i,0)),(top,idx(i,rings-2),idx(i+1,rings-2))])
            for j in range(rings-2):
                f.append((idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)))
        self.mesh(m,verts,f,True)
    def line(self,m,points,r,n=8,closed=False):
        pts=list(points)
        if closed: pts.append(pts[0])
        for p,q in zip(pts,pts[1:]): self.rod(m,p,q,r,n)
    def finish(self,name,col,origin=(0,0,0),bevel=0):
        if not self.f: raise ValueError('Empty geometry: '+name)
        me=bpy.data.meshes.new(name)
        for m in self.materials: me.materials.append(MATS[m] if isinstance(m,str) else m)
        ox,oy,oz=origin
        if ox or oy or oz: self.v=[(x-ox,y-oy,z-oz) for x,y,z in self.v]
        me.from_pydata(self.v,[],self.f)
        me.polygons.foreach_set('material_index',array('i',self.mi))
        if self.sm:
            flags=np.zeros(len(self.f),dtype=np.bool_); flags[self.sm]=True
            me.polygons.foreach_set('use_smooth',flags)
        me.update()
        o=bpy.data.objects.new(name,me); col.objects.link(o);o.location=origin
        if self.starts:RECTANGLES[me.name]=self.starts
        if bevel>0:
            mod=o.modifiers.new('边缘高光','BEVEL');mod.width=bevel;mod.segments=2
            mod.limit_method='ANGLE'; mod.angle_limit=.68; mod.harden_normals=True
            mod.use_clamp_overlap=True
        self.__init__()
        return o

def fontdata(font):
    if font not in FONTS:
        file={'kai':'simkai.ttf','song':'simsun.ttc','hei':'simhei.ttf','latin':'times.ttf','bold':'arialbd.ttf'}.get(font,font)
        common=os.environ.get('DC_FONT_FILE','').strip()
        path=pathlib.Path(common) if common else pathlib.Path(os.getenv('DC_FONTS','C:/Windows/Fonts'))/file
        if not path.exists(): raise FileNotFoundError(str(path)+' – set DC_FONTS to a font directory or DC_FONT_FILE to a CJK font.')
        FONTS[font]=bpy.data.fonts.load(str(path),check_existing=True)
    return FONTS[font]

def label(col,name,body,x,y,z,width,height,m='brass',a=0,depth=.04,font='kai',tilt=0):
    key=(body,width,height,m,depth,font)
    if key not in LETTER_MESHES:
        cu=bpy.data.curves.new('刻字 | '+body,'FONT')
        cu.body=body; cu.font=fontdata(font); cu.align_x='CENTER';cu.align_y='CENTER'
        cu.resolution_u=5
        cu.size=1; cu.extrude=.025
        t=bpy.data.objects.new('Layout',cu)
        me=bpy.data.meshes.new_from_object(t)
        if not me.vertices: raise ValueError('Missing glyph for '+body)
        pos=np.empty(len(me.vertices)*3,dtype=np.float32)
        me.vertices.foreach_get('co',pos)
        pos=pos.reshape(-1,3)
        pmin=pos.min(0);pmax=pos.max(0)
        pos-=(pmin+pmax)*.5
        pos*=np.array([width,height,depth])/np.maximum(pmax-pmin,1e-6)
        me.vertices.foreach_set('co',pos.ravel());me.update()
        import bmesh
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1.0e-6)
        if any(len(e.link_faces)==2 and not e.is_contiguous for e in bm.edges):
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bm.to_mesh(me);bm.free();me.update()
        me.name='立体字 · '+body.replace('\n','')
        me.materials.append(MATS[m] if isinstance(m,str) else m)
        LETTER_MESHES[key]=me
        bpy.data.objects.remove(t,do_unlink=True);bpy.data.curves.remove(cu)
    ob=bpy.data.objects.new(name,LETTER_MESHES[key])
    ob.location=(x,y,z); ob.rotation_euler=(pi/2-tilt,0,a);col.objects.link(ob)
    return ob

def tree(col,x,y,h=8,kind='broad',z=0):
    PLANTS.append(('tree',col,x,y,h,kind,z))

def hedge(col,x,y,w,d,h=.65,z=0,kind='green'):
    PLANTS.append(('hedge',col,x,y,w,d,h,z,kind))

def lamp(col,x,y,a=0,h=6.5):
    PLANTS.append(('lamp',col,x,y,a,h))

def plant_all():
    if not PLANTS: return
    if (HERE/'flora.py').exists():
        from flora import place
        place(PLANTS)
    else:
        print('Plant placement reserved for master scene:',len(PLANTS))
    PLANTS.clear()
