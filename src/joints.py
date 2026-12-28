"""Millimetre stand-offs for overlapping finish pieces on long architectural elevations."""
from dc import RECTANGLES
import bpy,numpy as np
from collections import defaultdict

def detail(objects):
    # Only independent, axis-aligned rectangular pieces from the building generator.
    # Curves, lettering, sloped surfaces, linked instances and reference dimensions stay fixed.
    source=[];all_v=[]
    for ob in objects:
        if ob.type!='MESH' or ob.data.users!=1:continue
        starts=RECTANGLES.get(ob.data.name,[])
        if not starts or max(starts)+8>len(ob.data.vertices):continue
        if sum(abs(x) for x in ob.rotation_euler)>.00001:continue
        me=ob.data
        raw=np.empty(len(me.vertices)*3,dtype=np.float32)
        me.vertices.foreach_get('co',raw);raw.shape=(-1,3)
        idx=np.array(starts)[:,None]+np.arange(8,dtype=int)[None,:]
        pos=raw[idx].astype(np.float64)+tuple(ob.location)
        all_v.append(pos);source.append((me,raw,idx,np.asarray(ob.location),len(starts)))
    if not all_v:return 0
    orig=np.concatenate(all_v,axis=0);low=orig.min(axis=1);high=orig.max(axis=1)
    valid=(high-low).min(axis=1)>.0025
    if not valid.all():raise ValueError('Inconsistent panel cache')
    which=orig>(low+high)[:,None,:]*.5
    before=np.stack([low.copy(),high.copy()])
    # Fit the wider parts first and project crossing trims 1.24 mm beyond the backing.
    # Opposing faces in contact are retained, as are adjacent pieces meeting at a butt joint.
    # A second pass accounts for thin edges which now meet after fitting the facing planes.
    for iteration in range(3):
        changed=0
        for a,b,c in ((0,1,2),(1,0,2),(2,0,1)):
            areas=(high[:,b]-low[:,b])*(high[:,c]-low[:,c])
            order=np.argsort(-areas,kind='stable')
            for sign,arr in ((-1,low),(1,high)):
                queue=defaultdict(list)
                for m in order:
                    i=int(m);p=float(arr[i,a])
                    x1,x2=float(low[i,b]),float(high[i,b]);y1,y2=float(low[i,c]),float(high[i,c])
                    key=round(p*1000)
                    for attempt in range(5):
                        blocked=False
                        for group in (key,key-1,key+1):
                            for q,l,r,d,u in queue.get(group,()):
                                if abs(p-q)>.00043:continue
                                if r-x1>.000055 and x2-l>.000055 and u-y1>.000055 and y2-d>.000055:
                                    blocked=True;break
                            if blocked:break
                        if not blocked:break
                        p+=sign*.00124
                        key=round(p*1000)
                    if attempt:
                        changed+=1
                        arr[i,a]=p
                    queue[key].append((p,x1,x2,y1,y2))
        if not changed:break
    adjusted=np.where(which,high[:,None,:],low[:,None,:])
    maximum=np.max(np.abs(before-np.stack([low,high])))
    if maximum>.008:raise ValueError(f'Excessive stand-off {maximum}')
    count=int((np.abs(adjusted-orig).max(axis=(1,2))>.00001).sum())
    j=0
    for me,raw,idx,origin,n in source:
        raw[idx]=adjusted[j:j+n]-origin
        me.vertices.foreach_set('co',raw.ravel());me.update()
        j+=n
    return count

def finish():
    changed=0
    for zone in bpy.context.scene.collection.children:
        if zone.name[:2] not in ('01','03','04'):continue
        for c in zone.children:changed+=detail(list(c.objects))
    print('Fitted panel joints',changed,flush=True)
    RECTANGLES.clear()
