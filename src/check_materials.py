"""Run in background Blender. Trace live shaders, named attributes and mesh UVs after saving."""
import argparse, bpy, json, sys, hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np
parser=argparse.ArgumentParser()
parser.add_argument('--out',required=True)
parser.add_argument('--compare',action='store_true',help='Permit an earlier version without metric UVs')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
err=[];loose=[];reached=set()
def live(roots):
    visited=set()
    todo=list(roots)
    while todo:
        n=todo.pop()
        if n in visited:continue
        visited.add(n)
        todo.extend(l.from_node for i in n.inputs for l in i.links if l.is_valid and not l.is_muted)
    return visited
def arr(items,field,n=1,dtype=np.float32):
    x=np.empty(len(items)*n,dtype)
    items.foreach_get(field,x)
    return x.reshape(-1,n) if n>1 else x
def check(flag,text):
    if not flag:err.append(text)
def isimage(n):
    return n.type in ('TEX_ENVIRONMENT','TEX_IMAGE') and n.image
def source(slot):
    return sorted(set(n.image.name for n in live(l.from_node for l in slot.links) if isimage(n)))
def backing(m):
    return str(m.get('材质索引',m.name))
overrides=defaultdict(list);uses=defaultdict(list);uvmissing=[];tot=empty=0;bad=[];broken=[];uvpartial=[];rest=windows=channels=0
uvmap='UVMap'
meshes=set(o.data for o in bpy.data.objects if o.type=='MESH')
data={};needs={};weather={}
for m in sorted(bpy.data.materials,key=backing):
    nt=m.node_tree
    if not nt:err.append('无材质节点 '+m.name);continue
    nodes=live(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    images=[n for n in nodes if isimage(n)];reached.update(n.image for n in images)
    dead=[n.image.name for n in nt.nodes if isimage(n) and n not in nodes]
    if dead:loose.append([m.name,dead])
    needs[m]={n.attribute_name for n in nodes if n.type=='ATTRIBUTE' and n.attribute_type=='GEOMETRY'}
    ps=[n for n in nodes if n.type=='BSDF_PRINCIPLED']
    fields={k:sorted(set(v for p in ps for v in source(p.inputs[k]))) for k in ['Base Color','Roughness','Normal']}
    role=m.get('PBR')
    if role:
        channels+=1
        for k,c in [('Base Color','diff'),('Roughness','rough'),('Normal','disp')]:
            check('PBR · '+role+'_'+c in fields[k],m.name+' '+k+' 通道未接入 '+role)
        check(all(any(n.type=='UVMAP' and n.uv_map==uvmap for n in live([t])) for t in images),m.name+' 非指定 UV 坐标')
    if m.get('使用痕迹'):
        style=str(m['使用痕迹'])
        n=nt.nodes.get('使用痕迹')
        check(n in nodes and n.type=='GROUP' and n.node_tree,m.name+' 使用痕迹未与材质输出连接')
        if n in nodes:
            check(n.inputs['固定坐标'].is_linked and n.outputs['底色'].is_linked and n.outputs['粗糙度'].is_linked,m.name+' 使用痕迹输入输出异常')
            val=float(n.inputs['痕迹强度'].default_value)
            check(0.<=val<=1. and abs(val-m.get('痕迹初始强度',0.))<1.e-5,m.name+' 使用痕迹初始值不符')
            weather[style]=weather.get(style,0)+1
    check(len(nodes)>1,m.name+' 着色器无有效输出')
    data[backing(m)]={'显示名':m.name,'节点':len(nodes),'图像':sorted(set(t.image.name for t in images)),
           **({'使用痕迹':style,'强度':round(val,4)} if m.get('使用痕迹') and n in nodes else {}),'依赖属性':sorted(needs[m]),'贴图组':role or '','周期_m':m.get('重复尺寸_m',0),**{k:vs for k,vs in fields.items() if vs}}
for w in bpy.data.worlds:
    if w.node_tree:reached.update(n.image for n in live(n for n in w.node_tree.nodes if n.type=='OUTPUT_WORLD' and n.is_active_output) if isimage(n))
for mesh in sorted(meshes,key=lambda x:x.name):
    fs=mesh.polygons;tot+=len(fs)
    inds=arr(fs,'material_index',dtype=np.int32)
    area=arr(fs,'area')
    counts=np.bincount(inds,minlength=len(mesh.materials))
    areas=np.bincount(inds,weights=area,minlength=len(mesh.materials))
    check(len(counts)==len(mesh.materials),'索引越界 '+mesh.name)
    for i,m in enumerate(mesh.materials):
        if m==None:err.append(mesh.name+' 空材质');continue
        if counts[i]==0:empty+=1;continue
        uses[backing(m)].append((float(areas[i]),int(counts[i]),mesh.name))
        for attr in needs[m]:
            if mesh.attributes.get(attr) is None:err.append(mesh.name+' 缺少 '+attr)
    for nam in ('dc_rest','dc_glass'):
        a=mesh.attributes.get(nam)
        if a:
            val=arr(a.data,'vector',3)
            check(a.domain=='POINT' and len(val)==len(mesh.vertices) and np.isfinite(val).all(),mesh.name+' 属性 '+nam)
            if nam=='dc_rest':rest+=1
            if nam=='dc_glass':
                windows+=1
                check(np.ptp(val[:,0])>.4 and np.ptp(val[:,1])>.4 and val[:,2].max()<=1.01,mesh.name+' 窗格坐标')
    uv=mesh.uv_layers.get(uvmap)
    if not uv:uvmissing.append(mesh.name);continue
    check(uv.active_render and uv.active,mesh.name+' 默认 UV')
    xy=arr(uv.data,'uv',2).astype(float)
    lens=arr(fs,'loop_total',dtype=np.int32)
    starts=arr(fs,'loop_start',dtype=np.int32)
    check(np.isfinite(xy).all() and len(xy)==int(lens.sum()),mesh.name+' UV 有误')
    # Signed UV polygon area, computed relative to its first corner to avoid cancellation.
    p=xy-np.repeat(xy[starts],lens,axis=0)
    q=np.roll(p,-1,axis=0)
    ar=.5*np.abs(np.add.reduceat(p[:,0]*q[:,1]-p[:,1]*q[:,0],starts))
    fail=ar<1e-16
    if fail.any():bad.append([mesh.name,int(fail.sum()),round(float(area[fail].max()),8)])
    ratio=ar/np.maximum(area,1e-20)
    check_mask=(area>1e-6)&((ratio<.90)|(ratio>1.10))
    if check_mask.any():uvpartial.append([mesh.name,int(check_mask.sum()),round(float(np.min(ratio[check_mask])),4),round(float(np.max(ratio[check_mask])),4)])
for ob in bpy.data.objects:
    if ob.type!='MESH':continue
    for i,sl in enumerate(ob.material_slots):
        if sl.link=='OBJECT':
            check(bool(sl.material),'物件覆盖缺失 '+ob.name)
            if not sl.material:continue
            overrides[backing(sl.material)].append(ob.name)
            for att in needs.get(sl.material,[]):
                check(ob.data.attributes.get(att) is not None,ob.name+' 覆盖缺少 '+att)
for k,m in data.items():
    if k in overrides:
        m['对象覆盖数']=len(overrides[k]);m['对象示例']=overrides[k][:3]
    slots=sorted(uses[k],reverse=True)
    m.update({'网格数':len(slots),'总面数':sum(s[1] for s in slots),'实例前面积_m²':round(sum(s[0] for s in slots),3),'主要网格':[s[2] for s in slots[:4]]})
images={}
for im in sorted((im for im in bpy.data.images if im.source in {'FILE','TILED','SEQUENCE','MOVIE'}),key=lambda x:x.name):
    packed=list(im.packed_files);active=im in reached
    check(packed and packed[0].packed_file.size>0,'未打包 '+im.name)
    check(all(k>0 for k in im.size),'图像损坏 '+im.name)
    color=im.colorspace_settings.name
    if im.name.startswith('PBR · '):
        check(color==('sRGB' if im.name.endswith('_diff') else 'Non-Color'),'色彩空间 '+im.name)
    images[im.name]={'分辨率':list(im.size),'色彩空间':color,'活动路径':active,'内嵌字节':sum(p.packed_file.size for p in packed),'SHA256':hashlib.sha256(packed[0].packed_file.data).hexdigest() if packed else ''}
    if not args.compare:check(active,'未接入 '+im.name)
if not args.compare:
    check(not uvmissing,'缺少 UV')
    check(not bad,'零面积 UV')
    check(empty==0,'未使用材质槽')
    check(not loose,'断开图像节点')
    check(not uvpartial,'UV 比例异常')
    check(windows>0 and rest>0 and channels>0,'属性或通道未生效')
summary={'不同网格':len(meshes),'几何面':tot,'UV网格':len(meshes)-len(uvmissing),'缺少UV':len(uvmissing),'零面积UV':sum(z[1] for z in bad),'比例偏差超一成的面':sum(z[1] for z in uvpartial),'材质数':len(data),'已用材质':sum(bool(m['总面数'] or m.get('对象覆盖数')) for m in data.values()),'三通道绑定材质':channels,'图像路径生效的材质':sum(bool(m['图像']) and bool(m['总面数']) for m in data.values()),'图像总数':len(images),'活动图像':len(reached),'静止位置属性网格':rest,'窗格属性网格':windows,'空槽':empty,'问题':len(err)}
summary['有使用痕迹的材质']=sum(weather.values())
summary['分层材质']=weather
report={'文件':Path(bpy.data.filepath).name,'说明':'独立网格，未展开链接副本，按修改器前几何统计。UV 为米制可重复投影，允许重复覆盖。','概览':summary,'问题':err,'异常UV':bad,'UV比例明细':uvpartial,'未接入图像节点':loose,'未展开':uvmissing,'贴图':images,'材质':data}
Path(args.out).write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8')
print(summary,err[:12],bad[:6],uvpartial[:8],flush=True)
if err and not args.compare:raise RuntimeError('请检查材质报告')
