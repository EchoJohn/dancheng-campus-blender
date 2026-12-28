"""Re-open the combined model and sample the paved areas directly from stored mesh triangles.
Run using Blender in background, optionally with -- --out path/to/report.json.
"""
from pathlib import Path
import argparse,sys,json,bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import hypot,ceil
p=argparse.ArgumentParser()
p.add_argument('--out',type=Path)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
sc=next(s for s in bpy.data.scenes if s.name.startswith('01'))
verts=[];tri=[];by=[];errors=[]
# Select bearing surfaces within the campus footprints. Exclude metal railing and foliage.
def xyz(o):
    a=o.matrix_basis.copy()
    while o.parent:
        a=o.parent.matrix_basis@o.matrix_parent_inverse@a
        o=o.parent
    return a
def check(flag,what):
    if not flag:errors.append(what)
for ob in sc.objects:
    if ob.type!='MESH' or ob.name.startswith('街景 · '):continue
    m=ob.data
    if any(' LEAF ' in t.name for t in m.materials):continue
    tr=xyz(ob)
    bounds=np.array([tr@Vector(k) for k in ob.bound_box])
    lo=bounds.min(axis=0);hi=bounds.max(axis=0)
    if hi[1]<-374. or lo[1]>-6. or lo[2]>.026 or hi[2]<-.182:continue
    if lo[0]>112 or hi[0]<-111 or max(hi[0]-lo[0],hi[1]-lo[1])<.388:continue
    if hi[2]>5. and lo[2]>-.01:continue
    v=np.empty(len(m.vertices)*3,dtype=np.float32)
    m.vertices.foreach_get('co',v)
    a=np.array(tr)
    v=v.reshape((-1,3))@a[:3,:3].T+a[:3,3]
    test=(v[:,2]>-.194)&(v[:,2]<.026)
    if not test.any():continue
    faces=np.empty(len(m.loop_triangles)*3,np.int32);m.loop_triangles.foreach_get('vertices',faces)
    faces=faces.reshape((-1,3))
    keep=faces[test[faces].all(axis=1)]
    if not len(keep):continue
    coords=v[keep,:2];x=coords[:,1,:]-coords[:,0,:];y=coords[:,2,:]-coords[:,0,:]
    keep=keep[abs(x[:,0]*y[:,1]-x[:,1]*y[:,0])>0.00005]
    if len(keep):
        pts,reindex=np.unique(keep.reshape(-1),return_inverse=True)
        tri.extend((reindex.reshape(-1,3)+len(verts)).tolist())
        by.extend([ob.name]*len(keep))
        verts.extend(v[pts].tolist())
tree=BVHTree.FromPolygons(verts,tri,all_triangles=True)
report={'文件':Path(bpy.data.filepath).name,'方法':'从展示场景的原始网格中选取 Z 介于 -0.194 和 0.026 米的铺地候选三角面，向下投射采样。排除冠叶、栏杆、车身等。记录采样段的地面高程，不评估通行安全。','候选三角面':len(tri),'路段':{}}
def surface(x,y):
    v,n,i,d=tree.ray_cast((x,y,.118),(0.,0.,-1.),.326)
    return (float(v.z),by[i]) if v is not None else (None,None)
def seg(title,a,b,pitch,limit=.043):
    cnt=ceil(hypot(b[0]-a[0],b[1]-a[1])/pitch)
    v=[];missing=[];jumps=[];surf={};last=None
    for i in range(cnt+1):
        x,y=(a[0]+i*(b[0]-a[0])/cnt,a[1]+i*(b[1]-a[1])/cnt)
        z,label=surface(x,y)
        if z is None:missing.append([round(x,4),round(y,4)])
        else:
            if last is not None and abs(last-z)>limit:
                jumps.append([round(x,4),round(y,4),round(last,4),round(z,4),label])
            surf[label]=surf.get(label,0)+1
            v.append(z)
        last=z
    stat={'起点_m':a,'终点_m':b,'采样间距上限_m':pitch,'点数':cnt+1,'无铺地':len(missing),'阶差超限':len(jumps),'相邻阶差阈值_m':limit,
          '异常位置':missing[:6]+jumps[:6],'最小高程_m':round(min(v),5) if v else None,'最大高程_m':round(max(v),5) if v else None,
          '表面统计':dict(sorted(surf.items(),key=lambda x:-x[1])[:8])}
    report['路段'][title]=stat
    check(not missing and not jumps,title)
    print(title,cnt+1,len(missing),len(jumps),stat['最小高程_m'],stat['最大高程_m'],stat['异常位置'][:1],flush=True)
for side,x in [('西',-14.183),('东',14.283)]:
    seg(side+'侧门前纵断面',(x,-7.18),(x,-53.732),.025)
for half,y in [('北',-17.738),('南',-25.162)]:
    seg('校园路'+half+'半幅',(-110.88,y),(109.999,y),.11)
seg('北院门外北侧步道',(-102.12,-9.371),(108.124,-9.371),.085)
seg('一中门外南侧步道',(-106.831,-34.072),(107.411,-34.072),.07)
seg('一中后区主路',(15.68,-142.62),(15.68,-373.399),.047)
seg('一中东侧横路',(12.84,-198.322),(109.63,-198.322),.042)
for i,y in enumerate((-200.5,-247.25,-291.37,-325.3),1):
    seg('一中场地与公寓之间 '+str(i),(-.98,y),(37.81,y),.052)
report['检查次数']=sum(x['点数'] for x in report['路段'].values())
report['问题']=errors
report['通过']=not errors
if args.out:args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print('Ground check',report['检查次数'],errors)
if errors:raise ValueError('Surface check failed')
