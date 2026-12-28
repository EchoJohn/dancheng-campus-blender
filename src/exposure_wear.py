"""Localised material variation for the exterior model.

No image space shading. Each group is placed after the project's original diffuse, roughness
and normal channels. Its first parameter is an intensity from 0 (original) to 1 (full layer).
"""
from dc import *
import surfaces
TITLES={'wall':'外墙 · 退色、雨垂与近地溅水',
        'deck':'地面 · 水泥和沥青的磨蚀',
        'tile':'铺地 · 石材擦痕和旧渍',
        'field':'球场 · 颗粒磨损与轻微褪色',
        'roof':'屋面 · 卷材接缝与沉积'}
GROUPS={}

def build_group(kind):
    # Reuse the same geometry domain with independent material intensities and storey spacing.
    if kind in GROUPS:return GROUPS[kind]
    is_wall=kind=='wall';is_roof=kind=='roof'
    nt=bpy.data.node_groups.new(TITLES[kind],'ShaderNodeTree')
    GROUPS[kind]=nt
    def socket(name,typ='Float',d=None,low=None,high=None,direction='INPUT'):
        q=nt.interface.new_socket(name=name,in_out=direction,socket_type='NodeSocket'+typ)
        if d is not None:q.default_value=d
        if low is not None:q.min_value=low
        if high is not None:q.max_value=high
    socket('痕迹强度',d=1.,low=0.,high=1.)
    if is_wall:
        socket('标准层高',d=3.9,low=2.,high=6.5)
        socket('窗台离地',d=1.12,low=.3,high=2.4)
    socket('固定坐标','Vector')
    for direction in ('INPUT','OUTPUT'):
        socket('底色','Color',direction=direction)
        socket('粗糙度',direction=direction)
        socket('法线','Vector',direction=direction) if is_roof else None
    ip=node(nt,'NodeGroupInput',-1224,10);op=node(nt,'NodeGroupOutput',241,90)
    zind=0
    def new(typ,text='',**props):
        nonlocal zind
        zind+=1
        a=node(nt,'ShaderNode'+typ,-800+zind*11,-zind*13,**props)
        if text:a.label=text
        return a
    def feed(s,v):
        if hasattr(v,'is_output'):nt.links.new(v,s)
        else:s.default_value=v
    def mathnode(mode,a,b=None,name=''):
        m=new('Math',name,operation=mode)
        feed(m.inputs[0],a)
        if b is not None:feed(m.inputs[1],b)
        return m.outputs[0]
    mul=lambda x,y:mathnode('MULTIPLY',x,y)
    add=lambda x,y:mathnode('ADD',x,y)
    sub=lambda x,y:mathnode('SUBTRACT',x,y)
    def channel(pos,index):
        n=new('SeparateXYZ');feed(n.inputs[0],pos);return n.outputs[index]
    def mapping(x,a,b,u=0.,v=1.,name=''):
        n=new('MapRange',name);n.clamp=True
        for s,val in zip(n.inputs,(x,a,b,u,v)):feed(s,val)
        return n.outputs[0]
    def vector(pos,scale):
        n=new('VectorMath',operation='MULTIPLY');feed(n.inputs[0],pos);feed(n.inputs[1],scale)
        return n.outputs[0]
    def rgb(color,value,factor=1.,blend='MULTIPLY',label=''):
        n=new('MixRGB',label,blend_type=blend)
        for s,v in zip(n.inputs,(factor,color,value)):feed(s,v)
        return n.outputs[0]
    def noise(pos,scale,detail,rough=.614,dist=.097,name=''):
        n=new('TexNoise',name);n.noise_dimensions='3D'
        for key,v in [('Vector',pos),('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',dist)]:
            feed(n.inputs[key],v)
        return n.outputs[0]
    surf=ip.outputs
    pos=surf['固定坐标'];mix=surf['痕迹强度'];base=surf['底色'];rough=surf['粗糙度']
    if is_wall:
        h=channel(pos,2)
        n0=noise(pos,.338,4.13,.635,.092,'成片的旧色')
        streak=noise(vector(pos,(4.07,4.07,.442)),1.,3.12,.629,.111,'垂向冲刷')
        broken=noise(vector(pos,(1.419,1.419,.521)),1.,2.76,.617,.198,'雨迹断续')
        # Height of the sill above the current point. There is no periodic color change above a sill.
        delta=mathnode('FLOORED_MODULO',sub(surf['窗台离地'],h),surf['标准层高'],'到上一道窗台的高度')
        patch=mapping(broken,.374,.653,.119,1.)
        dark=mul(mapping(streak,.531,.716),patch)
        streaks=mul(dark,add(.193,mapping(delta,.003,.852,.807,0.)))
        toe=mapping(h,.056,add(.451,mul(.582,n0)),1.,.0,'外墙的近地范围')
        salt=mul(toe,mapping(streak,.293,.663,.183,1.))
        tint=mapping(n0,.264,.722,.875,1.084,'薄涂层的不均匀退色')
        a=rgb(base,tint)
        a=rgb(a,(.549,.54,.519,1.),streaks,label='窗台下沿的雨垂')
        a=rgb(a,(.556,.563,.487,1.),salt,label='泥水和干灰')
        bump=add(mul(salt,.136),mul(streaks,.069))
        roughout=add(rough,bump)
    elif is_roof:
        n=noise(pos,.193,3.792,.665,.254,'屋面上的积灰')
        dusty=noise(pos,1.52,2.29,.568,.11,'细微斑驳')
        r=new('TexBrick','防水卷材 · 搭边与错缝')
        r.offset=.37;r.offset_frequency=2
        for k,v in [('Vector',pos),('Color1',(.735,.724,.719,1)),('Color2',(1.082,1.061,1.055,1)),
                    ('Mortar',(.569,.561,.558,1)),('Scale',1.),('Mortar Size',.013),('Mortar Smooth',.349),
                    ('Brick Width',9.831),('Row Height',.946)]:
            feed(r.inputs[k],v)
        a=rgb(base,r.outputs['Color'])
        a=rgb(a,mapping(n,.294,.682,.741,1.163))
        a=rgb(a,(.77,.723,.662,1.),mul(mapping(n,.527,.696),mapping(dusty,.35,.61)))
        roughout=add(rough,mapping(n,.316,.657,-.077,.108))
        b=new('Bump','卷材搭接处微起伏')
        feed(b.inputs['Strength'],mul(mix,.491));feed(b.inputs['Distance'],.0046)
        feed(b.inputs['Height'],r.outputs['Fac']);feed(b.inputs['Normal'],surf['法线'])
        feed(op.inputs['法线'],b.outputs[0])
    else:
        # Different spatial scales prevent visible repetition in the large courtyards and tracks.
        a0=noise(pos,.139 if kind!='tile' else .211,3.72,.631,.198,'铺面色带')
        a1=noise(pos,1.102 if kind=='field' else 1.702,3.89,.614,.226,'散布的磨斑')
        a2=noise(pos,11.8 if kind=='deck' else 16.7,2.379,.647,.032,'骨料边缘')
        broad=mapping(a0,.264,.691,.698,1.184)
        fine=mapping(a1,.346,.679,.898,1.089)
        spots=mul(mapping(a1,.551,.678),mapping(a0,.46,.644))
        grit=mapping(a2,.305,.704,.891,1.062)
        osc=mul(mul(broad,fine),grit)
        a=rgb(base,osc)
        if kind=='field':
            a=rgb(a,(.489,.456,.367,1.),mul(spots,.123),blend='MIX',label='日照下的浅色磨斑')
        else:
            a=rgb(a,(.617,.551,.475,1.),mul(spots,.65),label='干燥后的沉积')
        roughout=add(rough,add(mapping(a1,.354,.674,-.071,.064),mapping(a0,.294,.622,-.077,.092)))
    feed(op.inputs['底色'],rgb(base,a,mix,'MIX','与原始材料混合'))
    feed(op.inputs['粗糙度'],mapping(add(rough,mul(mix,sub(roughout,rough))),0.,1.,0.,1.))
    surfaces.arrange(nt)
    return nt

def add(k,style,strength,floor=3.93,sill=1.192):
    m=MATS[k]
    if '使用痕迹' in m:return
    nt=m.node_tree;b=bsdf(m)
    n=node(nt,'ShaderNodeGroup',-330,427)
    n.node_tree=build_group(style)
    n.name='使用痕迹';n.label=TITLES[style];n.width=268.
    n.inputs['痕迹强度'].default_value=strength
    if style=='wall':
        n.inputs['标准层高'].default_value=floor;n.inputs['窗台离地'].default_value=sill
    nt.links.new(surfaces._geo_pos(nt).outputs['Position'],n.inputs['固定坐标'])
    for target,key in [('Base Color','底色'),('Roughness','粗糙度'),('Normal','法线')]:
        if key not in n.inputs:continue
        v=b.inputs[target]
        if v.is_linked:nt.links.new(v.links[0].from_socket,n.inputs[key])
        else:n.inputs[key].default_value=v.default_value
        nt.links.new(n.outputs[key],v)
    m['使用痕迹']=TITLES[style]
    m['痕迹初始强度']=strength

def finish():
    for k,m in MATS.items():
        role=m.get('PBR','')
        if k.startswith(('city_','城市 ·','横带 ·','路面 ·','路杆 ·')):continue
        if role in ('stucco','plaster') and k not in ('折棚 · 浅灰防水面','rose','瓷砖'):
            floor=3.6 if k.startswith('ds_') or '寝楼' in k else 3.679 if '周转楼' in k or '南端楼' in k else 3.93 if '一中' in k else 3.9
            sill=1.106 if floor==3.6 else 3.386 if floor==3.679 else 1.218
            add(k,'wall',.84 if role=='stucco' else .69,floor,sill)
        elif k in ('roof','一中·南端上人屋面','一中·寝楼卷材','一中·浅灰屋面','一中·风华平屋顶','苑·roof2'):
            add(k,'roof',.821 if k!='roof' else .627)
        elif role=='track':
            add(k,'field',.619 if k.startswith('一中') else .462)
        elif k in ('一中·生活院旧深色面层','一中·生活院灰地','一中·路面','道 · 沥青','一中·楼前水泥路','一中·水洗石路垫','一中·门前混凝土地','square · 路面'):
            add(k,'deck',.714 if '沥青' in k else .853)
        elif k.startswith(('square · ','地面 · 浅灰','地面 · 晶点','地面 · 浅米')) or k in ('paver','ds_walk','一中·生活院步砖','一中·广场石','一中·广场边','一中·红砖铺地','道 · 透水砖','苑·court','苑·tile'):
            add(k,'tile',.481)
    print('Weather-responsive materials',len([m for m in MATS.values() if '使用痕迹' in m]),flush=True)
