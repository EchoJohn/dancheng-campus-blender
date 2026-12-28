"""Shared API for the southern compound. Retain world-space construction coordinates."""
from dc import *
REFERENCES={}
SPECIAL={'glass','teal','ds_fog','metal','paint','brass','rubber','enamel','fabric','steel','terracotta'}
def bind(key,ref):
    """Inherit the specified surface treatment and texture scale without changing the base swatch."""
    if not isinstance(key,str):
        key=next(k for k,v in MATS.items() if v==key)
    if key==ref: return MATS[key]
    if key in REFERENCES:assert ref==REFERENCES[key],(key,ref,REFERENCES[key])
    REFERENCES[key]=ref
    MATS[key]['表面参考']=ref
    return MATS[key]

def group(parent,title,x,y,z=0.):
    """Return a new collection. A handle is installed after all instanced planting has been built."""
    return mark(collection('南 · '+title,parent),title,x,y,z)

def mark(col,title,x,y,z=0.):
    col['一中分组']=title
    col['一中原点']=[float(x),float(y),float(z)]
    return col

def extend(keys):
    return tuple(keys)+tuple(k for k,ref in REFERENCES.items() if ref in keys and ref not in SPECIAL)

def special_finishes():
    import finishes
    from glazing import upgrade_glass
    for k,f in REFERENCES.items():
        m=MATS[k]
        if f in ('glass','teal','ds_fog'):
            upgrade_glass(k,coated=f=='teal',dorm=f=='ds_fog',floor_h=3.6 if f=='ds_fog' else 3.9)
        elif f=='metal':finishes.micro(k,.004,.32,.00022,.14,.036)
        elif f=='steel':finishes.micro(k,.004,.417,.00022,.14,.036)
        elif f=='brass':finishes.micro(k,.0024,.218,.00013,.1,.026,.16)
        elif f=='paint':finishes.micro(k,.011,.689,.0018,.36,.175)
        elif f=='enamel':finishes.micro(k,.003,.309,.00021,.11,.038,.34)
        elif f=='rubber':finishes.micro(k,.004,.715,.00084,.31,.137)
        elif f=='fabric':finishes.micro(k,.0028,.54,.00041,.16,.062,.045)
        elif f=='terracotta':finishes.terracotta(k)
        else:
            if not any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes):
                raise ValueError('Unbound southern campus treatment '+str((k,f)))

def handles(root):
    """Register one handle per marked group, descending recursively through any child collections."""
    before={o:o.location.copy() for o in root.all_objects if o.type=='MESH'}
    used=set()
    def link(col,ctrl=None,offset=None):
        if '一中分组' in col:
            origin=Vector(col['一中原点'])
            name='定位 · 一中 · '+col['一中分组']
            if name in used:raise ValueError('Ambiguous group '+name)
            used.add(name)
            empty=bpy.data.objects.new(name,None)
            col.objects.link(empty)
            empty.empty_display_size=1.35 if ctrl else 4.
            empty.empty_display_type='PLAIN_AXES'
            empty.parent=ctrl
            empty.location=origin-(offset if offset is not None else Vector((0,0,0)))
            empty['图面原坐标_m']=list(origin)
            empty['编辑提示']='移动该定位点可带动整组物件。'
            ctrl=empty;offset=origin
        for ob in col.objects:
            if ob.type!='MESH':continue
            if ob.parent:raise RuntimeError('Unexpected previous parent '+ob.name)
            ob.parent=ctrl;ob.location=before[ob]-offset
        for child in col.children:link(child,ctrl,offset)
    link(root)
    bpy.context.view_layer.update()
    drift=max(((o.matrix_world.translation-p).length for o,p in before.items()),default=0.)
    print('South campus',len(used),'anchors',len(before),'objects. Drift',drift,flush=True)
    assert drift<.00012
