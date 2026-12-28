"""南院窗墙及屋檐构件。在墙面局部坐标中，u 向观察者右方，v 向墙体内部。"""
from dc import *
from south_base import bind
from faculty_facade import Wall, finishes, tie_letters, SEAL, FLASH
from construction import grouped

LIME='一中·暖白面层'
LIGHT='一中·浅米窗套'
RED='一中·赤褐墙砖'
BASE='一中·深红墙脚'
RAIL='一中·外廊红砖'
SLATE='一中·炭灰檐板'
GREEN='一中·青绿竖窗'
BLUE='一中·水蓝镀膜'
MIST='一中·雾面窄窗'
BRASS='一中·镀金字'
ROOF='一中·浅灰屋面'
SIENNA='一中·陶红雨管'
PEARL='一中·哑光廊砖'
PHONE='一中·电话翠绿'
SCREEN='一中·屏体灰黑'
DUCT='一中·金属套管'

def facing_brick(key,width=.245,height=.063,joint=.0055,bond=.5,colors=None,
                 relief=.00132,world=False):
    """Add a running bond to an existing facing material before PBR assembly.
    Dimensions and full joint width are in metres.  Set world=True to align the
    courses across different object origins on axis-aligned facades.
    """
    m=MATS[key]
    # Individual narrow face tiles are legible under the pair of louvres.
    # Joinery and wall panels share the same building origin. Using the sum
    # of local X and Y wraps the bond at both right-angle returns. The colour
    # and bump anchors feed the aggregate PBR treatment in surfaces.finish().
    if m.get('窄面砖'):return m
    if not 0<joint<min(width,height) or not 0<=bond<=1:
        raise ValueError('Invalid facing bond dimensions')
    if colors is None:
        colors=[tuple(float(v)*amount for v in m.diffuse_color[:3])+(1.,)
                for amount in (.947,1.086,.458)]
    if len(colors)!=3:raise ValueError('Facing brick expects two face swatches and one mortar swatch')
    m['窄面砖']='模数 %g × %g mm，灰缝 %g mm'%(1000*width,1000*height,1000*joint)
    nt=m.node_tree
    b=bsdf(m)
    uv=node(nt,'ShaderNodeNewGeometry' if world else 'ShaderNodeTexCoord',-1380,660)
    axes=node(nt,'ShaderNodeSeparateXYZ',-1140,660)
    nt.links.new(uv.outputs['Position' if world else 'Object'],axes.inputs[0])
    add=node(nt,'ShaderNodeMath',-918,660,operation='ADD')
    nt.links.new(axes.outputs[0],add.inputs[0])
    nt.links.new(axes.outputs[1],add.inputs[1])
    wall=node(nt,'ShaderNodeCombineXYZ',-716,646)
    nt.links.new(add.outputs[0],wall.inputs[0])
    nt.links.new(axes.outputs['Z'],wall.inputs[1])
    brick=node(nt,'ShaderNodeTexBrick',-508,642)
    brick.label='窄面砖 · 转角连续'
    brick.offset=bond
    brick.offset_frequency=2
    for k,c in zip(('Color1','Color2','Mortar'),colors):
        brick.inputs[k].default_value=lin(c) if isinstance(c,str) else tuple(c[:3])+(1.,)
    for k,v in (('Scale',1.),('Brick Width',width),('Row Height',height),
                ('Mortar Size',joint*.5),('Mortar Smooth',.59)):
        brick.inputs[k].default_value=v
    nt.links.new(wall.outputs[0],brick.inputs['Vector'])
    # Suppress subpixel mortar lines at the campus-wide viewing distance.
    camera=node(nt,'ShaderNodeCameraData',-930,198)
    fade=node(nt,'ShaderNodeMapRange',-706,179)
    for j,v in enumerate((16.,61.,.95,.077),1):fade.inputs[j].default_value=v
    fade.clamp=True
    nt.links.new(camera.outputs['View Distance'],fade.inputs[0])
    mix=node(nt,'ShaderNodeMixRGB',-169,516)
    if b.inputs['Base Color'].is_linked:
        nt.links.new(b.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    else:mix.inputs[1].default_value=m.diffuse_color
    nt.links.new(fade.outputs[0],mix.inputs[0])
    nt.links.new(brick.outputs['Color'],mix.inputs[2])
    nt.links.new(mix.outputs[0],b.inputs['Base Color'])
    bump=node(nt,'ShaderNodeBump',-174,118)
    bump.inputs['Distance'].default_value=relief
    bump.invert=True
    nt.links.new(fade.outputs[0],bump.inputs['Strength'])
    nt.links.new(brick.outputs['Fac'],bump.inputs['Height'])
    if b.inputs['Normal'].is_linked:
        nt.links.new(b.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    nt.links.new(bump.outputs['Normal'],b.inputs['Normal'])
    return m

def materials():
    finishes()
    for k,c,r,metal,proto in (
        (LIME,'E6DECF',.73,.00,'wall'),(LIGHT,'ECE3D4',.65,.00,'wall'),
        (RED,'A44837',.73,.03,'red'),(BASE,'963D30',.71,.01,'base'),
        (RAIL,'AD4332',.68,.01,'red'),(SLATE,'48494E',.56,.44,'steel'),
        (GREEN,'477873',.26,.19,'teal'),(BLUE,'457888',.2,.21,'teal'),
        (MIST,'6B8382',.36,.13,'glass'),(BRASS,'D4AD62',.25,.81,'brass'),
        (ROOF,'838179',.74,.0,'roof'),(SIENNA,'8C473C',.46,.06,'enamel'),
        (PEARL,'C0BBAF',.54,.02,'square · 银灰'),(PHONE,'2C8360',.42,.02,'enamel'),
        (SCREEN,'252B30',.62,.08,'rubber'),(DUCT,'B2B2AA',.41,.46,'metal')):
        mat(k,c,r,metal)
        bind(k,proto)
    facing_brick(RED,colors=('A24534','AA503E','6E4031'))
    facing_brick(BASE,colors=('993F30','A14330','643727'))
    facing_brick(RAIL,colors=('A94130','B24A34','7B4432'))

def screen(w,u,v,h0,width,h1,cols,rows,moving=(),color=GREEN):
    """带可辨认开启扇的竖窗。每块玻璃有独立压边，框、上悬扇与固定扇共用分格。"""
    rise=(h1-h0)/rows
    pitch=width/cols
    w.base(SEAL,u,v+.052,h0,width-.014,.061,h1-h0)
    fixed={j for j in moving}
    for i in range(cols):
        x=u+(i-(cols-1)/2)*pitch
        for j in range(rows):
            a=h0+rise*j
            active=(j,i) in fixed or j in fixed and i in (0,cols-1)
            opening=pitch-.059
            if active:
                w.base('glass3',x,v+.018,a+.023,opening,.026,rise-.049)
                w.awning(x,v-.054,a+rise-.011,opening+.029,rise-.023,
                         min(.321,rise*.37),'alum',color)
            else:
                m=color
                if j%5==2 and color==GREEN:m=BLUE
                w.base(m,x,v+.007,a+.027,opening,.031,rise-.054)
    for i in range(cols+1):
        x=u+(i-cols*.5)*pitch
        w.base('alum',x,v-.013,h0,.057,.104,h1-h0)
        if i in (0,cols):
            w.base('trim',x,v-.07,h0,.062,.014,h1-h0)
    for j in range(rows+1):
        w.box('alum',u,v-.017,h0+j*rise,width-.046,.095,.049)
    w.sill(u,v,h0-.022,width+.013)

def bands(w,u,v,z,width):
    """两条浅槽，槽的上缘留浅色压边。"""
    for dz in (-.165,.165):
        w.box('seam',u,v-.008,z+dz,width,.027,.021)
        w.box('cap',u,v-.004,z+dz+.0165,width,.017,.012)

def label_side(col,w,nm,n,u,v,start=17.323,pitch=3.91):
    for j,ch in enumerate(nm):
        z=start-j*pitch
        ob=w.tag(col,ch,u,v-.161,z,1.635,1.763,BRASS,.113,'kai','一中 · '+nm+' · '+ch)
        tie_letters(w,ob,u,v-.161,z,v,.113,.022)
    z=start-3*pitch
    for i in range(4):
        a=i*pi/2+.36
        w.rod('bronze',(u+.629*cos(a),v-.101,z+.629*sin(a)),
              (u+.629*cos(a),v+.039,z+.629*sin(a)),.022,7)
    w.g.line(BRASS,[w.p(u+.629*cos(pi*i/24),v-.106,z+.629*sin(pi*i/24)) for i in range(48)],.054,8,True)
    ob=w.tag(col,str(n),u,v-.119,z,.587,.788,BRASS,.094,'bold','一中 · '+nm+' · 圈号')
    tie_letters(w,ob,u,v-.119,z,v,.094,.025)

def folding(w,u,v,z,span):
    """深灰水平檐口。最外卷边、浅灰夹层与阴影线均有厚度。"""
    w.base(SLATE,u,v+.079,z-.361,span,.471,.159)
    w.base('metal',u,v+.029,z-.209,span-.052,.351,.101)
    w.base(SLATE,u,v+.081,z-.121,span+.064,.557,.123)
    w.base('steel',u,v-.029,z-.368,span-.037,.111,.019)
    n=max(1,round(span/2.9))
    for i in range(1,n):
        w.base('metal',u+span*(i/n-.5),v-.193,z-.121,.016,.018,.114)

def roof(g,x0,x1,y0,y1,top,margin=.197,solid=True,inner=True,
         sides=(1,1,1,1),seams=True,under=.884,divider=None):
    """檐口外缘按正射图定尺。共墙一侧停掉重叠的外檐。"""
    x=(x0+x1)/2;y=(y0+y1)/2;w=x1-x0;d=y1-y0
    z=top-under
    if solid:
        g.base(LIME,x,y,z-.274,w-.556,d-.54,.289)
        g.base(ROOF,x,y,z+.006,w-.636,d-.632,.057)
    # v=0 is the outer board edge. The wall is set farther in behind the drip.
    for enabled,origin,a,width in [
          (sides[0],(x,y0),0,w),(sides[1],(x1,y),pi/2,d),
          (sides[2],(x,y1),pi,w),(sides[3],(x0,y),-pi/2,d)]:
        if not enabled:continue
        front=Wall(g,*origin,a)
        exposed=width-(.556 if a in (pi/2,-pi/2) else .422)
        front.base(LIME,0,margin+.238,z-.114,exposed,.319,under-.19)
        folding(front,0,margin,top,width-.012 if a in (0,pi) else width-.423)
        if inner:
            front.base(FLASH,0,margin+.399,z+.031,width-1.093,.048,.302)
            front.base('drip',0,margin+.513,z+.057,width-1.063,.216,.025)
            front.base('trim',0,margin+.414,z+.291,width-1.089,.076,.059)
    if solid and seams:
        # Roll courses meet the rear collector. Towers project through the soft roof.
        n=max(1,round(w/3.13))
        for i in range(1,n):
            u=x0+w*i/n
            if divider and not divider[0]<u<divider[1]:continue
            g.base('roofedge',u,y,z+.059,.028,d-1.256,.013)
        if d>11.93:g.base('seam',x,y0+2.953,z+.061,w-1.303,.096,.017)

def paving(w,u,span,depth=.705,v=.355,n=None):
    """浅色散水及分段压缝，临近场地面层为 8 毫米。"""
    n=n or round(span/2.42)
    if span<.04:return
    n=max(1,n)
    pitch=span/n
    w.base('stone',u,v-depth/2,.007,span,depth,.019)
    for j in range(n):
        x=u+(j-(n-1)/2)*pitch
        w.base('concrete',x,v-depth/2,.024,pitch-.008,depth-.008,.012)
    w.base('drip',u,v-depth+.027,.026,span,.039,.014)

def lintel(w,u,v,z,width,depth=.811,band=.431):
    """窗顶成对深孔，孔内衬色与窗楣外侧的明暗分开。"""
    a=(width-.359)/2
    for side in (-1,1):
        w.box('grey',u+side*a*.5,v+depth-.075,z+band*.498,a-.061,.161,band-.008)
    w.base(LIGHT,u,v+depth*.5,z-.086,width,depth,.119)
    w.base(LIGHT,u,v+depth*.51,z+.017,.125,depth,band-.025)
    w.base(LIGHT,u,v+depth*.5,z+band-.019,width,depth,.147)

def storm_pipe(w,u,v,z,h,depth,spacing=3.93,m=None):
    if m is None:
        w.pipe(u,v,z,h,depth=depth,spacing=spacing)
        return
    w.wire(m,[(u,v-.146,z+.135),(u,v-.038,z+.223),(u,v,z+.318),
              (u,v,z+h-.184),(u,v+.056,z+h-.077),(u,v+depth+.052,z+h-.077)],.054,11)
    w.rod('vent',(u,v-.15,z+.129),(u,v-.142,z+.139),.045,9)
    for i in range(int(h/spacing)+1):
        p=z+.723+spacing*i
        if p>z+h-.473:continue
        w.rod(m,(u,v,p-.041),(u,v,p+.039),.064,10)
        for hh in (p+.096,p+1.92):
            if hh>z+h-.22:continue
            w.rod('trim',(u,v,hh-.017),(u,v,hh+.017),.062,10)
            w.box('trim',u,v+.5*depth,hh,.031,depth,.039)
            w.box(m,u,v+depth,hh,.126,.057,.114)

def ac(plant,w,u,v,z,twin=False,sill=False):
    """外机离墙定位按饰面厚度调整。墙面和水平承托都有接触面。"""
    if sill:w.base('cap',u,v-.223,z-.112,1.151,.647,.12)
    return plant.place(w,u,v,z,twin)
