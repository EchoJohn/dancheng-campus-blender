"""Editable repeatable metric UV mapping. Work once per original mesh, leaving linked copies shared."""
from dc import *
from collections import defaultdict

def _read(seq,key,size=1,dtype=np.int32):
    a=np.empty(len(seq)*size,dtype)
    seq.foreach_get(key,a)
    return a.reshape(-1,size) if size>1 else a

def _points(me,key,p):
    a=me.attributes.get(key) or me.attributes.new(key,'FLOAT_VECTOR','POINT')
    a.data.foreach_set('vector',np.ascontiguousarray(p,dtype=np.float32).ravel())

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-15)

def _panes(me,points,vi,face,lens,slots,seed):
    # Restrict union-find to glass polygon edges. The rest of a facade is never part of a curtain.
    mask=slots[face]
    lids=np.repeat(mask,lens)
    vi1=vi[lids]
    if not vi1.size:return 0
    lengths=lens[mask]
    starts=np.r_[0,lengths.cumsum()[:-1]]
    vi2=np.roll(vi1,-1)
    vi2[starts+lengths-1]=vi1[starts]
    ids=np.arange(len(points),dtype=np.int32)
    ids0=np.unique(vi1)
    while True:
        a=ids[vi1];b=ids[vi2]
        if np.array_equal(a,b):break
        np.minimum.at(ids,np.maximum(a,b),np.minimum(a,b))
        ids=ids[ids]
    _,index=np.unique(ids[ids0],return_inverse=True)
    num=int(index.max())+1
    # Longest horizontal edge of each island defines the local width direction, including bay windows.
    inverse=np.zeros(len(points),np.int32);inverse[ids0]=index
    groups=inverse[vi1]
    d=points[vi2]-points[vi1];d[:,2]=0
    width2=np.sum(d*d,axis=1)
    maxima=np.zeros(num,float);np.maximum.at(maxima,groups,width2)
    top=np.flatnonzero(width2==maxima[groups])
    chosen=np.full(num,len(vi1),np.int32)
    np.minimum.at(chosen,groups[top],top)
    u=unit(d[chosen]);u[maxima<1e-15]=[1,0,0]
    flip=u[np.arange(num),np.abs(u).argmax(1)]<0
    u[flip]*=-1
    p=points[ids0]
    local=np.stack((np.einsum('ij,ij->i',p,u[index]),p[:,2]),axis=1)
    mn=np.full((num,2),np.inf);mx=-mn.copy()
    np.minimum.at(mn,index,local);np.maximum.at(mx,index,local)
    # Skylights: use the other horizontal dimension if the whole sheet lies level.
    flat=(mx-mn)[:,1]<1e-5
    if flat.any():
        ind=flat[index]
        local[ind,1]=np.einsum('ij,ij->i',p[ind],np.cross([0,0,1],u[index[ind]]))
        mn[flat,1]=np.inf;mx[flat,1]=-np.inf
        np.minimum.at(mn,index,local);np.maximum.at(mx,index,local)
    attr=np.zeros_like(points)
    attr[ids0,:2]=(local-mn[index])/np.maximum(1e-8,(mx-mn)[index])
    cent=np.zeros((num,3));np.add.at(cent,index,p)
    cent/=np.bincount(index)[:,None]
    # Independent, deterministic seeds in the mesh rest frame. No dependence on animation time.
    attr[ids0,2]=np.remainder(np.sin(cent@np.array([17.231,9.417,73.119])+seed*.1381)*35341.173,1)[index]
    _points(me,'dc_glass',attr)
    me['独立玻璃块']=num
    return num

def _uv(me,p,vi,face,first,lens,normals,slots,origin):
    # U horizontal and V upright on facades, X/Y on paving. On sloping roofs the basis remains orthonormal.
    n=unit(normals)
    z=np.array((0.,0.,1.))
    u=np.cross(z,n)
    top=np.abs(n[:,2])>.985
    u[top]=np.array((1.,0.,0.))-n[top]*n[top,0:1]
    u=unit(u)
    wood=np.array([k in ('wood','benchwood','苑·iroko','苑·acacia','苑·oak','木作 · 栗色') or '防腐木' in k for k in slots])[face]
    if np.any(wood):
        nxt=np.roll(vi,-1);nxt[first+lens-1]=vi[first]
        d=p[nxt]-p[vi]
        le=np.einsum('ij,ij->i',d,d)
        long=np.maximum.reduceat(le,first)
        sel=np.minimum.reduceat(np.where(le==np.repeat(long,lens),np.arange(len(vi)),len(vi)),first)
        u[wood]=unit(np.cross(n[wood],np.cross(d[sel[wood]],n[wood])))
    v=np.cross(n,u)
    face_ids=np.repeat(np.arange(len(face),dtype=np.int32),lens)
    uv=np.empty((len(vi),2),np.float64)
    # Use local coordinates for small non-PBR lettering to retain sub-millimetre precision.
    wp=p+origin
    for i,b in enumerate((u,v)):
        uv[:,i]=np.einsum('ij,ij->i',wp[vi],b[face_ids])
    # Rebase delicate and distant polygon islands by whole metres to avoid float32 cancellation.
    # Visual mapping on broad architectural faces stays continuous across material boundaries.
    area=_read(me.polygons,'area',dtype=np.float32)
    tiny=(area<.0001)&(np.max(np.abs(uv[first]),axis=1)>8.)
    if tiny.any():
        d=np.floor(uv[first]);d[~tiny]=0
        uv-=d[face_ids]
    # Non-planar quads and near-collinear glyph caps: preserve area even where a float normal was ill-conditioned.
    xy=uv-uv[first][face_ids];other=np.roll(xy,-1,axis=0)
    ar=np.abs(np.add.reduceat(xy[:,0]*other[:,1]-xy[:,1]*other[:,0],first))*.5
    delta=np.abs(ar-area)>np.maximum(1.e-15,.004*area)
    if np.any(delta):
        ids=np.flatnonzero(delta)
        for j in ids:
            sl=slice(first[j],first[j]+lens[j]);coords=p[vi[sl]]
            a=coords-coords[0]
            w=np.sum(np.cross(a,np.roll(a,-1,axis=0)),axis=0)
            w/=max(np.linalg.norm(w),1.e-30)
            b=a[np.argmax(np.linalg.norm(a,axis=1))]
            vb=np.cross(w,b);vb/=max(np.linalg.norm(vb),1.e-30)
            local=np.stack([a@np.cross(vb,w),a@vb],axis=1)
            other=np.roll(local,-1,axis=0)
            size=.5*abs(np.sum(local[:,0]*other[:,1]-local[:,1]*other[:,0]))
            if size>1.e-22:uv[sl]=local*math.sqrt(float(area[j])/size)
    layer=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap',do_init=False)
    layer.data.foreach_set('uv',np.ascontiguousarray(uv,dtype=np.float32).ravel())
    layer.active=True
    layer.active_render=True
    me['UV基准']='UVMap · 1格 = 1原型米，按面朝向展开，允许平铺重叠'

def lock_coordinates():
    # Geometry.Position is world space. Fixed POINT positions follow the building, unlike sampled world coordinates.
    attrs={}
    for m in bpy.data.materials:
        nt=m.node_tree
        if not nt:continue
        plugs=[l.to_socket for n in nt.nodes if n.type=='NEW_GEOMETRY' for l in n.outputs['Position'].links]
        if plugs:
            a=node(nt,'ShaderNodeAttribute',-1510,440,attribute_name='dc_rest')
            a.label='建造坐标 · 随网格固定'
            for target in plugs:nt.links.new(a.outputs['Vector'],target)
        attrs[m]=[n.attribute_name for n in nt.nodes if n.type=='ATTRIBUTE' and n.attribute_type=='GEOMETRY']
    return attrs

def finish():
    bpy.context.view_layer.update()
    attrs=lock_coordinates()
    refs=defaultdict(list)
    for o in bpy.data.objects:
        if o.type=='MESH':refs[o.data].append(o)
    panes=rest=glazed=nloops=0
    for me,obs in sorted(refs.items(),key=lambda x:x[0].name):
        if not me.polygons:raise ValueError('空网格 '+me.name)
        owner=min(obs,key=lambda ob:ob.name)
        w=owner.matrix_basis.copy()
        while owner.parent:
            w=owner.parent.matrix_basis@owner.matrix_parent_inverse@w
            owner=owner.parent
        at=np.array(w.translation[:],dtype=np.float64)
        # Linked assets have a single local definition. An origin in the campus frame preserves
        # the continuity of separate fixed paving pieces, including those below the street.
        origin=at if len(obs)==1 else np.zeros(3)
        p=_read(me.vertices,'co',3,np.float32).astype(float)
        vi=_read(me.loops,'vertex_index')
        first=_read(me.polygons,'loop_start')
        lens=_read(me.polygons,'loop_total')
        face=_read(me.polygons,'material_index')
        norms=_read(me.polygons,'normal',3,np.float32).astype(float)
        mats=list(me.materials)
        keys=[m.get('材质索引',m.name) for m in mats]
        if not any(m.get('PBR') or 'dc_rest' in attrs.get(m,[]) for m in mats):origin=np.zeros(3)
        _uv(me,p,vi,face,first,lens,norms,keys,origin)
        nloops+=len(vi)
        if any('dc_rest' in attrs.get(m,[]) for m in mats):
            _points(me,'dc_rest',p+origin);rest+=1
        slots=np.array(['dc_glass' in attrs.get(m,[]) for m in mats])
        if slots.any():
            seed=sum((i+1)*ord(c) for i,c in enumerate(me.name))%65521
            panes+=_panes(me,p+origin,vi,face,lens,slots,seed);glazed+=1
        me.update()
    print('UV meshes',len(refs),'corners',nloops,'rest',rest,'glass meshes',glazed,'independent panels',panes,flush=True)
