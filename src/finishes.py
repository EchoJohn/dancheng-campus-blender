"""Material families that should not be painted with photographic patterns at an unrelated scale."""
from dc import *

def micro(key,size,rough,dist=.0005,strength=.18,contrast=.07,coat=0.,rain=False):
    if key not in MATS:return
    m=MATS[key]
    if m.get('PBR'):return
    nt=m.node_tree
    b=next((q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'),None)
    if b is None:return
    def n(typ,**kw):return node(nt,'ShaderNode'+typ,0,0,**kw)
    def feed(x,k):
        if hasattr(x,'is_output'):nt.links.new(x,k)
        else:k.default_value=x
    def smart(src):
        if src.is_linked:return src.links[0].from_socket
        t=n('RGB');t.outputs[0].default_value=src.default_value;return t.outputs[0]
    def scalar(src,x1,x2):
        t=n('MapRange');t.clamp=True;feed(src,t.inputs[0])
        for idx,x in enumerate([.18,.82,x1,x2],1):t.inputs[idx].default_value=x
        return t.outputs[0]
    pos=n('NewGeometry')
    v=pos.outputs['Position']
    noise=n('TexNoise');noise.label='表面尺度 · %.1f mm'%(size*1000.)
    noise.inputs['Scale'].default_value=1./size;noise.inputs['Detail'].default_value=2.7
    noise.inputs['Roughness'].default_value=.58
    feed(v,noise.inputs['Vector']);h=noise.outputs['Fac']
    if contrast>0:
        mix=n('MixRGB',blend_type='MULTIPLY')
        feed(smart(b.inputs['Base Color']),mix.inputs[1]);mix.inputs[0].default_value=1.
        feed(scalar(h,1.-contrast,1.+contrast*.8),mix.inputs[2])
        feed(mix.outputs[0],b.inputs['Base Color'])
    if not b.inputs['Roughness'].is_linked:
        feed(scalar(h,max(.02,rough-.068),min(.98,rough+.092)),b.inputs['Roughness'])
    bump=n('Bump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=dist
    if b.inputs['Normal'].is_linked:feed(b.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    feed(h,bump.inputs['Height']);feed(bump.outputs['Normal'],b.inputs['Normal'])
    if coat>0:
        b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=max(.068,rough*.69)
    m['细部工艺']='实尺度程序纹理 · %.1f mm'%(size*1000.)

def terracotta(k):
    if k not in MATS:return
    m=MATS[k];nt=m.node_tree;b=bsdf(m)
    micro(k,.006,.286,.00064,.22,.12,.43)
    g=node(nt,'ShaderNodeNewGeometry',-500,200)
    mapv=node(nt,'ShaderNodeMapRange',-340,260)
    mapv.inputs[3].default_value=.72;mapv.inputs[4].default_value=1.14
    nt.links.new(g.outputs['Random Per Island'],mapv.inputs['Value'])
    layer=node(nt,'ShaderNodeMixRGB',-244,220,blend_type='MULTIPLY')
    layer.inputs[0].default_value=1
    nt.links.new(b.inputs['Base Color'].links[0].from_socket,layer.inputs[1])
    nt.links.new(mapv.outputs[0],layer.inputs[2])
    nt.links.new(layer.outputs[0],b.inputs['Base Color'])
    m['细部工艺']='单瓦釉面 · 独立窑色与薄釉橘皮'

def finish():
    for k in ('苑·roof','苑·tilecap','苑·瓦当','苑·覆瓦','苑·屋脊','苑·瓦口'):terracotta(k)
    for k in ('铁件 · 喷漆','道 · 护栏','道 · 钢管','道 · 灯壳','bin_green','fence_blue','sp_pole','sp_truss','sp_tt_legs','casing','ds_fan',
              'vent','door','ds_blue','外机 · 护网','屋顶 · 泛水铝板','机电 · 象牙白套管','lamp_blue','lamp_solar','道 · 蓝棚','道 · 板缝','sp_green_rail','sp_green_mesh','sp_hoop','苑·iron','tree_ring'):
        micro(k,.005,.385,.00042,.15,.046,.21)
    for k in ('notice_white','notice_glow','notice_blue','signred','signblue','gate_panel','bandblue','gate_yellow','道 · 站名蓝','苑·刻漆','内院 · 栏头','内院 · 铜红','内院 · 话机','内院 · 橘黄','内院 · 橘红','内院 · 钴蓝','内院 · 海蓝','南门 · 珐琅蓝','南门 · 铭牌白字'):
        micro(k,.003,.309,.00021,.11,.038,.34)
    for k in ('sp_line','sp_yellow','道 · 热熔标线','道 · 分隔线','paint','tree_paint'):
        micro(k,.011,.689,.0018,.36,.175)
    for k in ('sp_membrane','flag_silk','flag_stars','sp_net','sp_tt_net','苑·canopy'):
        micro(k,.0028,.54,.00041,.16,.062,.045)
        if k in MATS:
            b=bsdf(k)
            b.inputs['Sheen Weight'].default_value=.17 if k=='flag_silk' else .09
            b.inputs['Sheen Roughness'].default_value=.44
    for k in ('alum','metal','steel','trim','gate_screen','gate_matte','ds_frame','clearrail','内院 · 亮钢','内院 · 磨砂钢','future_steel','future_gold','brasschar','bronze','苑·bronze','大堂 · 亮灰','道 · 铸铝'):
        micro(k,.004,.32 if k!='steel' else .417,.00022,.14,.036)
    for k in ('窗扇 · 胶条','gate_grout','inset','tr_tyre','seam','内院 · 线缆','tr_gasket','tr_trim','安全 · 弹性黑'):
        micro(k,.004,.715,.00084,.31,.137)
    for k in ('ironcover','树池 · 球墨铸铁','地面 · 铁锈边','花坛 · 陶盆','pot_brown','苑·straw'):
        micro(k,.009,.63,.0031,.38,.2)
    for k in ('tr_lac_black','tr_lac_blue','tr_lac_white','tr_lac_grey','tr_lac_silver','tr_lac_red'):
        micro(k,.0027,.243,.000097,.067,.027,.72)
    for k in ('gate_gold','brass','future_chrome'):
        micro(k,.0024,.247 if k=='future_chrome' else .218,.00013,.1,.026,.16)
    for k in ('sp_tt','tr_seat','tr_alloy','tr_disc','tr_chain','sp_blue','内院 · 听筒','内院 · 图块','内院 · 纸张','内院 · 底纹'):
        micro(k,.0065,.455,.0006,.18,.106,.09)
