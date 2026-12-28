"""Exercise all controls on a saved file in RAM. Never save the transient test changes."""
from pathlib import Path
from mathutils import Vector
import sys,json,bpy,argparse
sys.path.insert(0,str(Path(__file__).resolve().parent))
import wear_controls as wc
p=argparse.ArgumentParser()
p.add_argument('--out',type=Path)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
scs=sorted(bpy.data.scenes,key=lambda s:s.name)
assert len(scs)==3
sc=scs[0]
bpy.context.window.scene=sc
bpy.context.window.view_layer=sc.view_layers[0]
vl=bpy.context.view_layer
def update():
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()
update()
sections=[next(k for k in vl.layer_collection.children if k.collection.name.startswith(s)) for s in ('00–08','12 ·','13 ·')]
anchors=[bpy.data.objects['定位 · '+s] for s in ('一高 · 北院总基点','一中 · 总基点','校园路')]
report={'文件':Path(bpy.data.filepath).name,'说明':'后台重开测试，临时隐藏、移动、调整均在内存中还原。测试进程不保存 blend。'}
def geometry(s):
    return [o for o in s.collection.all_objects if o.type=='MESH']
parts=[geometry(s) for s in sections]
sample=[next(o for o in group if o.visible_get(view_layer=vl) and max(o.dimensions)>10) for group in parts]
visible=lambda:[sum(o.visible_get(view_layer=vl) for o in objs) for objs in parts]
base=visible();shown={}
points=[s.matrix_world.translation.copy() for s in sample]
for i,section in enumerate(sections):
    section.hide_viewport=True;update();states=visible()
    assert states==[n if i!=j else 0 for j,n in enumerate(base)],states
    shown[section.collection.name]=states
    section.hide_viewport=False;update()
    ctrl=anchors[i];loc=ctrl.location.copy()
    inc=Vector((.372,-.781,1.202))
    ctrl.location=loc+inc;update()
    assert all((o.matrix_world.translation-p-(inc if i==j else Vector())).length<.00025 for j,(o,p) in enumerate(zip(sample,points)))
    ctrl.location=loc;update()
    assert all((o.matrix_world.translation-p).length<.00025 for o,p in zip(sample,points))
assert visible()==base
report['分区独立移动']=True
report['隐藏单一区域后仍可见网格数']={'顺序':['一高','一中','校园路'],'全部显示':base,**shown}
print('Hierarchy test',base,shown,flush=True)
targets={};orig={};recs={}
for i,key in enumerate(wc.VALUES):
    handle=bpy.data.objects['定位 · '+key]
    prop=wc.COURT if '田径' in key else wc.PROP
    assert prop in handle,handle
    obs=[o for o in handle.children_recursive if wc.ATTR in o]
    assert len(obs)==handle['可调表面物件数'] and obs
    for o in obs:
        ad=o.animation_data.drivers
        assert len(ad)==1 and ad[0].data_path=='["'+wc.ATTR+'"]'
        dr=ad[0].driver
        assert dr.type=='SUM' and len(dr.variables)==1 and dr.is_valid
        var=dr.variables[0];dest=var.targets[0]
        assert var.type=='SINGLE_PROP' and dest.id==handle and dest.data_path=='["'+prop+'"]'
        assert o not in targets
        targets[o]=(handle,prop)
    orig[handle]=(prop,float(handle[prop]))
    recs[key]={'滑块':prop,'物件数':len(obs),'默认值':round(float(handle[prop]),4)}
assert set(targets)=={o for o in bpy.data.objects if wc.ATTR in o}
def evaluate():
    dg=update()
    for o,(h,prop) in targets.items():
        v=o.evaluated_get(dg)[wc.ATTR]
        assert abs(v-h[prop])<.00001,(o.name,h.name,v,h[prop])
evaluate()
for i,(handle,(prop,_)) in enumerate(orig.items()):
    handle[prop]=float((2.*i/(len(orig)-1))-1.);handle.update_tag()
for scene in scs:
    bpy.context.window.scene=scene;evaluate()
for handle,(prop,init) in orig.items():handle[prop]=init;handle.update_tag()
for scene in reversed(scs):
    bpy.context.window.scene=scene;evaluate()
report['单体调节']={'组数':len(recs),'受控物件':len(targets),'场景数':len(scs),'校验方法':'逐一核对控制点和被驱动物件，向各组写入不同测试值，在三个场景内读取全部受控物件，再恢复初值并检查。','控制点':recs}
report['通过']=True
if args.out:args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print('Controls pass',len(recs),len(targets),flush=True)
