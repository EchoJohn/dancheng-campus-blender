"""Assembly-level maintenance controls. The readout on a mesh is driven by a single
property on its building handle. SUM drivers only, no Python expressions or handlers.
All objects keep the existing linked meshes and PBR materials.
"""
import bpy
PROP='外墙与屋面旧化增减'
COURT='场地磨损增减'
ATTR='dc_wear_bias'
NAMES=['自强楼','卓越楼','明德楼','致远楼','综合办公楼','西餐厅','东餐厅','东侧教学配楼','西侧教学配楼']+[str(i)+'号学生公寓' for i in range(1,7)]
SOUTH=['至善楼','崇德楼','复兴楼','行健楼','办公楼','风华苑','星海楼','二号公寓','三号公寓','四号公寓','南端高层与切角附楼']
# Small comparable differences within each material family. The range is also useful
# if a building is repainted. The master intensity per material remains independent.
VALUES={**dict(zip(NAMES,[-.081,-.013,.014,.082,-.077,.053,-.045,.028,.071,-.037,.026,-.02,.062,.019,.096])),
        **dict(zip(['一中 · '+n for n in SOUTH],[-.051,-.026,.051,.069,-.08,.039,-.041,.019,.084,.045,-.011])),
        '田径场与塑胶基层':0.,'一中 · 南院田径环道':0.}

def mixer(nt):
    if nt.nodes.get('按单体调整'):return
    graph_in=next(k for k in nt.nodes if k.type=='GROUP_INPUT')
    factor=graph_in.outputs['痕迹强度']
    targets=[link.to_socket for link in factor.links]
    chain=[]
    for kind,name in [('ShaderNodeAttribute','按单体调整'),('ShaderNodeMath','基准值加增减量'),('ShaderNodeMath','保留材质强度')]:
        n=nt.nodes.new(kind)
        n.name=n.label=name
        n.width=174
        chain.append(n)
    attr,bias,strength=chain
    attr.attribute_type='OBJECT'
    attr.attribute_name=ATTR
    bias.operation='ADD';bias.inputs[0].default_value=1.
    strength.operation='MULTIPLY';strength.use_clamp=True
    nt.links.new(attr.outputs['Fac'],bias.inputs[1])
    nt.links.new(bias.outputs[0],strength.inputs[1]);nt.links.new(factor,strength.inputs[0])
    for target in targets:nt.links.new(strength.outputs[0],target)
    import surfaces
    surfaces.arrange(nt)

def setup():
    used=set();count=0;blocks=0;links=[]
    for key,initial in VALUES.items():
        handle=bpy.data.objects.get('定位 · '+key)
        if handle is None:continue
        field='田径' in key
        title=COURT if field else PROP
        parts=[]
        for ob in handle.children_recursive:
            if ob.type!='MESH' or ob in used:continue
            kinds=('球场 ·',) if field else ('外墙 ·','屋面 ·')
            mset={s.material for s in ob.material_slots if s.material and s.material.get('使用痕迹','').startswith(kinds)}
            if not mset:continue
            for m in mset:mixer(m.node_tree.nodes['使用痕迹'].node_tree)
            parts.append(ob)
        if not parts:continue
        handle[title]=float(initial)
        handle.id_properties_ui(title).update(min=-1.,max=1.,soft_min=-1.,soft_max=1.,step=1,precision=3,default=0.,
            description='−1 关闭这一组附加痕迹，0 跟随材质基准，+1 加倍并限制在 1 以内。基础纹理保留')
        handle['可调表面物件数']=len(parts)
        blocks+=1
        handle.update_tag()
        for o in parts:
            used.add(o);count+=1
            o[ATTR]=initial
            o.id_properties_ui(ATTR).update(min=-1.,max=1.,description='随定位点的旧化或磨损参数自动更新')
            links.append((o,handle,title))
            o.update_tag()
    # Refresh all copied scenes' property schemas before Blender evaluates any drivers.
    bpy.context.view_layer.update()
    for o,handle,title in links:
            fc=o.driver_add('["'+ATTR+'"]')
            d=fc.driver;d.type='SUM'
            var=d.variables.new();var.type='SINGLE_PROP';var.name='wear'
            t=var.targets[0];t.id=handle;t.data_path='["'+title+'"]'
    bpy.context.view_layer.update()
    assert all(o.animation_data.drivers[0].driver.is_valid for o,_,_ in links)
    print('Maintenance sliders',blocks,'bound objects',count,flush=True)
    return blocks,count
