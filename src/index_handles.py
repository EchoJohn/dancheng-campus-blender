"""Read only the positioning empties from a completed file. Export a small local model index."""
from pathlib import Path
import bpy,json,sys
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
src=Path(__file__).resolve().parent
folder=Path(argv[0]).resolve() if argv else src.parent
path=next(folder.glob('*.blend'))
with bpy.data.libraries.load(str(path),link=False) as (db,out):
    out.objects=[k for k in db.objects if k.startswith('定位 · ')]
def at(o):
    m=o.matrix_basis.copy()
    while o.parent:
        m=o.parent.matrix_basis@o.matrix_parent_inverse@m
        o=o.parent
    return m.translation
result=[]
for o in out.objects:
    assert o.type=='EMPTY'
    key=o.name.removeprefix('定位 · ')
    branch='一中' if key.startswith('一中 · ') else '校园路' if key=='校园路' else '一高'
    vec=at(o)
    if '图面原坐标_m' in o:assert (vec-Vector(o['图面原坐标_m'])).length<.00015
    control=next((k for k in ('外墙与屋面旧化增减','场地磨损增减') if k in o),'')
    r={'name':o.name,'area':branch,'xyz':[round(float(t),4) for t in vec],'parent':o.parent.name if o.parent else ''}
    if control:r.update(control=control,value=round(o[control],4),parts=int(o['可调表面物件数']))
    result.append(r)
result.sort(key=lambda r:({'一高':0,'校园路':1,'一中':2}[r['area']],bool(r['parent']),abs(r['xyz'][1]),r['xyz'][0],r['name']))
assert len(result)==171 and sum(1 for r in result if 'control' in r)==28
assert all(-148.5<=r['xyz'][0]<=139.5 and -395<=r['xyz'][1]<=505 for r in result)
assert sum(r.get('parts',0) for r in result)==1079
print('Index',len(result),sum(r.get('parts',0) for r in result),'mesh data loaded',len(bpy.data.meshes))
(folder/'资料'/'定位点索引.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
