"""Small, closed-profile meshes shared by the garden and courtyard modules."""
from dc import *


def _span(g,m,p,q,z,w,h):
    dx=q[0]-p[0];dy=q[1]-p[1]
    g.box(m,(p[0]+q[0])*.5,(p[1]+q[1])*.5,z,math.hypot(dx,dy),w,h,atan2(dy,dx))


def _yz(g,m,x0,x1,yz):
    """Extrude an arbitrary cross-section in YZ along X."""
    p=list(yz)
    if p[0]==p[-1]: p.pop()
    if sum(y*v-z*u for (y,z),(u,v) in zip(p,p[1:]+p[:1]))<0:p.reverse()
    n=len(p)
    f=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    f.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
    g.mesh(m,[(x,y,z) for x in (x0,x1) for y,z in p],f)


def _lathe(g,m,x,y,profile,n=32):
    # Ordered radius/height, from foot to lip.
    v=[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z) for r,z in profile for i in range(n)]
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    h=n*(len(profile)-1)
    g.sm.extend(range(len(g.f),len(g.f)+len(f)))
    g.mesh(m,v,f+[tuple(reversed(range(n))),tuple(h+i for i in range(n))])


def _tube(g,m,points,radii,n=7,loop=False):
    """Tapered tube, using a transported frame to avoid creases at bends."""
    path=[Vector(t) for t in points]
    last=len(path)-1
    verts=[];faces=[]
    for j,p0 in enumerate(path):
        tangent=(path[(j+1)%(last+1) if loop else min(last,j+1)]-path[(j-1)%(last+1) if loop else max(0,j-1)]).normalized()
        if j==0:
            up=Vector((0,0,1)) if abs(tangent.z)<.94 else Vector((0,1,0))
            side=tangent.cross(up).normalized()
        else:side=(side-side.dot(tangent)*tangent).normalized()
        other=tangent.cross(side)
        rw,rh=radii[j] if isinstance(radii[j],tuple) else (radii[j],radii[j])
        verts.extend(tuple(p0+side*(rw*cos(k*tau/n))+other*(rh*sin(k*tau/n))) for k in range(n))
        if loop or j<last:
            m0=j*n;m1=(j+1)%(last+1)*n
            faces.extend((m0+k,m0+(k+1)%n,m1+(k+1)%n,m1+k) for k in range(n))
    g.sm.extend(range(len(g.f),len(g.f)+len(faces)))
    if not loop:faces.extend([tuple(reversed(range(n))),tuple(last*n+k for k in range(n))])
    g.mesh(m,verts,faces)


def _blade(g,m,start,a,tilt,l,w,root=None):
    axis=Vector((cos(a)*cos(tilt),sin(a)*cos(tilt),sin(tilt)))
    side=Vector((-sin(a),cos(a),0))
    p=Vector(start)
    c=p+axis*(.414*l)
    n=axis.cross(side)*(.19*w)
    ring=(p if root is None else Vector(root),c-side*w*.52,p+axis*l,c+side*w*.52,c+n,c-n)
    g.mesh(m,[tuple(v) for v in ring],
           [(j,(j+1)%4,4) for j in range(4)]+[((j+1)%4,j,5) for j in range(4)])
