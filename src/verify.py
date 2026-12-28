"""Read-only checks of a saved Dancheng campus file. Write the report, never the open blend file."""
import argparse, bpy, hashlib, json, math, sys
from collections import Counter
from pathlib import Path
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import dual_views as dv
parser=argparse.ArgumentParser()
parser.add_argument('--report',default='')
parser.add_argument('--draft',action='store_true',help='Do not require the two internal Markdown guides')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
report={}
errors=[]
def check(ok,txt):
    if not ok:errors.append(txt)
def xyz(v):return [round(float(x),5) for x in v]
def ctr(o):
    # Using parent transforms here includes objects hidden in solid view.
    mat=o.matrix_basis.copy()
    while o.parent:
        mat=o.parent.matrix_basis @ o.matrix_parent_inverse @ mat
        o=o.parent
    return mat
def points(o):
    m=o.data;p=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',p)
    w=np.asarray(ctr(o),dtype=float)
    return p.reshape(-1,3) @ w[:3,:3].T + w[:3,3]
def bounds(group):
    pp=np.array([tuple(ctr(o) @ Vector(q)) for o in group if o.type=='MESH' for q in o.bound_box])
    return {'最小坐标_m':xyz(pp.min(axis=0)),'最大坐标_m':xyz(pp.max(axis=0)),'外包长宽高_m':xyz(np.ptp(pp,axis=0))}
def tri(m):return len(m.loops)-2*len(m.polygons)
def unique_objs(objs):return {o.data for o in objs if o.type=='MESH'}
def sizes(objs):
    obs=[o for o in objs if o.type=='MESH'];ms=unique_objs(obs)
    return {'网格物件':len(obs),'不同网格':len(ms),'不同网格面数':sum(len(m.polygons) for m in ms),
            '不同网格三角面数':sum(tri(m) for m in ms),'含链接副本三角面数':sum(tri(o.data) for o in obs)}
source=Path(bpy.data.filepath)
assert source.is_file() and source.suffix=='.blend'
report['文件']=source.name
report['Blender']=bpy.app.version_string
with source.open('rb') as stream:report['SHA256']=hashlib.file_digest(stream,'sha256').hexdigest()
report['文件字节']=source.stat().st_size
scs=sorted(bpy.data.scenes,key=lambda s:s.name)
assert len(scs)==3
model,street,dawn=scs
check(bpy.context.scene==model,'启动时没有选择主场景')
check(street.use_fake_user and dawn.use_fake_user,'街景场景缺少保留标志')
check(all(s.unit_settings.system=='METRIC' and s.unit_settings.length_unit=='METERS' and abs(s.unit_settings.scale_length-1)<1e-6 for s in scs),'单位设置')
check(all(s.render.engine=='CYCLES' for s in scs),'渲染器')
check(not bpy.data.libraries,'检测到外部库')
check(not [o for o in bpy.data.objects if o.type in ('FONT','CURVE')],'仍有未转网格的文字或曲线')
check(not [t for t in bpy.data.texts if t.use_module or t.filepath],'发现外部文本或自动脚本')
check(not [f for f in bpy.data.fonts if f.filepath not in ('<builtin>','') and not f.packed_file],'外部字体')
check(not [p for p in bpy.utils.blend_paths(packed=False,local=True) if p and p!='<builtin>'],'尚有外部文件路径')
guides=sorted(t.name for t in bpy.data.texts)
if not args.draft:
    check(len(guides)==2,'未内嵌两份说明')
    check(all(len(t.as_string())>580 for t in bpy.data.texts),'内嵌说明长度异常')
imgs=[i for i in bpy.data.images if i.source in ('FILE','SEQUENCE','TILED','MOVIE')]
check(bool(imgs) and all(i.packed_file or i.packed_files for i in imgs),'存在未打包的图像')
report['依赖']={'内嵌图像':{i.name:sum(int(f.packed_file.size) for f in i.packed_files) for i in imgs},
              '外部库':len(bpy.data.libraries),'文本':guides}
report['单位']='1 Blender 单位 = 1 米，坐标为校内局部坐标。'
report['统计口径']='网格按应用修改器之前统计。开口的叶片、球场标线与蒙皮用于建筑可视化。'
report['场景']={}
def zones(sc):
    by_id={}
    for z in sc.collection.children:
        if z.name.startswith('00–08'):
            by_id['北院']=z
            by_id.update({x.name[:2]:x for x in z.children})
        else:by_id[z.name[:2]]=z
    return by_id
z0,z1,z2=[zones(sc) for sc in (model,street,dawn)]
check(z0.get('北院') is not None and z0['北院']==z1.get('北院')==z2.get('北院') and len(z0['北院'].children)==9,'一高整体集合缺失或未共享')
for i in [*range(9),10,12,13]:
    k='%02d'%i
    check(k in z0 and z0[k]==z1.get(k)==z2.get(k),'集合未共享 '+k)
check('09' in z1 and '09' not in z0 and '11' in z0 and '11' not in z1,'场景专用集合混入')
check(z0['14']==z1['14'] and '15' in z2 and '14' not in z2,'光照集合分离')
check(z1['09']==z2['09'] and '11' not in z2,'外部地块共享')
check(model.world==street.world and street.world!=dawn.world,'照明世界共享')
check(all(sum(o.type=='LIGHT' and o.data.type=='SUN' for o in s.objects)==1 for s in scs),'场景中太阳数量')
for s,n,frame in [(model,1,1),(street,74,731),(dawn,44,431)]:
    check(s.frame_current==frame and s.camera.name[:2]=='%02d'%n,s.name+' 初始镜头')
    obs=list(s.objects)
    report['场景'][s.name]={'初始帧':s.frame_current,'初始相机':s.camera.name,'物件总数':len(obs),'类型':dict(Counter(o.type for o in obs)),**sizes(obs)}
report['校内分区']={z.name:sizes(list(z.all_objects)) for k,z in z0.items() if k in ('01','02','03','04','05','06','07','08','12','13')}
campus=set(o for k,z in z0.items() if k in ('01','02','03','04','05','06','07','08') for o in z.all_objects if o.type=='MESH')
anchor=bpy.data.objects['定位 · 一高 · 北院总基点']
check(set(o for o in anchor.children_recursive if o.type=='MESH')==campus,'校内总定位的子对象与校内集合不一致')
south={o for o in z0['12'].all_objects if o.type=='MESH'}
road={o for o in z0['13'].all_objects if o.type=='MESH'}
both=campus|south|road
for name,group in (('一中 · 总基点',south),('校园路',road)):
    check({o for o in bpy.data.objects['定位 · '+name].children_recursive if o.type=='MESH'}==group,'定位分组 '+name)
check(not ((campus&south)|(road&campus)|(road&south)),'校区间错误地重复链接')
check(len(campus)+len(south)+len(road)==sum(o.type=='MESH' for o in model.objects)-len(z0['11'].all_objects),'校区以外异常物件')
check(all(not o.name.startswith(('学生模型','人物 · ','学生 · ','人形 · ','行人 · ')) for o in bpy.data.objects),'意外出现学生或行人模型')
control=[o for o in model.objects if o.type=='EMPTY']
check(len(control)==len(set(o.name for o in control)) and len(control)>=166,'定位点数异常')
report['定位点数']={'北院':sum(o.name.startswith('定位 · ') and '一中 · ' not in o.name and '校园路' not in o.name for o in control),
                  '一中':sum('一中 · ' in o.name for o in control),'校园路':sum(o.name=='定位 · 校园路' for o in control),'合计':len(control)}
report['北院合计']=sizes(campus)
report['一中合计']=sizes(south)
report['校园路']=sizes(road)
report['校内合计']=sizes(both)
if len(model.view_layers)>1:
    lite=model.view_layers[1]
    visible=[o for o in both if not o.hide_get(view_layer=lite)]
    report['建筑编辑视图']=sizes(visible)
    check(not lite.use and len(visible)>240 and sizes(visible)['含链接副本三角面数']<.55*sizes(both)['含链接副本三角面数'],'简化视图设置')
    check(model.view_layers[0].use and all(not o.hide_get(view_layer=model.view_layers[0]) for o in both),'完整视图有意外隐藏的校内物件')
elif not args.draft:check(False,'缺少建筑编辑视图')
allmesh=unique_objs(bpy.data.objects);ngons=0;small=[]
for m in allmesh:
    check(len(m.vertices)>2 and len(m.polygons)>0,m.name+' 为空')
    check(m.materials and all(m.materials),m.name+' 存在空材质槽')
    mi=np.empty(len(m.polygons),np.int32)
    m.polygons.foreach_get('material_index',mi)
    check(0<=int(mi.min())<=int(mi.max())<len(m.materials),m.name+' 材质索引')
    coords=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',coords)
    check(np.isfinite(coords).all(),m.name+' 非有限顶点')
    vi=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',vi)
    check(int(vi.min())>=0 and int(vi.max())<len(m.vertices),m.name+' 非法顶点索引')
    check(np.bincount(vi,minlength=len(m.vertices)).min()>=1,m.name+' 存在孤立顶点')
    a=np.empty(len(m.polygons),np.float32);m.polygons.foreach_get('area',a)
    if np.any(a<1e-10):small.append([m.name,int((a<1e-10).sum())])
    check(np.all(np.isfinite(a)) and a.min()>0,m.name+' 有零面积面')
    trial=m.copy()
    changed=trial.validate(verbose=False,clean_customdata=False)
    check(not changed,m.name+' 未通过 Blender 网格验证')
    bpy.data.meshes.remove(trial)
for m in bpy.data.materials:
    check(m.node_tree and any(node.type=='OUTPUT_MATERIAL' and node.inputs['Surface'].is_linked or node.type=='OUTPUT_MATERIAL' and node.inputs['Volume'].is_linked for node in m.node_tree.nodes),m.name+' 材质没有输出')
for ob in bpy.data.objects:
    mat=ctr(ob)
    check(np.isfinite(np.array(mat)).all() and abs(mat.determinant())>1e-12,ob.name+' 退化变换')
    if ob.type=='EMPTY':
        check((mat.translation-Vector(ob['图面原坐标_m'])).length<.00015,ob.name+' 定位发生偏移')
report['所有网格']=sizes(list(bpy.data.objects))
report['材质总数']=len(bpy.data.materials)
report['微小面_小于1e-10平方米_按局部坐标统计']=small
report['主要建筑及设施外包尺寸']={}
for name in ['自强楼','卓越楼','明德楼','致远楼','综合办公楼','西餐厅','东餐厅']+[str(i)+'号学生公寓' for i in range(1,7)]:
    p=bpy.data.objects['定位 · '+name]
    group=[o for o in p.children_recursive if o.type=='MESH' and not o.name.startswith(('修剪绿篱','球灌','香樟','杨树','双臂太阳能路灯'))]
    report['主要建筑及设施外包尺寸'][name]=bounds(group)
report['两侧教学内院']={}
for side,front,rear,sign in [('西','自强楼','明德楼',-1),('东','卓越楼','致远楼',1)]:
    title=side+'侧教学配楼'
    p=bpy.data.objects['定位 · '+title]
    group=[o for o in p.children_recursive if o.type=='MESH']
    envelope=bounds(group)
    dims=report['主要建筑及设施外包尺寸']
    dims[title]=envelope
    first=dims[front]['最大坐标_m'][1]
    end=envelope['最大坐标_m'][1]
    start=dims[rear]['最小坐标_m'][1]
    gap=round(start-end,4)
    check(len(group)==3 and envelope['最小坐标_m'][1]<first and 4.1<gap<5.5,title+' 南北端对位')
    report['两侧教学内院'][side]={'配楼北缘_Y_m':end,'后排建筑南缘_Y_m':start,'外包间隔_m':gap}
    # Check all mesh triangles for an elevated slab, even if they span the gap
    # without placing a vertex in it. AABB overlap is conservative here.
    low=np.array([sign*94.4-6.5,end+.08,.18])
    high=np.array([sign*94.4+6.5,start-.08,35.])
    blocked=[]
    for o in campus:
        pp=np.array([tuple(ctr(o) @ Vector(q)) for q in o.bound_box])
        if (pp.max(axis=0)<low).any() or (pp.min(axis=0)>high).any():continue
        verts=points(o)
        indices=np.empty(3*len(o.data.loop_triangles),dtype=np.int32)
        o.data.loop_triangles.foreach_get('vertices',indices)
        faces=verts[indices.reshape(-1,3)]
        if ((faces.max(axis=1)>low).all(axis=1)&(faces.min(axis=1)<high).all(axis=1)).any():
            blocked.append(o.name)
    check(not blocked,side+'侧通道异常 '+str(sorted(blocked)))
    report['两侧教学内院'][side]['通道中段上方相交物']=sorted(blocked)
for i in range(1,7):
    p=bpy.data.objects['定位 · '+str(i)+'号学生公寓']
    check(abs(ctr(p).translation.y-(277.70+(i-1)*38.55))<.001,'公寓间距 '+str(i))
for head,name in [('校内基准面 · 围墙内','校内基准面'),('霞红花岗岩 ·','校名石面板'),('未来 · 书本','未来雕塑'),('状元桥  /','状元桥')]:
    if name=='未来雕塑':objs=[o for c in z0['02'].children if c.name.startswith(head) for o in c.objects]
    else:objs=[o for o in campus if o.name.startswith(head)]
    report['主要建筑及设施外包尺寸'][name]=bounds(objs)
camp=points(bpy.data.objects['校内基准面 · 围墙内'])
camp=camp[camp[:,2]>-.1,:2]
check(len(camp)==6 and abs(np.ptp(camp[:,0])-231.8)<.001 and abs(np.ptp(camp[:,1])-492.82)<.001,'校内边界轮廓')
track=bpy.data.objects['400 米田径场 · 八道聚氨酯跑道']
v=points(track)[:4]
origin=ctr(track).translation
r=float(np.min(abs(v[:,0]-origin.x))); straight=float(np.ptp(v[:,1])); width=float(np.ptp(v[:,0])/8.)
length=2*straight+math.tau*(r+.30)
check(abs(length-400)<.0001 and abs(width-1.22)<.0001,'跑道解析尺度')
check(abs(track['第一道测量线周长_m']-length)<.0002 and track['道数']==8,'跑道元数据')
ball=bpy.data.objects['足球场 · 中圈、禁区、角球弧及训练线']
p=points(ball)
e=np.empty(len(ball.data.edges)*2,np.int32);ball.data.edges.foreach_get('vertices',e)
edge_lengths=np.abs(np.diff(p[e.reshape(-1,2)],axis=1).reshape(-1,3))[:,:2]
w,l=np.max(edge_lengths,axis=0)
check(abs(w-68)<.0001 and abs(l-96)<.0001,'足球场边线、端线')
check(sum(o.name.startswith('篮球 · ') for o in campus)==10 and sum(o.name.startswith('篮架 · ') for o in campus)==20,'篮球场或篮架不齐')
report['尺度复核']={'校内基准面顶点_m':[xyz(p) for p in camp],'田径场中心_m':xyz(origin),'内缘半径_m':round(r,5),
                    '第一道测量线解析周长_m':round(length,4),'直道_m':round(straight,5),'每道宽_m':round(width,4),
                    '足球场白线长宽_m':xyz([l,w]),'篮球场':10,'篮架':20}
names=['至善楼','崇德楼','复兴楼','行健楼','办公楼','风华苑','星海楼','二号公寓','三号公寓','四号公寓','南端高层与切角附楼','北门校名墙','一中旗台']
dims=report['一中主要建筑与设施外包尺寸']={}
for name in names:
    ob=bpy.data.objects.get('定位 · 一中 · '+name)
    check(ob is not None,'一中建筑定位缺失 '+name)
    if not ob:continue
    group=[o for o in ob.children_recursive if o.type=='MESH' and not any(' LEAF ' in m.name for m in o.data.materials) and not o.name.startswith('街景 · ')]
    dims[name]={'定位_m':xyz(ctr(ob).translation),**bounds(group)}
def origin(n):return np.array(dims[n]['定位_m'][:2])
if len(dims)==len(names):
    for nm,j in zip(names[6:10],(-225.21,-269.26,-313.47,-357.83)):
        check(abs(origin(nm)[1]-j)<.0001,'寝室坐标 '+nm)
    for nm,sig,Y in zip(names[:4],(1,-1,1,-1),(-82.885,-82.885,-125.335,-125.335)):
        check(origin(nm)[0]*sig>50 and abs(origin(nm)[1]-Y)<.2,'楼序和朝向 '+nm)
    check(abs(origin('办公楼')[0])<2. and -140.<origin('办公楼')[1]<-107.,'办公楼位置')
    check(abs(origin('一中旗台')[0])<2. and -93.<origin('一中旗台')[1]<-88.,'旗台位置')
asph=bpy.data.objects['校园路 · 沥青车行面']
west=bpy.data.objects['南院运动场 · 红褐跑道与灰绿硬地']
strip=bpy.data.objects['八道分隔 · 北端直跑延伸与虚实交接']
# Read back both straights of every lane from the first three four-point strips of each band.
v=points(strip)
arr=[]
for f in strip.data.polygons:
    if len(f.vertices)!=4:continue
    p=v[list(f.vertices)]
    if np.ptp(p[:,1])>78. and np.ptp(p[:,0])<.066:arr.append(p)
arr=sorted(arr,key=lambda a:float(a[:,0].mean()))
check(len(arr)==18,'一中操场两侧分道线数 '+str(len(arr)))
if len(arr)==18:
    xvals=np.array([p[:,0].mean() for p in arr])
    dist=np.array([np.ptp(p[:,1]) for p in arr])
    radius=.5*(xvals[9]-xvals[8])
    lane=(xvals[8]-xvals[0])/8.
    length=2*dist.mean()+math.tau*(radius+.30)
    check(abs(length-400)<.0002 and abs(lane-1.22)<.0001,'一中跑道实模测量线')
    check(np.max(abs(dist-west['直道长度_m']))<.0001 and abs(radius-west['跑道内缘半径_m'])<.0001,'一中内缘与直道')
    check(np.allclose(np.diff(xvals[:9]),1.22,atol=.0001) and np.allclose(np.diff(xvals[9:]),1.22,atol=.0001),'一中道宽')
    report['一中田径场']={'第一道测量线解析周长_m':round(float(length),4),'每道宽_m':round(float(lane),4),
        '直道长度_m':round(float(dist.mean()),5),'内缘半径_m':round(float(radius),4),'定位_m':xyz(ctr(west).translation),
        '道数':west['道数']}
counts={a:sum(o.name.startswith(a) for o in south) for a in ['一中 · 移动箱式篮球架','一中 · 排球网柱','排球 · 网绳与白包带','南院乒乓球桌 · 双拱架']}
check(list(counts.values())==[16,10,5,21],'南院运动设施数 '+str(counts))
report['一中运动设施']=counts
surface=points(asph)
check(np.allclose([np.ptp(surface[:,1]),np.mean(surface[:,1]),np.max(surface[:,2])],[16.96,-21.47,-.155],atol=.0001),'校园路宽度和标高')
scoord=ctr(bpy.data.objects['定位 · 一中 · 总基点']).translation
report['双校位置']={'北院原点_m':xyz(ctr(anchor).translation),'南院原点_m':xyz(scoord),'校园路外包':bounds([asph]),
               '南院地基':bounds([bpy.data.objects['一中 · 按街角切线收边地基']]),'两原点直线距离_m':round(float((scoord-ctr(anchor).translation).length),5)}
check(np.allclose(list(scoord),[.423,-43.698,0.],atol=.0001),'一中门墙基点')
report['相机']=[]
for s in scs:
    bpy.context.window.scene=s
    cur=s.frame_current
    markers=sorted(s.timeline_markers,key=lambda x:x.frame)
    check(len(markers)==80 and len(set(m.camera for m in markers))==80,s.name+' 标记数')
    check(len([ob for ob in s.objects if ob.type=='CAMERA'])==80,s.name+' 相机数')
    for k,m in enumerate(markers,1):
        s.frame_set(m.frame)
        check(m.frame==10*(k-1)+1 and s.camera==m.camera and s.camera.name[:2]=='%02d'%k,s.name+' 未切换至 '+str(k))
        check(abs(s.view_settings.exposure-({25:1.46,30:1.39,31:.71,33:2.05,39:.84,40:.66}.get(k,.38) if k<=42 else dv.exposure('%02d'%k)))<.0001,s.name+' 曝光 '+str(k))
        if s!=model:continue
        o=s.camera;d=o.data
        check(o['图册场景']==dv.SCENES[dv.scene_tag('%02d'%k)],'图册场景 '+str(k))
        desc={'编号':o.name[:2],'名称':o.name[5:],'帧':m.frame,'图册场景':o['图册场景'][:2],
              '位置_m':xyz(ctr(o).translation),'方向':xyz(ctr(o).to_3x3() @ Vector((0,0,-1))),'曝光_EV':round(float(s.view_settings.exposure),2)}
        if d.type=='ORTHO': desc['正交范围_m']=d.ortho_scale
        else:desc['焦距_mm']=round(float(d.lens),3)
        report['相机'].append(desc)
    s.frame_set(cur)
bpy.context.window.scene=model
cam=bpy.data.objects['10 · 双校区总平面 · 上北下南']
model.render.resolution_x=2880;model.render.resolution_y=9000
corners=np.array([tuple(ctr(cam) @ v) for v in cam.data.view_frame(scene=model)])[:,:2]
check(np.allclose(np.ptp(corners,axis=0),[288.,900.],atol=.001),'总平面视野')
check(np.allclose(np.mean(corners,axis=0),[-4.5,55],atol=.001),'总平面中心')
report['总平面边界_m']={'左下':xyz(corners.min(axis=0)),'右上':xyz(corners.max(axis=0))}
report['检查项']=['三场景与集合共享关系','资源已嵌入','每份网格的面、顶点、材质索引及 Blender validate',
                 '校内物件定位层级与基准面','东西配楼北端与后排教学楼之间的露天通道','跑道第一道数学周长与足球场边线','校园路宽度、一中楼序、操场和器材数量','三场景中全部相机的时间轴切换与曝光','正交总图覆盖范围']
report['错误']=errors
report['结论']='通过' if not errors else '存在异常'
if args.report:
    out=Path(args.report).resolve();out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf-8')
print(report['结论'],report['所有网格'],report['尺度复核'],str(errors)[:900],flush=True)
if errors:raise RuntimeError('Verification issues: '+str(len(errors)))
