"""Open roof trellis. The centre is a continuous annular curb with a sealed dome."""
from dc import *
from faculty_facade import DOME, FLASH, SEAL

def annulus(g,m,y,profile,k=96,smooth=False):
    area=sum(x*v-u*z for (x,z),(u,v) in zip(profile,profile[1:]+profile[:1]))
    if area<0:profile=list(reversed(profile))
    n=len(profile)
    def ring(i,u):return i%k+(u%n)*k
    verts=[(r*cos(tau*i/k),y+r*sin(tau*i/k),z) for r,z in profile for i in range(k)]
    faces=[(ring(i,u),ring(i+1,u),ring(i+1,u+1),ring(i,u+1)) for i in range(k) for u in range(n)]
    g.mesh(m,verts,faces,smooth=smooth)

def _lantern(g,y):
    """Eight-metre circular lantern. Compound arcs calculated from rise and span."""
    annulus(g,'wall',y,[(3.844,27.711),(4.272,27.711),(4.272,28.318),(3.844,28.318)])
    annulus(g,'cap',y,[(3.799,28.304),(4.317,28.304),(4.317,28.393),(3.799,28.393)])
    annulus(g,FLASH,y,[(3.845,28.381),(4.209,28.381),(4.209,28.432),(4.083,28.432),
                         (4.073,28.503),(3.861,28.503)])
    annulus(g,SEAL,y,[(3.883,28.496),(4.023,28.496),(4.023,28.538),(3.883,28.538)])
    # Local geometry approximates the silhouette. The individual rib count is inferred.
    def ht(r):return 29.271-.04738*r*r
    def pt(r,t,h=0):return (r*cos(t),y+r*sin(t),ht(r)+h)
    radii=(3.976,3.51,2.98,2.48,1.946,1.415,.894,.422,.163)
    profile=[(r,ht(r)) for r in radii]+[(r,ht(r)-.031) for r in reversed(radii)]
    annulus(g,DOME,y,profile,smooth=True)
    for r in (1.946,2.98,3.976):
        z=ht(r)
        annulus(g,'trim',y,[(r-.019,z-.013),(r+.019,z-.016),(r+.019,z+.02),(r-.019,z+.023)])
    for k in range(24):
        a=tau*k/24
        ribs=radii[:-1]+(.188,)
        segs=list(zip(ribs,ribs[1:]))
        for r,R in segs:
            g.rod('metal',pt(r,a,.008),pt(R,a,.008),.024,7)
        g.cyl('steel',*pt(4.111,a,0)[:2],28.438,.028,.036,6)
        g.cyl('metal',*pt(4.111,a,0)[:2],28.463,.014,.021,6)
    g.cyl('trim',0,y,29.274,.229,.092,32,.189)
    g.cyl('cap',0,y,29.333,.174,.041,32,.126)

def _beam(g,col,axis,cy,dist,thick,depth,z,span):
    # Clear the circular centre of every beam and seat it on the annular curb.
    radius=4.064
    chord=0 if abs(dist)>=radius else sqrt(max(0.,radius**2-dist**2))
    bounds=[(-span*.5,-chord),(chord,span*.5)] if chord else [(-span*.5,span*.5)]
    for start,end in bounds:
        t=(end+start)/2
        if axis=='x':g.base(col,t,cy+dist,z,end-start,thick,depth)
        else:g.base(col,dist,cy+t,z,thick,end-start,depth)

def roof_openings(g,skylight,y0,y1,ax):
    center=(y0+y1)/2
    span=2*ax
    depth=y1-y0
    # Large bay lines, a narrow head fascia, then the grouped perpendicular slats.
    for axis,width,run in (('x',depth,span),('y',span,depth)):
        for i in range(-3,4):
            d=i*width/6
            _beam(g,'wall',axis,center,d,.39 if abs(i)!=3 else .463,.531,27.779,run+.321)
    for i in range(6):
        for j in range(6):
            cx=(i-2.5)*span/6
            cy=center+(j-2.5)*depth/6
            if (cx*cx+(cy-center)**2)**.5<4.08:continue
            if (i+j)%2 and j in (0,5):continue
            for k in (-1,0,1):
                if (i+j)%2:
                    g.box('ivory',cx,cy+.893*k,28.125,span/6-.383,.154,.298)
                else:
                    g.box('ivory',cx+.893*k,cy,28.125,.154,depth/6-.383,.298)
    for h in (y0,y1):
        g.box('cap',0,h,28.332,span+.502,.509,.061)
    _lantern(skylight,center)
