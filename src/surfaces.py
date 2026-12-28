"""Final material names, CC0 PBR photo textures, AO weathering, realistic glass, foliage & water."""
from dc import *
from collections import defaultdict
from pathlib import Path
import hashlib,json
SOURCES=json.loads((BASE/"assets/pbr/manifest.json").read_text("utf-8"))

NAMES={
    'wall':'墙 · 米白涂料','ivory':'墙 · 暖白粉刷','cream':'墙 · 浅象牙','red':'墙 · 赭红填板',
    'base':'墙 · 铁红勒脚','terra':'墙 · 外廊栏板','brick':'墙 · 陶棕砖','roof':'屋面 · 深灰防水层',
    'stone':'地面 · 花岗岩','concrete':'地面 · 混凝土','paver':'地面 · 广场石材','asphalt':'路面 · 柏油',
    'grass':'绿地 · 地被','soil':'绿地 · 种植土','wood':'座椅 · 木饰面',
    'alum':'金属 · 铝框','metal':'金属 · 亚光不锈钢','steel':'金属 · 深灰钢',
    'trim':'金属 · 银灰包边','brass':'金属 · 黄铜','bronze':'金属 · 铜褐色','brasschar':'题字 · 镀金铜字',
    'gate_rose':'南门 · 霞红花岗岩','gate_edge':'南门 · 石背','gate_gold':'南门 · 校名鎏金字',
    'gate_panel':'南门 · 蓝色铭牌','gate_grey':'南门 · 灰色石材','gate_screen':'南门 · 金属格栅',
    'gate_glass':'南门 · 灰玻璃','gate_matte':'南门 · 亚光金属','gate_grout':'南门 · 石缝',
    'signblue':'标牌 · 蓝色烤漆','door':'门窗 · 门板','wg_shadow':'门窗 · 深色玻璃',
    'wg_cloud':'门窗 · 天光','teal':'幕墙 · 青绿色','wg_teal':'幕墙 · 暗青色','wg_glint':'幕墙 · 亮部',
    'wg_green':'幕墙 · 翠色','glass':'门窗 · 蓝灰','glass2':'门窗 · 浅蓝灰','glass3':'门窗 · 背阴',
    'future_chrome':'未来 · 镜面不锈钢','future_base':'未来 · 黑色石材','future_steel':'未来 · 钢带',
    'future_gold':'未来 · 黄铜地球','future_pages':'未来 · 书页','future_plate':'未来 · 铭牌',
    'ds_oxide':'公寓 · 赭红外墙','ds_lower':'公寓 · 首层墙面','ds_frame':'公寓 · 铝合金窗',
    'ds_fog':'公寓 · 反光玻璃','ds_smoke':'公寓 · 灰玻璃','ds_trim':'公寓 · 红线脚',
    'sp_track':'运动场 · 塑胶跑道','sp_apron':'运动场 · 缓冲区','sp_fieldA':'运动场 · 浅色草坪',
    'sp_fieldB':'运动场 · 深色草坪','sp_court':'运动场 · 篮球场','sp_line':'运动场 · 白色标线',
    'sp_membrane':'运动场 · 张拉膜','sp_truss':'运动场 · 白色桁架','sp_board':'运动场 · 透明篮板',
    'sp_net':'运动场 · 球网','sp_tier':'运动场 · 看台','sp_tt':'运动场 · 球台',
    'flag_silk':'旗台 · 红色丝绸','flag_stars':'旗台 · 金黄','flag_step':'旗台 · 红棕台阶',
    'tree_bark':'植栽 · 树皮','tree_paint':'植栽 · 树干白漆','lamp_solar':'路灯 · 光伏板',
    'clearrail':'金属 · 栏杆扶手','light':'灯具 · 暖白','casing':'空调 · 外机漆面',
    'drip':'构造 · 滴水','cap':'构造 · 压顶','seam':'构造 · 分隔缝','vent':'构造 · 深灰通风口',
}

PBR_CACHE={}

def _pbr_img(role, kind):
    """Load and pack a CC0 PBR texture from assets/pbr (sRGB for diff, Non-Color for rough/disp)."""
    key=(role,kind)
    if key in PBR_CACHE:
        return PBR_CACHE[key]
    pbr_dir=BASE/'assets'/'pbr'
    for ext in ('jpg','png'):
        p=pbr_dir/f'{role}_{kind}.{ext}'
        if p.is_file():
            if role not in SOURCES or hashlib.sha256(p.read_bytes()).hexdigest()!=SOURCES[role]['sha256'][kind]:
                raise RuntimeError('贴图与来源记录不一致 '+str(p))
            im=bpy.data.images.load(str(p),check_existing=True)
            im.name=f'PBR · {role}_{kind}'
            im.colorspace_settings.name='Non-Color' if kind!='diff' else 'sRGB'
            im['来源']=SOURCES[role]['source']
            im['授权']='CC0'
            if not im.packed_file:
                im.pack()
            PBR_CACHE[key]=im
            return im
    raise FileNotFoundError('未找到贴图 %s_%s'%(role,kind))

def _geo_pos(nt):
    g=next((n for n in nt.nodes if n.type=='NEW_GEOMETRY'),None)
    if not g: g=node(nt,'ShaderNodeNewGeometry',-1500,0)
    return g

def _uv_tex(nt,im,vec_sock,x,y):
    t=node(nt,'ShaderNodeTexImage',x,y)
    t.image=im;t.projection='FLAT';t.extension='REPEAT'
    t.interpolation='Linear'
    t.label=im.name.split(' · ')[-1]
    nt.links.new(vec_sock,t.inputs['Vector'])
    return t.outputs['Color']

def _color_source(nt, b):
    src=b.inputs['Base Color']
    if src.is_linked:
        return src.links[0].from_socket
    rgb=node(nt,'ShaderNodeRGB',-950,320)
    rgb.outputs[0].default_value=tuple(src.default_value)
    return rgb.outputs[0]

def _chain_bump(nt, b, height_sock, strength, distance, invert=False, x=-240, y=-320):
    bump=node(nt,'ShaderNodeBump',x,y)
    bump.inputs['Strength'].default_value=strength
    bump.inputs['Distance'].default_value=distance
    bump.invert=invert
    nt.links.new(height_sock, bump.inputs['Height'])
    if b.inputs['Normal'].is_linked:
        nt.links.new(b.inputs['Normal'].links[0].from_socket, bump.inputs['Normal'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return bump

def _add_ao(nt, col_sock, dist=0.85, dark=0.58, x=-260, y=260):
    ao=node(nt,'ShaderNodeAmbientOcclusion',x-260,y+180)
    ao.samples=8
    ao.inputs['Distance'].default_value=dist
    mr=node(nt,'ShaderNodeMapRange',x-120,y+140)
    mr.inputs[1].default_value=0.05; mr.inputs[2].default_value=0.98
    mr.inputs[3].default_value=dark; mr.inputs[4].default_value=1.0
    mr.clamp=True
    nt.links.new(ao.outputs['AO'], mr.inputs['Value'])
    mix=node(nt,'ShaderNodeMixRGB',x,y,blend_type='MULTIPLY')
    mix.inputs[0].default_value=1.0
    nt.links.new(col_sock, mix.inputs[1])
    nt.links.new(mr.outputs[0], mix.inputs[2])
    return mix.outputs[0]

def _add_macro(nt, pos_sock, col_sock, scale=0.075, strength=0.22, dark=0.84, bright=1.08, x=-420, y=220):
    """Rest-frame macro weathering to break up any tiling repetition on large expanses."""
    n=node(nt,'ShaderNodeTexNoise',x-360,y+60)
    n.inputs['Scale'].default_value=scale
    n.inputs['Detail'].default_value=4.5
    n.inputs['Roughness'].default_value=0.62
    nt.links.new(pos_sock, n.inputs['Vector'])
    ramp=node(nt,'ShaderNodeValToRGB',x-180,y+60)
    ramp.color_ramp.elements[0].position=0.25
    ramp.color_ramp.elements[0].color=(dark, dark*0.99, dark*0.96, 1.0)
    ramp.color_ramp.elements[1].position=0.76
    ramp.color_ramp.elements[1].color=(bright, bright*1.0, bright*0.98, 1.0)
    nt.links.new(n.outputs['Fac'], ramp.inputs[0])
    mix=node(nt,'ShaderNodeMixRGB',x,y,blend_type='MULTIPLY')
    mix.inputs[0].default_value=strength
    nt.links.new(col_sock, mix.inputs[1])
    nt.links.new(ramp.outputs[0], mix.inputs[2])
    return mix.outputs[0], n.outputs['Fac']

def apply_pbr(key, role, tile_m, diff_blend=0.45, blend_mode='OVERLAY',
              r_min=0.42, r_max=0.82, bump_str=0.28, bump_dist=0.008,
              ao_dist=0.85, ao_dark=0.58, macro_scale=0.07, macro_str=0.24,
              sat_mult=1.0, val_mult=1.0, coat=0.0, coat_rough=0.15,
              rain_streaks=False, splash_z=0.0, waterline_z=0.0, dual_rot=False):
    """Apply meter UV CC0 PBR maps + macro variation + AO weathering."""
    if key not in MATS: return
    m=MATS[key]; nt=m.node_tree; b=bsdf(m)
    if m.get('PBR'):raise ValueError('重复绑定 '+key)
    g=_geo_pos(nt)
    pos=g.outputs['Position']
    vec=node(nt,'ShaderNodeVectorMath',-1220,-120,operation='SCALE')
    vec.inputs['Scale'].default_value=1.0/tile_m
    m['PBR']=role
    m['重复尺寸_m']=float(tile_m)
    m['来源']=SOURCES[role]['source']
    m['平铺说明']='UVMap · 每格一米。高度仅接入凹凸法线，实体尺寸不改变。'
    uv=node(nt,'ShaderNodeUVMap',-1450,-185,uv_map='UVMap')
    uv.label='米制平铺'
    vec.label='周期 %.3f m'%tile_m
    nt.links.new(uv.outputs['UV'],vec.inputs[0])
    tex_vec=vec.outputs[0]

    col=_color_source(nt, b)
    if sat_mult!=1.0 or val_mult!=1.0:
        hsv=node(nt,'ShaderNodeHueSaturation',-780,320)
        hsv.inputs['Saturation'].default_value=sat_mult
        hsv.inputs['Value'].default_value=val_mult
        nt.links.new(col, hsv.inputs['Color'])
        col=hsv.outputs['Color']

    im_d=_pbr_img(role,'diff')
    im_r=_pbr_img(role,'rough')
    im_h=_pbr_img(role,'disp')

    if dual_rot:
        mp=node(nt,'ShaderNodeMapping',-1140,-40)
        mp.inputs['Rotation'].default_value[2]=1.17
        mp.inputs['Scale'].default_value=(.84,.84,.84)
        nt.links.new(tex_vec,mp.inputs['Vector'])
        wn=node(nt,'ShaderNodeTexNoise',-1120,260)
        wn.inputs['Scale'].default_value=.17;wn.inputs['Detail'].default_value=2.8
        nt.links.new(pos,wn.inputs['Vector'])
        mask=node(nt,'ShaderNodeMapRange',-880,260)
        mask.inputs[1].default_value=.32;mask.inputs[2].default_value=.68;mask.clamp=True
        nt.links.new(wn.outputs['Fac'],mask.inputs['Value'])
    def fetch(image,y):
        v=_uv_tex(nt,image,tex_vec,-960,y)
        if not dual_rot:return v
        rotated=_uv_tex(nt,image,mp.outputs['Vector'],-960,y-168)
        dm=node(nt,'ShaderNodeMixRGB',-740,y,blend_type='MIX')
        dm.label='三通道同步消除重复'
        nt.links.new(mask.outputs[0],dm.inputs[0])
        nt.links.new(v,dm.inputs[1]);nt.links.new(rotated,dm.inputs[2])
        return dm.outputs[0]
    if im_d and diff_blend>0.001:
        d_out=fetch(im_d,120)
        mx=node(nt,'ShaderNodeMixRGB',-580,220,blend_type=blend_mode)
        mx.inputs[0].default_value=diff_blend
        nt.links.new(col, mx.inputs[1])
        nt.links.new(d_out, mx.inputs[2])
        col=mx.outputs[0]

    macro_fac=None
    if macro_str>0.001:
        col, macro_fac=_add_macro(nt, pos, col, scale=macro_scale, strength=macro_str)

    if rain_streaks:
        st=node(nt,'ShaderNodeVectorMath',-1180,-680,operation='MULTIPLY')
        st.inputs[1].default_value=(1.85, 1.85, 0.28)
        nt.links.new(pos, st.inputs[0])
        rn=node(nt,'ShaderNodeTexNoise',-940,-680)
        rn.inputs['Scale'].default_value=1.25; rn.inputs['Detail'].default_value=4.0; rn.inputs['Roughness'].default_value=0.68
        nt.links.new(st.outputs[0], rn.inputs['Vector'])
        rr=node(nt,'ShaderNodeValToRGB',-700,-680)
        rr.color_ramp.elements[0].position=0.22; rr.color_ramp.elements[0].color=(0.76,0.75,0.72,1)
        rr.color_ramp.elements[1].position=0.72; rr.color_ramp.elements[1].color=(1.04,1.04,1.03,1)
        nt.links.new(rn.outputs['Fac'], rr.inputs[0])
        rm=node(nt,'ShaderNodeMixRGB',-380,260,blend_type='MULTIPLY')
        rm.inputs[0].default_value=0.45
        nt.links.new(col, rm.inputs[1]); nt.links.new(rr.outputs[0], rm.inputs[2])
        col=rm.outputs[0]

    if splash_z>0.0:
        sz=node(nt,'ShaderNodeSeparateXYZ',-660,640)
        nt.links.new(pos, sz.inputs[0])
        sf=node(nt,'ShaderNodeMapRange',-480,640)
        sf.inputs[1].default_value=0.02; sf.inputs[2].default_value=splash_z
        sf.inputs[3].default_value=0.68; sf.inputs[4].default_value=1.0
        sf.clamp=True
        nt.links.new(sz.outputs['Z'], sf.inputs['Value'])
        sm=node(nt,'ShaderNodeMixRGB',-300,360,blend_type='MULTIPLY')
        sm.inputs[0].default_value=1.0
        nt.links.new(col, sm.inputs[1]); nt.links.new(sf.outputs[0], sm.inputs[2])
        col=sm.outputs[0]

    if waterline_z>0.0:
        wz=node(nt,'ShaderNodeSeparateXYZ',-660,760)
        nt.links.new(pos, wz.inputs[0])
        wf=node(nt,'ShaderNodeMapRange',-480,760)
        wf.inputs[1].default_value=0.0; wf.inputs[2].default_value=waterline_z
        wf.inputs[3].default_value=0.52; wf.inputs[4].default_value=1.0
        wf.clamp=True
        nt.links.new(wz.outputs['Z'], wf.inputs['Value'])
        wm=node(nt,'ShaderNodeMixRGB',-260,420,blend_type='MULTIPLY')
        wm.inputs[0].default_value=1.0
        nt.links.new(col, wm.inputs[1]); nt.links.new(wf.outputs[0], wm.inputs[2])
        col=wm.outputs[0]

    if ao_dist>0.0:
        col=_add_ao(nt, col, dist=ao_dist, dark=ao_dark)

    nt.links.new(col, b.inputs['Base Color'])

    # Roughness from PBR map + macro variation
    if im_r:
        tr=fetch(im_r,-240)
        mr=node(nt,'ShaderNodeMapRange',-520,-220)
        mr.inputs[1].default_value=0.12; mr.inputs[2].default_value=0.88
        mr.inputs[3].default_value=r_min; mr.inputs[4].default_value=r_max
        mr.clamp=True
        nt.links.new(tr,mr.inputs['Value'])
        r_sock=mr.outputs[0]
        if macro_fac is not None:
            mm=node(nt,'ShaderNodeMapRange',-520,-420)
            mm.inputs[1].default_value=0.2; mm.inputs[2].default_value=0.8
            mm.inputs[3].default_value=0.86; mm.inputs[4].default_value=1.14
            mm.clamp=True
            nt.links.new(macro_fac, mm.inputs['Value'])
            mul=node(nt,'ShaderNodeMath',-320,-220,operation='MULTIPLY')
            mul.use_clamp=True
            nt.links.new(r_sock, mul.inputs[0]); nt.links.new(mm.outputs[0], mul.inputs[1])
            r_sock=mul.outputs[0]
        nt.links.new(r_sock, b.inputs['Roughness'])
    else:
        b.inputs['Roughness'].default_value=(r_min+r_max)*0.5

    if im_h and bump_str>0.001:
        _chain_bump(nt,b,fetch(im_h,-480),bump_str,bump_dist)

    if coat>0.0:
        b.inputs['Coat Weight'].default_value=coat
        b.inputs['Coat Roughness'].default_value=coat_rough

from glazing import upgrade_glass

def upgrade_foliage(m):
    """Deep natural chlorophyll palette, per-leaf/tree jitter, waxy specular cuticle & warm backlit translucency."""
    nt=m.node_tree
    b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: return
    g=_geo_pos(nt)
    col=_color_source(nt, b)

    # Desaturate neon CG greens & add per-leaf-island organic variation
    hsv=node(nt,'ShaderNodeHueSaturation',-280,260)
    is_red = 'red LEAF' in m.name or 'photinia' in m.name
    hsv.inputs['Saturation'].default_value=0.84 if is_red else 0.74
    # Per-island value variation so neighboring leaves catch different tones
    vmap=node(nt,'ShaderNodeMapRange',-520,160)
    vmap.inputs[1].default_value=0.0; vmap.inputs[2].default_value=1.0
    vmap.inputs[3].default_value=0.62; vmap.inputs[4].default_value=1.04
    nt.links.new(g.outputs['Random Per Island'], vmap.inputs['Value'])
    hmap=node(nt,'ShaderNodeMapRange',-520,340)
    hmap.inputs[1].default_value=0.0; hmap.inputs[2].default_value=1.0
    hmap.inputs[3].default_value=0.482; hmap.inputs[4].default_value=0.516
    nt.links.new(g.outputs['Random Per Island'], hmap.inputs['Value'])
    nt.links.new(hmap.outputs[0], hsv.inputs['Hue'])
    nt.links.new(vmap.outputs[0], hsv.inputs['Value'])
    nt.links.new(col, hsv.inputs['Color'])
    nt.links.new(hsv.outputs['Color'], b.inputs['Base Color'])

    # Waxy leaf cuticle specular + micro bump
    b.inputs['Roughness'].default_value=0.42
    b.inputs['Specular IOR Level'].default_value=0.46
    b.inputs['Coat Weight'].default_value=0.14
    b.inputs['Coat Roughness'].default_value=0.34
    if not b.inputs['Normal'].is_linked:
        ln=node(nt,'ShaderNodeTexNoise',-520,-260)
        ln.inputs['Scale'].default_value=36.0; ln.inputs['Detail'].default_value=2.0
        nt.links.new(g.outputs['Position'], ln.inputs['Vector'])
        _chain_bump(nt, b, ln.outputs['Fac'], 0.14, 0.004)

    if ' LEAF ' in m.name:
        import botany
        botany.cuticle(nt,b,hsv)
        b.inputs['Roughness'].default_value=.518
        b.inputs['Specular IOR Level'].default_value=.324
        b.inputs['Coat Weight'].default_value=.073
    # Enhance backlit translucency with warm chlorophyll transmission
    tr=next((n for n in nt.nodes if n.type=='BSDF_TRANSLUCENT'),None)
    mx=next((n for n in nt.nodes if n.type=='MIX_SHADER'),None)
    if tr and mx:
        # Warm yellow-green sunlit transmission
        thsv=node(nt,'ShaderNodeHueSaturation',-80,-340)
        thsv.inputs['Hue'].default_value=0.488
        thsv.inputs['Saturation'].default_value=1.08
        thsv.inputs['Value'].default_value=1.32
        nt.links.new(hsv.outputs['Color'], thsv.inputs['Color'])
        nt.links.new(thsv.outputs['Color'], tr.inputs['Color'])
        mx.inputs[0].default_value=0.30
    else:
        out=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if out:
            tr=node(nt,'ShaderNodeBsdfTranslucent',120,-340)
            thsv=node(nt,'ShaderNodeHueSaturation',-80,-340)
            thsv.inputs['Hue'].default_value=0.49
            thsv.inputs['Value'].default_value=1.25
            nt.links.new(hsv.outputs['Color'], thsv.inputs['Color'])
            nt.links.new(thsv.outputs['Color'], tr.inputs['Color'])
            mx=node(nt,'ShaderNodeMixShader',420,100)
            mx.inputs[0].default_value=0.26
            nt.links.new(b.outputs[0], mx.inputs[1])
            nt.links.new(tr.outputs[0], mx.inputs[2])
            nt.links.new(mx.outputs[0], out.inputs['Surface'])

def upgrade_water(key, deep_hex='0E2621', ripple_str=0.032):
    """Calm, physically mirror-reflective pond/lake water with subtle dual-scale wind ripples."""
    if key not in MATS: return
    m=MATS[key]; nt=m.node_tree
    nt.nodes.clear()
    out=node(nt,'ShaderNodeOutputMaterial',420,100)
    b=node(nt,'ShaderNodeBsdfPrincipled',120,100)
    nt.links.new(b.outputs[0], out.inputs['Surface'])
    b.inputs['Base Color'].default_value=lin(deep_hex)
    b.inputs['Metallic'].default_value=0.0
    b.inputs['IOR'].default_value=1.333
    b.inputs['Roughness'].default_value=0.051
    b.inputs['Specular IOR Level'].default_value=0.58
    b.inputs['Coat Weight'].default_value=0.14
    b.inputs['Coat Roughness'].default_value=0.010

    g=node(nt,'ShaderNodeNewGeometry',-1000,-160)
    pos=g.outputs['Position']
    wind=node(nt,'ShaderNodeVectorMath',-820,-160,operation='MULTIPLY')
    wind.inputs[1].default_value=(0.75, 1.35, 1.0)
    nt.links.new(pos, wind.inputs[0])
    n1=node(nt,'ShaderNodeTexNoise',-620,-80)
    n1.inputs['Scale'].default_value=1.9; n1.inputs['Detail'].default_value=4.0; n1.inputs['Roughness'].default_value=0.45
    nt.links.new(wind.outputs[0], n1.inputs['Vector'])
    n2=node(nt,'ShaderNodeTexNoise',-620,-320)
    n2.inputs['Scale'].default_value=11.5; n2.inputs['Detail'].default_value=3.0; n2.inputs['Roughness'].default_value=0.5
    nt.links.new(wind.outputs[0], n2.inputs['Vector'])
    mix=node(nt,'ShaderNodeMath',-380,-180,operation='ADD')
    s2=node(nt,'ShaderNodeMath',-480,-300,operation='MULTIPLY')
    s2.inputs[1].default_value=0.35
    nt.links.new(n2.outputs['Fac'], s2.inputs[0])
    nt.links.new(n1.outputs['Fac'], mix.inputs[0])
    nt.links.new(s2.outputs[0], mix.inputs[1])
    bump=node(nt,'ShaderNodeBump',-160,-180)
    bump.inputs['Strength'].default_value=ripple_str
    bump.inputs['Distance'].default_value=0.015
    nt.links.new(mix.outputs[0], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])

def upgrade_gate_and_metals():
    """Polished flecked Xiagang red granite monument & authentic brushed metallic gold calligraphy."""
    if 'gate_rose' in MATS:
        # The red granite stays polished, relief is intentionally very shallow.
        apply_pbr('gate_rose','granite', tile_m=.774, diff_blend=0.59, blend_mode='OVERLAY',
                  r_min=0.048, r_max=0.26, bump_str=0.16, bump_dist=0.00125,
                  ao_dist=0.55, ao_dark=0.55, macro_scale=0.18, macro_str=0.22,
                  sat_mult=0.99, val_mult=1.10, coat=0.68, coat_rough=0.102,
                  rain_streaks=True, splash_z=0.55)
    apply_pbr('一中·门前混凝土地','concrete',tile_m=3.32,diff_blend=.76,
              r_min=.42,r_max=.85,bump_str=.45,bump_dist=.0082,ao_dist=.72,ao_dark=.55,
              macro_scale=.176,macro_str=.51,sat_mult=.74,val_mult=1.017,dual_rot=True)
    for k in ('一中·绛红石','一中·深绛红石','一中·赤茶石','一中·替换面板'):
        if k not in MATS:continue
        apply_pbr(k,'granite',tile_m=.819,diff_blend=.47,blend_mode='OVERLAY',
                  r_min=.14, r_max=.37,bump_str=.127,bump_dist=.00121,
                  ao_dist=.48,ao_dark=.53,macro_scale=.205,macro_str=.16,
                  sat_mult=.94,val_mult=1.08,coat=.57,coat_rough=.141,
                  rain_streaks=True,splash_z=.331)
    for gk in ('gate_gold', 'brasschar', 'brass', 'future_gold','一中·校名金字'):
        if gk not in MATS: continue
        m=MATS[gk]; nt=m.node_tree; b=bsdf(m)
        b.inputs['Metallic'].default_value=.69 if gk=='future_gold' else .81 if gk=='一中·校名金字' else .91
        b.inputs['Roughness'].default_value=0.20 if gk!='brass' else 0.24
        b.inputs['Coat Weight'].default_value=0.18
        b.inputs['Coat Roughness'].default_value=0.12
        # Remove artificial flat self-emission on gate gold so it gleams physically under real sunlight!
        if 'Emission Strength' in b.inputs:
            b.inputs['Emission Strength'].default_value=0.0
        g=_geo_pos(nt)
        n=node(nt,'ShaderNodeTexNoise',-520,-220)
        n.inputs['Scale'].default_value=28.0; n.inputs['Detail'].default_value=3.0
        nt.links.new(g.outputs['Position'], n.inputs['Vector'])
        rm=node(nt,'ShaderNodeMapRange',-260,-180)
        rm.inputs[1].default_value=0.2; rm.inputs[2].default_value=0.8
        rm.inputs[3].default_value=.27 if gk=='future_gold' else .155;rm.inputs[4].default_value=.415 if gk=='future_gold' else .31
        rm.clamp=True
        nt.links.new(n.outputs['Fac'], rm.inputs['Value'])
        nt.links.new(rm.outputs[0], b.inputs['Roughness'])
    for mk in ('alum', 'metal', 'steel', 'trim', 'clearrail', 'ds_frame', 'gate_screen', 'gate_matte', 'future_chrome', 'future_steel'):
        if mk not in MATS: continue
        m=MATS[mk]; nt=m.node_tree; b=bsdf(m)
        if mk in ('alum','ds_frame','trim'):
            b.inputs['Metallic'].default_value=0.78
            b.inputs['Roughness'].default_value=0.32
        elif mk=='future_chrome':
            b.inputs['Metallic'].default_value=.876
            b.inputs['Roughness'].default_value=.252
        col=_color_source(nt, b)
        col=_add_ao(nt, col, dist=0.35, dark=0.68)
        nt.links.new(col, b.inputs['Base Color'])

def arrange(nt):
    """Place each input column upstream of all users, even for shared noise and vector nodes."""
    if not nt:return
    columns=defaultdict(list); rank={}
    def visit(n,d):
        if n in rank and rank[n]>=d:return
        rank[n]=d
        for s in n.inputs:
            if s.is_linked:
                for edge in s.links:visit(edge.from_node,d+1)
    for n in nt.nodes:
        if n.type in ('OUTPUT_WORLD','OUTPUT_MATERIAL','GROUP_OUTPUT'):visit(n,0)
    for n in nt.nodes:
        if n not in rank:visit(n,1)
        columns[rank[n]].append(n)
    def height(n):
        return {'BSDF_PRINCIPLED':674,'TEX_NOISE':445,'NEW_GEOMETRY':385,'TEX_BRICK':560,
             'MAPPING':463,'TEX_COORD':289,'BUMP':238,'VALTORGB':279,'MAP_RANGE':341,
             'TEX_VORONOI':491,'OBJECT_INFO':268,'TEX_ENVIRONMENT':364,'TEX_IMAGE':364}.get(n.type,256)
    x=616
    for d,nodes in sorted(columns.items()):
        col=sorted(nodes,key=lambda n:-n.location.y)
        if d>0:x-=max(float(n.width) for n in col)+104
        y=sum(height(n) for n in col)*.46
        for n in col:
            n.location=(x,y);n.select=False
            y-=height(n)

def finish():
    PBR_CACHE.clear()

    def stack(keys,role,period,mix,gloss,relief,ao=(.52,.63),wear=(.088,.32),**options):
        from south_base import extend
        for k in extend(keys):
            apply_pbr(k,role,period,diff_blend=mix,r_min=gloss[0],r_max=gloss[1],
                      bump_str=relief[0],bump_dist=relief[1],ao_dist=ao[0],ao_dark=ao[1],
                      macro_scale=wear[0],macro_str=wear[1],**options)
    # The base colours are important regional cues. Separate coatings and construction types.
    stack(('wall','ivory','cream','大堂 · 杏黄','ds_porch'),'stucco',1.8,.31,(.57,.86),(.27,.0031),
          rain_streaks=True,splash_z=.68,dual_rot=True,sat_mult=.89,val_mult=.976)
    stack(('red','terra','brick','ds_oxide','大堂 · 红棕','ds_trim','苑·brick','ds_stripe'),'plaster',2.,.38,
          (.6,.81),(.28,.0042),(.79,.59),(.081,.36),sat_mult=.92,val_mult=1.01,rain_streaks=True,dual_rot=True)
    stack(('base','ds_lower','rose'),'plaster',2.,.43,(.5,.79),(.29,.0049),(.66,.58),(.064,.34),
          rain_streaks=True,splash_z=.79,sat_mult=.96,val_mult=.955)
    stack(('hwall','围栏 · 方砖','围栏 · 浅灰小砖','围栏 · 石帽浅灰','地面 · 水刷石压条','地面 · 板缝砂浆','cap','drip','grey','sp_tier','sp_plinth','sp_riser','sp_tread','内院 · 树围','苑·travertine','庭园 · 嵌缝砂浆'),
          'grit',2.4,.37,(.53,.83),(.26,.0042),(.53,.61),(.09,.32),splash_z=.45)
    stack(('porcelain','折棚 · 浅灰防水面','苑·shell','苑·soft'),'stucco',1.8,.15,(.28,.62),(.16,.0013),coat=.13)
    # Existing metre-calibrated procedural joints carry the paving bond. Only use seamless grain over them.
    stack(('地面 · 浅灰火烧板','地面 · 晶点灰板','地面 · 浅米黄板'),'granite',.793,.41,(.195,.72),(.44,.0039),
          (.47,.51),(.061,.54),sat_mult=.79,val_mult=1.037,coat=.09,coat_rough=.292)
    stack(('square · 浅色花岗岩','square · 银灰','square · 路缘','苑·tile','外廊 · 灰白地砖','内院 · 栏脚'),
          'granite',.89,.34,(.21,.68),(.43,.004),(.65,.57),(.049,.39),sat_mult=.76,val_mult=1.06,coat=.11,coat_rough=.258)
    stack(('square · 海棠红','square · 浅褐地砖','道 · 透水砖','道 · 盲道','道 · 缘石','花坛 · 磨边石'),
          'washed',1.45,.38,(.38,.82),(.44,.0057),(.57,.58),(.062,.41),sat_mult=.93,val_mult=1.05)
    stack(('paver','ds_walk','城市 · 砂石小径'),'paver',1.8,.48,(.34,.71),(.42,.006),(.58,.56),(.068,.38))
    stack(('stone','gate_grey','gate_edge','苑·stone','苑·granite','苑·peach','flag_step','大堂 · 樱花红石材','future_plate','花坛 · 条石压顶','苑·花岗岩'),
          'granite',.74,.38,(.24,.62),(.225,.0038),(.58,.59),(.12,.31),waterline_z=.31,coat=.13,coat_rough=.23)
    stack(('gate_dark','future_base','苑·墨石','庭园 · 青石','苑·dark'),'basalt',1.36,.31,(.17,.51),(.19,.0028),
          (.58,.62),(.093,.31),waterline_z=.22,coat=.22,coat_rough=.175)
    if '苑·court' in MATS:
        cm=MATS['苑·court'];cnt=cm.node_tree;cb=bsdf(cm)
        soft=node(cnt,'ShaderNodeMixRGB',-680,220,blend_type='MIX')
        soft.inputs[0].default_value=.43;soft.inputs[2].default_value=lin('B9B7B0')
        cnt.links.new(_color_source(cnt,cb),soft.inputs[1]);cnt.links.new(soft.outputs[0],cb.inputs['Base Color'])
        stack(('苑·court',),'granite',.93,.38,(.21,.64),(.33,.0049),(.63,.55),(.082,.4),
              sat_mult=.82,val_mult=1.02,coat=.13,coat_rough=.32)
    stack(('苑·pebbles',),'pebble',1.8,.84,(.35,.79),(.74,.021),(.54,.57),(.16,.36),blend_mode='MIX',val_mult=1.1)
    # Match the actual road keys rather than a spare global swatch. No large concrete stains on stucco.
    stack(('asphalt','道 · 沥青','城市 · 路面'),'asphalt',3.,.78,(.41,.86),(.57,.0091),
          (.51,.59),(.058,.44),blend_mode='MIX',val_mult=.88,dual_rot=True)
    stack(('square · 路面','concrete','苑·roof2','城市 · 灰屋面'),'concrete',2.5,.35,(.47,.86),(.29,.0046),
          (.81,.61),(.048,.42),sat_mult=.6,val_mult=1.02,dual_rot=True)
    stack(('roof',),'basalt',2.,.35,(.54,.88),(.37,.0038),(.71,.62),(.048,.5),val_mult=.94,dual_rot=True)
    stack(('sp_track','sp_apron'),'track',2.,.72,(.57,.86),(.55,.0077),(.48,.68),(.044,.4),
          blend_mode='MIX',sat_mult=.94,val_mult=.91,dual_rot=True)
    stack(('sp_court','sp_key','sp_apron2','court_mute'),'track',2.,.24,(.47,.76),(.36,.0053),(.51,.66),(.059,.33),sat_mult=.92,coat=.062,coat_rough=.36)
    stack(('sp_sand','sp_sand2'),'sand',1.7,.62,(.74,.94),(.58,.0082),blend_mode='MIX')
    stack(('sp_fieldA','sp_fieldB'),'cutgrass',2.4,.37,(.72,.96),(.65,.015),(.54,.73),(.038,.31),sat_mult=.83,val_mult=.92,dual_rot=True)
    stack(('grass','land_school','道 · 绿带','苑·moss'),'grass',2.,.58,(.77,.94),(.76,.023),(.63,.57),(.061,.42),
          sat_mult=.85,val_mult=.99,dual_rot=True)
    stack(('城市 · 滨湖绿草','city_earth'),'turf',2.51,.47,(.81,.96),(.72,.023),(.6,.61),(.065,.48),val_mult=.94,dual_rot=True)
    stack(('soil','花园 · 熟土','行道树 · 土壤'),'soil',1.3,.84,(.74,.92),(.7,.018),(.5,.52),(.13,.47),blend_mode='MIX',dual_rot=True)
    stack(('tree_bark',),'bark',1.5,.75,(.72,.9),(.67,.016),(.53,.54),(.12,.33),blend_mode='MIX')
    stack(('wood','benchwood','苑·iroko','苑·acacia','苑·oak','木作 · 栗色'),'wood',1.2,.48,(.36,.69),(.32,.0038),(.44,.61),(.11,.32),sat_mult=.87,coat=.16,coat_rough=.34)
    stack(('城市 · 浅色面砖','城市 · 石边','城市 · 窗套','城市 · 栗红','城市 · 蓝灰','city_lod_0','city_lod_1','city_lod_2','city_lod_3'),
          'plaster',2.,.28,(.61,.89),(.21,.004),(.95,.68),(.039,.32),val_mult=.97)
    # 7. Physically-Based Architectural Glass + Interior Curtain Depth
    for k in ('glass','glass2','glass3','wg_petrol','wg_cloud','wg_blue','wg_shadow','wg_curtain','wg_pale','gate_glass'):
        upgrade_glass(k, floor_h=3.9, coated=False)
    for k in ('teal','wg_teal','wg_green','wg_glint','苑·cyan','屋顶 · 天窗玻璃'):
        upgrade_glass(k, floor_h=3.9, coated=True)
    for k in ('ds_fog','ds_smoke'):
        upgrade_glass(k, floor_h=3.6, coated=False, dorm=True)
    if '城市 · 玻璃' in MATS:
        upgrade_glass('城市 · 玻璃', floor_h=3.05, coated=False, city=True)

    # 8. Polished Gate Granite & Authentic Metallic Finishes
    upgrade_gate_and_metals()
    import finishes
    finishes.finish()
    import south_base
    south_base.special_finishes()

    # 9. Mirror-Calm Natural Pond & Lake Water
    upgrade_water('苑·water', '254A40', ripple_str=0.122)
    upgrade_water('pool', '27524A', ripple_str=0.109)
    upgrade_water('城市 · 湖面', '315652', ripple_str=0.184)

    # 10. Natural Foliage (deep chlorophyll tones, per-leaf variation, backlit translucency)
    for m in bpy.data.materials:
        if ' LEAF ' in m.name or m.name in ('苑·vine','苑·vine2','苑·vine3','苑·leaf','苑·leaf2','city_f1','city_f2','city_f3','city_f4'):
            upgrade_foliage(m)

    for k in ('围栏 · 不锈钢尖头','围栏 · 榫槽','ds_grille','ds_pvc','ds_steel','未来 · 黄铜衬套','未来 · 缎光钢带','未来 · 磨砂侧边','未来 · 装订内页','南门 · 银灰蒙皮','南门 · 门头拉丝银','南门 · 锁边','南门 · 紧固螺帽','安全 · 黑灰铸座','安全 · 反光黄','南门 · 减速带黄'):
        finishes.micro(k,.0041,.339 if '南门' in k else .305,.00036,.128,.066,.17)
    import exposure_wear
    exposure_wear.finish()
    # 11. Rename & clean node layout
    for key,m in MATS.items():
        m['材质索引']=key
        if key in NAMES:m.name=NAMES[key]
        # Node placement follows the final rest-coordinate connections.
    for w in bpy.data.worlds:arrange(w.node_tree)
