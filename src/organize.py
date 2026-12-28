"""Non-rendering handles for moving each building as a unit. Keep world coordinates unchanged."""
from dc import bpy, Vector, collection

def build():
    sc=bpy.context.scene
    zones={z.name[:2]: z for z in sc.collection.children}
    if not any(k in zones for k in ('01','02','03','04','05','06','07','08')): return
    before={o.name:o.location.copy() for z in zones.values() if z.name[:2] in ('01','02','03','04','05','06','07','08') for o in z.all_objects if o.type=='MESH'}
    main=collection('00 · 一高 · 北院总定位')
    main.color_tag='COLOR_02'
    def anchor(col,title,x,y,parent=None,objects=(),size=1.26):
        loc=Vector((x,y,0))
        ctrl=bpy.data.objects.new('定位 · '+title,None)
        col.objects.link(ctrl)
        ctrl.empty_display_size=size
        ctrl.empty_display_type='PLAIN_AXES'
        ctrl.parent=parent
        ctr=loc.copy()
        while parent is not None:
            ctr-=parent.location
            parent=parent.parent
        ctrl.location=ctr
        ctrl['图面原坐标_m']=[float(v) for v in loc]
        ctrl['编辑提示']='移动、旋转此定位点会带动对应的整组模型。'
        for ob in objects:
            if ob.type!='MESH':continue
            if ob.parent: raise ValueError('Already grouped '+ob.name)
            ob.parent=ctrl
            ob.location-=loc
        return ctrl
    root=anchor(main,'一高 · 北院总基点',0,0,size=3)
    root['原点']='南门校名石花坛中心，+Y 沿校园中轴向北，+Z 向上。仅影响北院，不带动相机、台座及外部街景。'
    def group(col,title,x,y,parent=root,objects=None):
        return anchor(col,title,x,y,parent,list(col.all_objects) if objects is None else objects)
    for i,color in enumerate([1,2,3,2,4,5,6,4,8],1):
        z=zones.get(str(i).zfill(2))
        if z:z.color_tag='COLOR_%02d'%color
    if '01' in zones:
        a,b=zones['01'].children
        group(a,'校名石与花坛',0,0)
        for s,p in [(-1,'西'),(1,'东')]:
            group(b,p+'门亭',s*23.64,.35,objects=[o for o in b.objects if o.name.startswith(p+'门亭')])
            group(b,p+'伸缩门',s*14,.17,objects=[o for o in b.objects if o.name.startswith(p+'伸缩门')])
        group(b,'石墩与导向栏',0,0,objects=[o for o in b.objects if o.name.startswith('广场球墩')])
    if '02' in zones:
        a,b,c=zones['02'].children
        pivot=group(a,'未来雕塑',0,92.62)
        group(b,'菊花与苏铁',0,92.62,pivot)
        group(c,'旗台',0,112.80)
    if '03' in zones:
        cs=list(zones['03'].children)
        for c,(x,y) in zip(cs[:4],[(-64.79,40),(64.79,40),(61.7,90),(-61.7,90)]):
            p=group(c,c.name.split(' · ')[1],x,y)
            p['楼层']=6
            p['标准层高_m']=3.90
        for side,s in [('东',1),('西',-1)]:
            group(cs[4],side+'侧教学配楼',s*94.4,61.955,objects=[o for o in cs[4].objects if side in o.name])
            a=[o for o in cs[5].objects if o.type=='MESH' and side in o.name]
            group(cs[5],side+'折面棚',a[0].location.x,23.51,objects=a)
    if '04' in zones:
        z=zones['04']
        master=anchor(z,'综合办公楼',0,146.35,root,size=2.5)
        master['楼层']=7
        for c,(x,y) in zip(z.children,[(0,146.35),(-44.29,146.35),(-90.39,144.21),(44.29,146.35),(87.19,147.13)]):
            group(c,'综合楼'+c.name.split(' · ')[0],x,y,master)
    if '05' in zones:
        for c,(name,x,y) in zip(zones['05'].children,[('西餐厅',-77.0,213),('东餐厅',77,213),
                    ('状元桥与双池',0,218),('三亭与长廊',0,238),('日晷与校训石庭园',0,195)]):
            group(c,name,x,y)
    if '06' in zones:
        c1,c2,c3,c4,c5,c6=zones['06'].children
        master=group(c1,'田径场与塑胶基层',-53.5,390)
        group(c2,'足球场',-53.5,390,master)
        group(c6,'西看台',-107.55,390,master)
        for o in list(c3.objects):
            if o.type!='MESH':continue
            name=o.name.split(' · ')[1].split(' ｜')[0]
            frames=[k for k in c4.objects if k.type=='MESH' and name in k.name]
            if len(frames)!=2:raise ValueError('Court '+name)
            group(c3,'篮球场 '+name,o.location.x,o.location.y,master,[o]+frames)
        group(c5,'乒乓球区',10.85,434,master)
    if '07' in zones:
        from dorms import Y
        for c in zones['07'].children:
            i=int(c.name[3])
            if i<=6:
                p=group(c,'%d号学生公寓'%i,73.65,Y[i-1])
                p['楼层']=6
                p['标准层高_m']=3.60
            else:group(c,c.name.split(' · ')[1],74 if i==7 else 103.75,374.08)
    if '08' in zones:
        for c in zones['08'].children:
            if '蓝色长棚' in c.name:
                for s,p in [(-1,'西'),(1,'东')]:
                    obs=[o for o in c.all_objects if o.type=='MESH' and before[o.name].x*s>0]
                    group(c,p+'侧车棚与非机动车',s*65,2,objects=obs)
            else:
                desc=c.name.split(' · ')[0]
                group(c,desc if desc!='08B' else '教学内院',0,239 if desc in ('场地','校界') else 66)
    # Any remaining miscellaneous site items still move with the entire campus.
    for i in range(1,9):
        if '%02d'%i in zones:
            for ob in zones['%02d'%i].all_objects:
                if ob.type=='MESH' and ob.parent is None:ob.parent=root
    bpy.context.view_layer.update()
    def placed(o):
        w=o.matrix_basis.copy()
        while o.parent:
            w=o.parent.matrix_basis @ o.matrix_parent_inverse @ w
            o=o.parent
        return w.translation
    err,item=max(((placed(bpy.data.objects[n])-v).length,n) for n,v in before.items())
    if err>.0001: raise ValueError('Changed survey coordinates: '+str((err,item)))
    print('Building anchors',sum(o.type=='EMPTY' for o in sc.objects),'max drift',err,flush=True)
