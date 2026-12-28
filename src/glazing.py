"""Thin facade appearance on closed envelope geometry, with stable local coordinates per panel."""
from dc import *

def upgrade_glass(key,floor_h=None,coated=False,dorm=False,city=False,opaque=False):
    if key not in MATS:return
    m=MATS[key];nt=m.node_tree;nt.nodes.clear()
    def n(typ,label='',**kw):
        nd=node(nt,'ShaderNode'+typ,0,0,**kw);nd.label=label;return nd
    def send(x,slot):
        if hasattr(x,'is_output'):nt.links.new(x,slot)
        else:slot.default_value=x
    def mathop(op,x,y=None,label='',clamp=False):
        nd=n('Math',label,operation=op)
        send(x,nd.inputs[0])
        if y is not None:send(y,nd.inputs[1])
        nd.use_clamp=clamp
        return nd.outputs[0]
    def mul(a,b):return mathop('MULTIPLY',a,b)
    def add(a,b):return mathop('ADD',a,b)
    def sub(a,b):return mathop('SUBTRACT',a,b)
    def rng(x,lo,hi,a,b,label=''):
        nd=n('MapRange',label);nd.clamp=True
        for i,k in enumerate((x,lo,hi,a,b)):send(k,nd.inputs[i])
        return nd.outputs[0]
    def tint(x,a,b,label=''):
        nd=n('MixRGB',label,blend_type='MIX')
        for i,k in enumerate((x,a,b)):send(k,nd.inputs[i])
        return nd.outputs[0]
    def grain(pos,s,d):
        nd=n('TexNoise');send(pos,nd.inputs[0])
        nd.inputs['Scale'].default_value=s;nd.inputs['Detail'].default_value=d
        nd.inputs['Roughness'].default_value=.57
        return nd.outputs['Fac']
    def dot(a,b):
        nd=n('VectorMath',operation='DOT_PRODUCT')
        send(a,nd.inputs[0]);send(b,nd.inputs[1]);return nd.outputs['Value']
    out=n('OutputMaterial');gl=n('BsdfPrincipled','建筑玻璃 · 外表面')
    send(gl.outputs[0],out.inputs['Surface'])
    geo=n('NewGeometry');pos=geo.outputs['Position']
    room=n('Attribute','每块玻璃的独立宽高和编号',attribute_name='dc_glass')
    panel=n('SeparateXYZ','窗格内坐标');send(room.outputs['Vector'],panel.inputs[0])
    u,v,seed=panel.outputs
    inst=n('ObjectInfo','链接栋的差异')
    t=mathop('FRACT',add(seed,mul(inst.outputs['Random'],.813)))
    low=rng(v,.0,.057,1.,0.,'窗下积尘')
    if coated:
        col=tint(t,lin('0A3437'),lin('165555'),'镀膜色差')
        if key in ('wg_glint','屋顶 · 天窗玻璃'):col=tint(t,lin('15393C'),lin('285559'),'镀膜色差')
        if key=='wg_green':col=tint(t,lin('10362F'),lin('1E5B4F'))
        if key=='苑·cyan':col=tint(t,lin('173836'),lin('245957'))
    else:
        dark='101D24' if dorm else '122026'
        pale={'glass2':'344852','glass3':'1D272B','wg_shadow':'1A252C','wg_pale':'46545A',
              'wg_petrol':'233D3F','wg_blue':'253949','gate_glass':'203737','ds_smoke':'202B2E'}.get(key,'2D4148')
        col=tint(t,lin(dark),lin(pale),'玻璃内侧暗面')
    if not (coated or opaque or city or key=='gate_glass'):
        # A simplified lining, intentionally not a room model. Bounded parallax does not cross into another window.
        tang=n('Tangent','窗框横轴',direction_type='UV_MAP',uv_map='UVMap')
        side=dot(geo.outputs['Incoming'],tang.outputs[0])
        facing=mathop('MAXIMUM',.35,mathop('ABSOLUTE',dot(geo.outputs['Incoming'],geo.outputs['Normal'])))
        shift=mul(mathop('DIVIDE',side,facing),-.046 if not dorm else -.069)
        x=mathop('ADD',u,shift,clamp=True)
        a=mathop('FRACT',mul(t,7.15))
        bias=mul(sub(a,.5),.34)
        fold=mathop('SINE',add(mul(x,136 if not dorm else 104),add(mul(seed,21.1),mul(sub(v,.5),2.3))))
        drape=add(add(x,mul(bias,sub(1.,v))),mul(.004,fold))
        width=rng(t,.18 if dorm else .31,.99,.014,.49 if dorm else .38,'帘布开度')
        if key=='wg_curtain':width=rng(t,.0,1.,.215,.64)
        left=sub(mul(width,add(.46,a)),drape)
        right=sub(add(drape,mul(width,sub(1.42,a))),1.)
        mask=rng(mathop('MAXIMUM',left,right),-.007,.008,0.,1.,'双侧窗帘')
        mask=mul(mask,rng(v,.028,.065,0.,1.))
        shade=tint(mul(.5,add(fold,1)),lin('484C4B') if not dorm else lin('56534C'),
                   lin('71716A') if not dorm else lin('847A6E'),'静态帘褶 · 视点微移')
        col=tint(mask,col,shade,'窗后衬层')
        top=rng(v,.82,.99,0.,.44,'上框遮光')
        col=tint(top,col,lin('0C1417'))
    elif city:
        col=tint(t,lin('26333B'),lin('505957'))
    col=tint(mul(low,.11),col,lin('726E5C'),'落尘')
    send(col,gl.inputs['Base Color'])
    gl.inputs['Metallic'].default_value=.28 if coated else .05
    gl.inputs['IOR'].default_value=1.53
    gl.inputs['Specular IOR Level'].default_value=.77 if coated else .62
    gl.inputs['Coat Weight'].default_value=.69 if coated else .52
    gl.inputs['Coat IOR'].default_value=1.5
    rough=rng(grain(pos,4.29,3.8),.22,.76,.054 if city else .026,.122 if city else .078,'玻璃微尘')
    rough=add(rough,mul(low,.127))
    send(rough,gl.inputs['Roughness']);send(mul(rough,.67),gl.inputs['Coat Roughness'])
    # Slight bowing of float glass per pane, with a low-frequency wind/installation component.
    warp=add(mul(grain(pos,.64,1.4),.61),mul(mathop('SINE',mul(u,math.pi)),.36))
    bend=n('Bump','浮法玻璃微弯')
    bend.inputs['Strength'].default_value=.071
    bend.inputs['Distance'].default_value=.022
    send(warp,bend.inputs['Height'])
    send(bend.outputs['Normal'],gl.inputs['Normal']);send(bend.outputs['Normal'],gl.inputs['Coat Normal'])
    m['表现方法']='封闭建筑外观 · 每片独立的反光、积尘、微弯'+('及视差帘布' if not (coated or opaque or city or key=='gate_glass') else '')
    m['玻璃属性']='dc_glass · 每块玻璃内的水平位置、垂直位置、稳定随机种子'
