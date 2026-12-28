"""Exterior daylight and calibrated cameras."""
from dc import *
from math import radians, atan, degrees
import math
import dual_views as dv

def light(c):
    scene=bpy.context.scene
    world=bpy.data.worlds.new('中原 · 初夏天光')
    world.use_nodes=True; scene.world=world
    nt=world.node_tree
    bg=next(k for k in nt.nodes if k.type=='BACKGROUND')
    bg.inputs['Strength'].default_value=.88
    bg.location=(480,50)
    vec=node(nt,'ShaderNodeTexCoord',-1150,40)
    rz=node(nt,'ShaderNodeMapping',-910,40)
    sun_a=-52.0
    rz.inputs['Rotation'].default_value[2]=radians(-34.23-sun_a)
    # Match the measured peak of the sky texture to the light's elevation without tipping the horizon.
    rz.inputs['Scale'].default_value[2]=math.tan(radians(47.856))/math.tan(radians(32.5))
    tex=node(nt,'ShaderNodeTexEnvironment',-620,40)
    im=bpy.data.images.load(str(BASE/'assets/kloofendal_48d_partly_cloudy_puresky_4k.hdr'),check_existing=True)
    im.name='Clouds • Poly Haven | Kloofendal 48d'
    im.pack()
    tex.image=im
    # Suppress HDRI sun peak for diffuse rays so the physical Sun lamp casts clean single shadows,
    # while camera and glossy reflections retain full crisp sky & cloud highlights.
    clamp_diff=node(nt,'ShaderNodeVectorMath',-260,180,operation='MINIMUM')
    clamp_diff.inputs[1].default_value=(2.6,2.8,3.4)
    clamp_cam=node(nt,'ShaderNodeVectorMath',-260,-80,operation='MINIMUM')
    clamp_cam.inputs[1].default_value=(12.0,12.0,14.0)
    lp=node(nt,'ShaderNodeLightPath',-260,420)
    cam_or_gloss=node(nt,'ShaderNodeMath',-40,360,operation='MAXIMUM')
    nt.links.new(lp.outputs['Is Camera Ray'],cam_or_gloss.inputs[0])
    nt.links.new(lp.outputs['Is Glossy Ray'],cam_or_gloss.inputs[1])
    mix_sky=node(nt,'ShaderNodeMixRGB',180,50,blend_type='MIX')
    nt.links.new(vec.outputs['Generated'],rz.inputs['Vector'])
    nt.links.new(rz.outputs[0],tex.inputs['Vector'])
    nt.links.new(tex.outputs[0],clamp_diff.inputs[0])
    nt.links.new(tex.outputs[0],clamp_cam.inputs[0])
    nt.links.new(cam_or_gloss.outputs[0],mix_sky.inputs[0])
    nt.links.new(clamp_diff.outputs[0],mix_sky.inputs[1])
    nt.links.new(clamp_cam.outputs[0],mix_sky.inputs[2])
    nt.links.new(mix_sky.outputs[0],bg.inputs['Color'])
    l=bpy.data.lights.new('晨光 · 东南','SUN')
    l.energy=5.10;l.color=(1.0,.916,.801);l.angle=radians(.66)
    sun=bpy.data.objects.new(l.name,l); c.objects.link(sun)
    az=radians(sun_a);el=radians(32.5)
    sun.location=(100,-66,178)
    sun.rotation_euler=Vector((cos(az)*cos(el),sin(az)*cos(el),sin(el))).to_track_quat('Z','Y').to_euler()

def cameras(c):
    sc=bpy.context.scene
    cams={}
    def view(key,name,eye,target,lens=48,shift=0,ortho=0):
        ca=bpy.data.cameras.new(name)
        o=bpy.data.objects.new(key+' · '+name,ca);c.objects.link(o)
        ca.lens=lens;ca.shift_y=shift
        if ortho: ca.type='ORTHO';ca.ortho_scale=ortho
        if key in ('10','27'):ca.sensor_fit='VERTICAL'
        o['图册帧号']=(int(key)-1)*10+1
        o['图册场景']=dv.SCENES[dv.scene_tag(key)]
        o['建议画幅']={'10':'8 : 25','27':'3 : 4'}.get(key,'3 : 2')
        ca.clip_start=.16 if not ortho else 1;ca.clip_end=4000;ca.display_size=1.1
        ca.passepartout_alpha=1.
        o.location=eye;o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        cams[key]=o; return o
    view('01',*dv.OPTICS['01'])
    view('02','校门 · 校名石',(0,-10.18,1.45),(0,38,7.20),18.3,.078)
    view('03','中轴广场 · 四座教学楼',(0,-141,86),(0,125,11),29.1,-.031)
    view('04','综合办公楼正立面',(0,32,3.8),(0,143,6.3),43,.065)
    view('05','未来 · 书与星',(-1.92,76.18,1.73),(.03,92.61,4.59),27.75,.025)
    view('06','西侧教学楼 · 自强楼',(.42,-16.733,10.45),(-57.12,48.272,12.31),34,.021)
    view('07','后花园 · 状元桥',(-25.6,192.8,13.6),(2,224,1.55),33)
    view('08','运动区 · 东南球场',(143,211,176),(-31,373,2),38)
    view('09','学生公寓 · 西南',(-23,211,30),(58,335,11),41,-.012)
    view('10',*dv.OPTICS['10'])
    view('11','校门斜角',(-14.2,-15.2,1.68),(5,14,4.4),29,.048)
    view('12','食堂与花园',(-116,75,114),(0,217,3),40)
    view('13','校园东南鸟瞰',(315,-305,308),(0,174,2),43)
    view('14','主楼屋顶及廊庭',(114.5,46,90),(2,147,10),41)
    view('15','阳光跑道',(-99.1,318.3,2.15),(-24,411,4.85),30,.028)
    view('16','园中回望',(6,232,3.1),(0,153,6.01),34,.091)
    view('17','学子广场',(0,12.85,1.64),(0,120,5.18),30.51,.089)
    view('18','南校门航视',(0,-52,28),(0,72,5),32,-.039)
    view('19','旗台与中庭',(-20.12,92.34,6.81),(2,133,11.25),26,.029)
    view('20','双池与桥',(-7.30,209.96,1.81),(-.609,217.39,.846),31)
    view('21','校园路与公园东路',(-306,-180,156),(0,131,14),32,.035)
    view('22','轴测 · 北院建筑组团',(-662,-185,606),(-4.2,238,7.34),50,0,602)
    view('23','公寓 · 揽月楼',(14.85,254.73,2.96),(45.48,278.81,10.38),23.85,.054)
    view('24','桃李苑 · 东南立面',(-18.7,161.98,8.89),(-74,210.24,5.24),31,.031)
    view('25','教学楼内院',(51.8,76.88,10.81),(39.81,49.51,8.03),24,.004)
    view('26','综合楼 · 楼名与屋顶格架',(-13.9,108.51,21.88),(-.43,135.84,21.312),38.46,.01)
    view('27','未来 · 立面竖幅',(-.17,77.42,1.61),(-.08,92.62,4.44),31.7,.041)
    view('28','西侧报告厅',(-44.5,109.3,3.26),(-74.8,132.61,6.39),36,.034)
    view('29','正门门亭',(10.8,-11.123,1.73),(22.52,-2.251,2.126),33,.032)
    view('30','校训石 · 书页',(-7.06,174.05,2.31),(-.14,185.07,1.82),45)
    view('31','东餐厅与格栅门廊',(22.51,162.51,7.68),(66.7,206.5,6.99),30.52,.012)
    view('32','园林 · 双池与三亭',(3.148,193.62,10.661),(0,230.581,2.141),20.38,.018)
    view('33','教学内院 · 公用电话',(36.24,64.93,1.57),(34.55,61.14,1.34),35.3)
    view('34','球场 · 东望学生公寓',(-17.69,273.17,3.21),(-4.52,291.1,2.67),31,.024)
    view('35','西看台 · 五跨张拉膜',(-75,372,9.8),(-107,390,3.85),35)
    view('36','霞红石 · 校名铜字',(-8.18,-6.62,1.175),(-5.24,-.24,1.439),62.38,.008)
    view('37','综合楼 · 采光顶与格栅',(10.252,134.259,38.163),(-.516,146.691,25.65),37)
    view('38','广场 · 金菊与苏铁',(-.887,83.293,1.75),(-.18,86.537,.726),42,.023)
    view('39','花园 · 日晷刻度',(.735,206.782,3.43),(0,203.344,1.637),51,-.007)
    view('40','校园路 · 砖柱与树池',(48.637,-10.371,1.587),(38.612,-8.948,.971),31.1,.021)
    view('41','篮球场 · 篮板和编网',(-7.682,293.029,2.278),(-5.54,296.636,3.158),53,.027)
    view('42','学生公寓 · 分格窗和双外机',(43.024,260.135,10.10),(48.657,268.501,9.832),36.88,.012)
    for key,spec in dv.OPTICS.items():
        if key not in cams:view(key,*spec)
    for key,ob in cams.items():
        mark=sc.timeline_markers.new(ob.name,frame=(int(key)-1)*10+1);mark.camera=ob
    sc.frame_start=1;sc.frame_end=1+(len(cams)-1)*10
    # Meter deep shade separately from the open square without adding fictitious lamps.
    for frame,ev in [(1,.38),(241,1.46),(251,.38),(291,1.39),(301,.71),(311,.38),(321,2.05),
                     (331,.38),(381,.84),(391,.66),(401,.38),*((int(k)*10-9,dv.exposure(k)) for k in dv.OPTICS if int(k)>42)]:
        sc.view_settings.exposure=ev
        sc.keyframe_insert(data_path='view_settings.exposure',frame=frame)
    action=sc.animation_data.action
    action.name='曝光 · 广场、树荫与庭园'
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
    sc.frame_set(1);sc.camera=cams['01']
    return cams

def config(sc):
    sc.render.engine='CYCLES'
    sc.render.resolution_x=2880;sc.render.resolution_y=1920;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='8'
    sc.render.image_settings.compression=20
    sc.render.film_transparent=False
    sc.render.use_persistent_data=False
    sc.render.filepath='//renders/'
    sc.cycles.samples=64; sc.cycles.use_denoising=True
    sc.cycles.device='GPU'
    sc.cycles.pixel_filter_type='BLACKMAN_HARRIS'
    sc.cycles.filter_width=1.24
    sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.018
    sc.cycles.max_bounces=8;sc.cycles.diffuse_bounces=4; sc.cycles.glossy_bounces=4
    sc.cycles.transmission_bounces=4;sc.cycles.transparent_max_bounces=8
    sc.cycles.sample_clamp_indirect=5.0
    sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False
    sc.cycles.preview_samples=24
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.38
    sc.render.dither_intensity=1.0

def use_device(sc):
    try:
        p=bpy.context.preferences.addons['cycles'].preferences
        for k in ['OPTIX','CUDA','HIP','METAL','ONEAPI']:
            try:
                p.compute_device_type=k
                p.get_devices_for_type(k)
                if not any(d.type==k for d in p.devices):continue
                for d in p.devices: d.use=(d.type==k)
                sc.cycles.device='GPU';print('Cycles',k,flush=True);return
            except Exception:continue
    except Exception as exc:print('Device fallback',exc,flush=True)
    sc.cycles.device='CPU'

def set_viewport(sc):
    # Open the active Layout in the overview. Preserve the specialised editing workspaces.
    for screen in [bpy.context.screen]:
        for a in screen.areas:
            if a.type=='OUTLINER':
                sp=a.spaces.active
                sp.show_restrict_column_render=True
                sp.show_restrict_column_viewport=True
                sp.show_restrict_column_select=True
            if a.type!='VIEW_3D': continue
            sp=a.spaces.active; sp.clip_end=5000;sp.clip_start=.08
            sp.overlay.show_overlays=False; sp.show_region_ui=False;sp.camera=sc.camera
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
            sp.shading.light='STUDIO'
            sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
            sp.shading.curvature_ridge_factor=.78
            sp.shading.curvature_valley_factor=.66
            sp.shading.show_specular_highlight=True
            rv=sp.region_3d;rv.view_location=(-1,53,8)
            rv.view_rotation=sc.camera.rotation_euler.to_quaternion()
            rv.view_distance=1013
            rv.view_perspective='CAMERA';rv.view_camera_zoom=15.0
    for screen in bpy.data.screens:
        if screen==bpy.context.screen:continue
        for a in screen.areas:
            if a.type=='VIEW_3D':
                a.spaces.active.clip_end=5000
    for ob in bpy.context.selected_objects: ob.select_set(False)

def build():
    sc=bpy.context.scene
    c=collection('10 · 建筑摄影')
    config(sc);light(collection('14 · 午后天光'))
    return cameras(c)


def showroom(current,cams):
    """Three linked scenes. Editing any campus object updates all views."""
    current.name=dv.SCENES['01']
    current['模型用途']='郸城一高与一中 · 公开影像外观复原 · 非测绘成果'
    current['基准']='北院南门题字花坛为原点，校园路横贯东西，一中在路南。1 Blender 单位为 1 米。'
    context=None
    collections=list(current.collection.children)
    for item in collections:current.collection.children.unlink(item)
    use_root=any(z.name.startswith('12 ·') for z in collections)
    if use_root:
        north=collection('00–08 · 郸城一高（校园路北）')
        north.color_tag='COLOR_02'
        north['编辑']='定位 · 一高 · 北院总基点 对整个北院有效。两排教学楼之间保留露天空隙。'
    for item in sorted(collections,key=lambda c:c.name):
        dst=north if use_root and item.name[:2] in {'00','01','02','03','04','05','06','07','08'} else current.collection
        dst.children.link(item)
    city=next((c for c in current.collection.children if c.name.startswith('09 ·')),None)
    if city is not None:
        context=current.copy()
        context.use_fake_user=True
        context.name=dv.SCENES['02']
        assert current.collection != context.collection and city.name in context.collection.children
        current.collection.children.unlink(city)
        context['校外说明']='四侧街道和邻近街坊只作环境参照。相邻学校及住宅组团为示意体量。'
        context.frame_set(731)
        context.camera=cams['74']
        context.render.filepath='//renders/streets/'
        morning=context.copy()
        morning.use_fake_user=True
        morning.name=dv.SCENES['03']
        cl=next(z for z in context.collection.children if z.name.startswith('14 ·'))
        sun=next(o for o in cl.objects if o.type=='LIGHT')
        morning.collection.children.unlink(cl)
        dawnlight=sun.copy()
        dawnlight.data=sun.data.copy()
        dawnlight.name='晨光 · 东北向斜照'
        dawnset=bpy.data.collections.new('15 · 晨光')
        morning.collection.children.link(dawnset)
        dawnset.objects.link(dawnlight)
        morning.world=context.world.copy()
        morning.world.name='中原 · 清晨天光'
        dv.dawn(morning.world,dawnlight)
        morning.frame_set(431)
        morning.camera=cams['44']
        morning.render.filepath='//renders/east/'
        morning.view_layers[0].name='清晨街景'
    # The reveal, stone lip and background belong exclusively to the model display.
    base=collection('11 · 模型展示台（可隐藏）')
    mat('台面 · 象牙灰','D4CFC1',.61,0,.17)
    mat('底板 · 暖灰','CBC7BB',.57,.07,.21)
    mat('阴影缝 · 钛金','615347',.43,.72)
    mat('台面 · 中性灰','D4D6D5',.84,.0,.05)
    p=[(-86.905,-375.227),(107.682,-375.227),(112.722,-370.187),(112.722,486.27),
          (-106.45,486.27),(-121.203,470.915),(-121.203,4.28),(-117.31,-6.481),
          (-117.31,-30.215),(-111.821,-44.47),(-111.821,-350.311)]
    g=Geo()
    g.slab('台面 · 象牙灰',p,-.912,.746)
    g.slab('底板 · 暖灰',p,-4.865,3.72)
    inset=[(-4.15+(x+4.15)*.9984,55.3+(y-55.3)*.9993) for x,y in p]
    g.slab('阴影缝 · 钛金',inset,-1.158,.262)
    g.slab('阴影缝 · 钛金',inset,-5.331,.476)
    ob=g.finish('双校区地块 · 展示台座',base,(-4.1,55,0),.071)
    ob['用途']='仅用于模型展示，可独立隐藏。校内地坪标高 Z = 0 m。'
    g.base('台面 · 中性灰',0,231,-5.741,3600,3600,.412)
    floor=g.finish('无缝背景 · 仅渲染',base,(0,231,-5.328))
    floor.hide_viewport=True
    current.frame_set(1);current.camera=cams['01']
    current['场景切换']='01 双校区及校园路 · 02 含街坊的午后街景 · 03 清晨街景。三场景共享两院及校园路。'
    current.view_layers[0].name='完整模型'
    if context:context.view_layers[0].name='街景与校园'
    lite=current.view_layers.new('建筑编辑 · 隐藏植栽和车辆')
    lite.use=False
    lite.update()
    hidden=0
    for ob in current.objects:
        if ob.type!='MESH':continue
        if ob.name.startswith(('金菊盆栽','苏铁花环','街景 · ','紫藤长廊  /  攀援枝叶')) or any(' LEAF ' in m.name for m in ob.data.materials):
            ob.hide_set(True,view_layer=lite)
            hidden+=1
    print('Architecture view layer excludes',hidden,'details for editing',flush=True)
    return context
