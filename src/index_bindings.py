"""Read-only pass on a saved Blender file. Include effective object overrides and skip unused slots.
blender -b project.blend -t 3 -noaudio --python-exit-code 1 -P src/index_bindings.py -- <dir>
"""
from pathlib import Path
import bpy
import sys,json,hashlib,collections
import numpy as np
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
src=Path(__file__).resolve().parent
root=Path(argv[0]).resolve() if argv else Path(bpy.data.filepath).resolve().parent
read=lambda rel:json.loads((root/rel).read_text('utf8'))
def hash_file(fn):
    m=hashlib.sha256()
    with open(fn,'rb') as f:
        for part in iter(lambda:f.read(1048576),b''):m.update(part)
    return m.hexdigest()
def srgb(rgb):
    def f(a):
        a=max(0.,min(a,1.))
        return round(255*(12.92*a if a<=.0031308 else (1.055*pow(a,1/2.4)-.055)))
    return '#'+''.join('%02X'%f(q) for q in rgb[:3])
report=read('模型核验.json')
assert report['SHA256']==hash_file(bpy.data.filepath)
review=read('材质核验.json')
anchors=read('资料/定位点索引.json')
manifest_path=Path('assets/pbr/manifest.json')
manifest=json.loads(((root if (root/manifest_path).is_file() else src.parent)/manifest_path).read_text('utf8'))
roles={k:{z:b[z] for z in ['asset','source','files','authors','license','repository']} for k,b in manifest.items()}
mat_info=review['材质']
alias=json.loads((src/'材质中文检索名.json').read_text('utf8'))
midx={}
mats=[]
live_users=collections.Counter()
overrides=collections.Counter()
for m in sorted(bpy.data.materials,key=lambda m:m.name):
    key=str(m.get('材质索引',m.name))
    item=mat_info[key]
    assert m.name==item['显示名'] and item['贴图组']==str(m.get('PBR',''))
    if item['贴图组']:assert item['贴图组'] in roles
    data=dict(key=key,n=m.name,alias=alias.get(key,''),c=srgb(m.diffuse_color),attr=item['依赖属性'],nt=item['节点'],pbr=item['贴图组'],
              scale=item['周期_m'],wear=item.get('使用痕迹',''),value=item.get('强度',None))
    midx[m]=len(mats)
    mats.append(data)
assert len(midx)==len(mat_info)
groups=[]
gidx={a['name']:k for k,a in enumerate(anchors)}
for a in anchors:
    groups.append([a['name'],a['area'],gidx.get(a['parent'],-1)])
outside=len(groups)
groups.append(['校外环境与展示台','校外',-1])
def owner(o):
    p=o.parent
    while p:
        if p.name in gidx:return gidx[p.name]
        p=p.parent
    return outside
blocks=[];nums={};counts={}
objlist=sorted((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:o.name)
uses=collections.Counter(o.data for o in objlist)
for mesh in sorted(uses,key=lambda m:m.name):
    slots=np.empty(len(mesh.polygons),np.int32)
    mesh.polygons.foreach_get('material_index',slots)
    vals=np.bincount(slots)
    assert sum(vals)==len(slots)>0 and len(vals)<=len(mesh.materials)
    counts[mesh]=[(i,int(c)) for i,c in enumerate(vals) if c>0]
    nums[mesh]=len(blocks)
    blocks.append([mesh.name,uses[mesh]])
bindings=[];seq={};objs=[]
touched=set()
face_hits=slot_hits=override_hits=no_poly=0
for o in objlist:
    mesh=o.data
    grp=owner(o)
    touch=grp
    while touch>=0 and touch not in touched:
        touched.add(touch)
        touch=groups[touch][2]
    slots=[]
    no_poly+=len(o.material_slots)-len(counts[mesh])
    own=set()
    for slot,n in counts[mesh]:
        ref=o.material_slots[slot]
        m=ref.material
        assert m and m in midx,(o.name,slot)
        idx=midx[m]
        direct=int(ref.link=='OBJECT')
        if not direct:assert m==mesh.materials[slot]
        if direct:overrides[idx]+=1
        own.add(idx)
        slots.append((idx,slot+1,n,direct))
        face_hits+=n;slot_hits+=1;override_hits+=direct
    for i in own:live_users[i]+=1
    key=nums[mesh],tuple(slots)
    if key not in seq:
        seq[key]=len(bindings)
        bindings.append(key)
    objs.append((o.name,grp,seq[key]))
for i,m in enumerate(mats):
    m['used']=live_users[i]
    m['override']=overrides[i]
    assert m['used']>0,m
for i,g in enumerate(groups):
    if i not in touched:print('No mesh descendants',g[0])
tot=report['所有网格']
assert tot['网格物件']==len(objs) and tot['不同网格']==len(blocks)
assert sum(len(m.polygons) for m in uses)==tot['不同网格面数']
assert sum(len(m.polygons)*v for m,v in uses.items())==face_hits
by_area=collections.Counter(groups[o[1]][1] for o in objs)
print('Area checks',by_area,flush=True)
assert len(objs)-by_area['校外']==report['校内合计']['网格物件']
area_hits=collections.Counter()
for name,g,b in objs:
    pids={m for m,slot,n,link in bindings[b][1] if mats[m]['pbr']}
    if pids:area_hits[groups[g][1]]+=1
stats=dict(网格物件=len(objs),不同网格=len(blocks),物件分区=dict(by_area),采用三通道贴图的物件=dict(area_hits),
           有面材质槽=slot_hits,其中物体覆盖槽=override_hits,无面引用的槽未列出=no_poly,含链接副本有效面=face_hits,
           材质种数=len(mats),出现物件覆盖的材质种数=len(overrides),纹理组=len(roles),附中文检索名=sum(bool(m['alias']) for m in mats),绑定样式数=len(bindings),
           含网格的定位点=sum(i in touched for i in range(outside)))
print('Index checks',stats,flush=True)
payload=dict(groups=groups,mesh=blocks,binding=bindings,obj=objs,mats=mats,roles=roles,stats=stats)
doc=(src/'binding_template.html').read_text('utf8')
assert doc.count('__DC_BINDINGS__')==1
doc=doc.replace('__DC_BINDINGS__',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
dest=root/'材质与构件.html'
tmp=dest.with_suffix('.tmp')
tmp.write_text(doc,'utf8')
tmp.replace(dest)
(root/'资料'/'构件绑定核验.json').write_text(json.dumps(dict(工程=report['文件'],工程SHA256=report['SHA256'],索引SHA256=hash_file(dest),
    说明='只统计材质槽中有面使用的绑定。每个网格物件计一次。链接的相同网格会分别统计，按物体覆盖优先读取。分区沿父级向上找定位点，校外包括展示台。',检查=stats),ensure_ascii=False,indent=2),'utf8')
print('Written',dest,dest.stat().st_size,flush=True)
