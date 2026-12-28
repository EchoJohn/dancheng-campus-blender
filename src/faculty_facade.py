"""Joinery specific to the academic blocks. Wall coordinates are in metres.

The gate and neighbourhood continue to use the lighter construction.Wall.
No changes to the shared random stream. Subassemblies use stable site addresses.
"""
from construction import Wall as _Wall, finishes as _common, flatroof as _roof
from dc import *
import random

SEAL='窗扇 · 胶条'
FLASH='屋顶 · 泛水铝板'
PVC='机电 · 象牙白套管'
WIRE='外机 · 护网'
DOME='屋顶 · 天窗玻璃'

def finishes():
    _common()
    mat(SEAL,'303B40',.63,.015)
    mat(FLASH,'AFB3B1',.38,.65)
    mat(PVC,'D0CBC0',.49,0,.07)
    mat(WIRE,'B6B9AE',.52,.24)
    glass=mat(DOME,'304956',.163,.17)
    bsdf(glass).inputs['Coat Weight'].default_value=.42
    bsdf(glass).inputs['Coat Roughness'].default_value=.102

def _seed(x,y,z):
    return random.Random(round(x*173)*759031+round(y*127)*37127+round(z*457)*199)

def _sweep(w,m,u,v,z,width,profile):
    """A weathered sill, coping or return extrusion. Section is +v, +z."""
    area=sum(a*d-c*b for (a,b),(c,d) in zip(profile,profile[1:]+profile[:1]))
    if area<0: profile=list(reversed(profile))
    n=len(profile)
    points=[w.p(side+u,v+y,z+h) for side in (-width/2,width/2) for y,h in profile]
    faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    faces.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
    w.g.mesh(m,points,faces)

def _tube(w,m,pts,r,n=8):
    """Mitred line with one shell and two end caps. No exposed JOINT discs."""
    vertices=[]; faces=[]; last=None
    p=[Vector(w.p(*pt)) for pt in pts]
    directions=[(q-a).normalized() for a,q in zip(p,p[1:])]
    for i,point in enumerate(p):
        a=directions[max(0,i-1)]; b=directions[min(i,len(directions)-1)]
        normal=(a+b).normalized()
        if last is None: axis=normal.orthogonal().normalized()
        else: axis=(last-normal*last.dot(normal)).normalized()
        other=normal.cross(axis)
        last=axis; miter=(b-a).normalized()
        expand=1/max(.41,a.dot(normal))-1
        for j in range(n):
            vec=axis*cos(tau*j/n)+other*sin(tau*j/n)
            vertices.append(tuple(point+r*(vec+expand*vec.dot(miter)*miter)))
            if i:
                k=(i-1)*n+j; l=(i-1)*n+(j+1)%n
                faces.append((k,l,l+n,k+n))
    start=len(w.g.f)
    w.g.mesh(m,vertices,faces+[tuple(reversed(range(n))),tuple(range(len(vertices)-n,len(vertices)))])
    w.g.sm.extend(range(start,start+len(faces)))

class Wall(_Wall):
    def _rng(self,u,v,z):
        return _seed(*self.p(u,v,z))

    def infill(self,m,u,v,z,w,h,holes,t=.25):
        """A vertical wall with real square returns. Holes are u,z,width,height."""
        left=u-w*.5; right=u+w*.5
        limits={z,z+h}
        for x,y,a,b in holes:
            if x-a/2<left-.00001 or x+a/2>right+.00001 or y<z-.00001 or y+b>z+h+.00001:
                raise ValueError(('Opening outside wall',u,v,z,w,h,(x,y,a,b)))
            limits.update([y,y+b])
        limits=sorted(limits)
        for bottom,top in zip(limits,limits[1:]):
            if top-bottom<.0001:continue
            intervals=sorted((x-a/2,x+a/2) for x,y,a,b in holes if y<(bottom+top)/2<y+b)
            u0=left
            for u1,edge in intervals+[(right,right)]:
                if u1-u0>.0001:
                    self.base(m,(u1+u0)/2,v+t/2,bottom,u1-u0,t,top-bottom)
                u0=edge

    def reveal(self,m,u,v,z,w,h,depth=.115):
        # Return liners and shadow bead in a 110 to 145 mm recessed opening.
        for a in (-1,1):
            self.box(m,u+a*(w*.5-.016),v+depth*.5,z,.032,depth,h)
        self.box(m,u,v+depth*.5,z+h*.5-.016,w-.064,depth,.032)

    def sill(self,u,v,z,w):
        _sweep(self,'cap',u,v,z,w+.082,
               [(-.23,-.049),(-.205,-.049),(-.205,-.038),(-.193,-.038),
                (-.193,-.049),(.092,-.049),(.092,.016),(-.23,-.005)])

    def awning(self,u,v,z,w,h,drop=.211,frame='alum',gl='wg_cloud'):
        # z is the top hinge. Sash members, glass and side stays share this pivot.
        angle=math.asin(min(.60,drop/h))
        c=cos(angle);s=sin(angle)
        def block(m,du,y,t,width,depth,height):
            pts=[]
            for k in (-1,1):
                for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
                    v0=y+j*depth/2; z0=-t+k*height/2
                    pts.append(self.p(u+du+i*width/2,v+c*v0+s*z0,z+c*z0-s*v0))
            self.g.mesh(m,pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        rail=min(.039,w*.114)
        block(gl,0,0,h/2,w-rail*1.85,.017,h-rail*1.85)
        for side in (-1,1):
            a=side*(w-rail)/2
            block(frame,a,0,h/2,rail,.049,h)
            block(frame,0,0,h/2+side*(h-rail)/2,w-rail*2,.049,rail)
            self.rod('metal',(u+a,v+.059,z-.79*h),(u+a,v-s*h*.608,z-c*h*.608),.009,6)

    def panes(self,u,v,z,w,h,n=4,transom=.31,frame='alum',gl=None,apron=True,
              openable=True,low=0,rows=0,slider=True):
        """Actual angle frames. Glass is divided by stepped jambs and meeting stiles.
        v is the aperture datum, safely inside the wall. low fixes the lower fanlight.
        """
        rng=self._rng(u,v,z)
        side=min(.062,.095*w,.09*h)
        rail=min(.058,.09*h)
        top=z+h/2; base=z-h/2
        hh=h-rail*2
        total=w-2*side
        pitch=total/n
        baseglass=gl or rng.choice(['wg_blue','wg_petrol','glass','wg_blue','wg_shadow','wg_curtain','wg_petrol','glass','wg_blue','wg_cloud','wg_petrol'])
        # An EPDM gasket sits behind the frame and is visible at the edge of each light.
        # The glass seats into a continuous backing gasket on both sliding tracks.
        self.box(SEAL,u,v+.038,z,w-.006,.068,h-.006)
        for i in (-1,1):
            self.box(frame,u+i*(w-side)*.5,v-.024,z,side,.092,h)
            self.box(frame,u,v-.026,z+i*(h-rail)*.5,total,.096,rail)
        cuts=[base+rail,top-rail]
        if rows>1:
            cuts.extend(base+rail+hh*i/rows for i in range(1,rows))
        else:
            if transom:cuts.append(top-h*transom)
            if low:cuts.append(base+h*low)
        cuts=sorted(cuts)
        bars=[0]+[.064 if j%2==0 and n>2 else .044 for j in range(1,n)]+[0]
        for j in range(1,n):
            self.box(frame,u-total/2+j*pitch,v-.026,z,bars[j],.082,hh)
        for ht in cuts[1:-1]:
            self.box(frame,u,v-.036,ht,total,.084,.051)
        midrow=1 if low else 0
        vary=(gl is None and n>1 and openable and h>1.1)
        dark=rng.randrange(n) if vary and rng.random()<.44 else -1
        vent=rng.randrange(n) if vary and transom and rng.random()<.093 else -1
        opening=rng.choice((0,n-1)) if vary and slider and rng.random()<.189 else -1
        for i in range(n):
            x=u-total/2+pitch*(i+.5)+(bars[i]-bars[i+1])*.25
            wide=pitch-(bars[i]+bars[i+1])/2
            for k,(a,b) in enumerate(zip(cuts,cuts[1:])):
                if k:a+=.0255
                if k<len(cuts)-2:b-=.0255
                if b-a<.045 or wide<.055:raise ValueError(('Small pane',u,v,z,w,h,n,k))
                # Alternating tracks set the sliding leaves eleven millimetres apart.
                pane_v=v+.009-(.011 if k==midrow and i%2 else 0.)
                light=baseglass
                if k==midrow and i==dark: light=rng.choice(('wg_curtain','wg_pale','wg_shadow','glass3'))
                if k==midrow and i==opening and wide>.40:
                    direction=1 if i==0 else -1
                    travel=direction*wide*rng.uniform(.22,.64)
                    self.box('glass3',x,v+.011,(a+b)/2,wide+.004,.016,b-a+.004)
                    self.box(light,x+travel,v-.101,(a+b)/2,wide-.061,.021,b-a-.07)
                    for j in (-1,1):
                        self.box(frame,x+travel+j*(wide-.043)/2,v-.103,(a+b)/2,.036,.044,b-a-.019)
                        self.box(frame,x+travel,v-.103,(a+b+j*(b-a-.052))/2,wide-.077,.044,.036)
                    grip=x+travel-direction*(wide-.043)/2
                    self.box('trim',grip,v-.131,(a+b)/2,.019,.017,.142)
                elif i==vent and k==len(cuts)-2 and b-a>.29:
                    self.box('glass3',x,v+.01,(a+b)/2,wide+.004,.022,b-a+.004)
                    self.awning(x,v-.058,b+.008,wide+.021,b-a+.012,rng.uniform(.15,.26),frame,light)
                else:
                    self.box(light,x,pane_v,(a+b)/2,wide+.004,.024,b-a+.004)
            if i%2==1 and slider and hh>.85:
                # The second meeting stile steps forward on its own channel.
                self.box(frame,x-wide/2-.009,v-.074,(cuts[midrow]+cuts[midrow+1])/2,.035,.057,cuts[midrow+1]-cuts[midrow]-.039)
        if apron:
            self.sill(u,v,base,w)
            self.box('drip',u,v-.043,top+.006,w+.047,.169,.023)

    def bay(self,m,u,v,z,w,h,ww,hh,sill=.93,n=4,transom=.31,gl=None,offset=0,
            low=0,rows=0,slider=True,recess=.135,thick=.27,openable=True):
        self.infill(m,u,v,z,w,h,[(u+offset,z+sill,ww,hh)],thick)
        self.panes(u+offset,v+recess,z+sill+hh*.5,ww,hh,n,transom,gl=gl,
                   low=low,rows=rows,slider=slider,openable=openable)

    def narrow_glass(self,u,v,z,w,h,cols=1,rows=16,light=False,frame='alum',
                     tilts=(),halves=(),flip=1,seamless=False):
        # L-shaped curtain walls. Larger mid-floor vents belong to the related pane
        # and replace it, so projecting leaves can be seen edge-on.
        rng=self._rng(u,v,z)
        unit=w/cols; rise=h/rows
        m='wg_green' if light else 'wg_teal'
        self.base('steel',u,v+.067,z,w,.122,h)
        for j in range(rows):
            tone=m if rng.random()<.72 else ('wg_glint' if light else 'teal')
            for i in range(cols):
                x=u+(i-(cols-1)*.5)*unit; bot=z+j*rise
                movable=(j,i) in tilts or (i==0 and j in tilts)
                if j in halves and cols==1:
                    self.base(tone,x-flip*unit*.25,v-.013,bot+.014,unit*.5-.015,.03,rise-.028)
                    self.base('glass3',x+flip*unit*.25,v-.01,bot+.014,unit*.5-.015,.03,rise-.028)
                    self.base(frame,x,v-.047,bot,.041,.071,rise)
                    self.base(tone,x-flip*unit*.058,v-.095,bot+.043,unit*.47,.022,rise-.086)
                    for t in (-1,1):
                        self.base(frame,x-flip*unit*.058+t*unit*.235,v-.102,bot+.021,.034,.041,rise-.043)
                        self.box(frame,x-flip*unit*.058,v-.102,bot+rise/2+t*(rise/2-.033),unit*.448,.045,.039)
                elif movable:
                    height=min(.615,rise*.49) if seamless else rise
                    if height<rise:
                        self.base(tone,x,v-.015,bot+.009,unit-.018,.027,rise-height-.013)
                    self.base('glass3',x,v-.015,bot+rise-height+.011,unit-.018,.027,height-.022)
                    self.awning(x,v-.065,bot+rise-.012,unit-.014,height-.018,
                                min(.331,max(.17,height*.343)),frame,tone)
                else:self.base(tone,x,v-.011,bot+.01,unit-.02,.03,rise-.02)
            if not seamless or j==0:
                self.box(frame,u,v-.038,z+j*rise,w,.07,.046)
        self.box(frame,u,v-.037,z+h,w,.067,.045)
        for i in range(cols+1):
            if seamless and i not in (0,cols):continue
            self.base(frame,u-w*.5+i*unit,v-.043,z,.052,.074,h)

    def seam(self,u,v,z,w):
        for i in (-1,1):
            self.box('seam',u,v-.005,z+i*.193,w,.018,.023)

    def pipe(self,u,v,z,h,depth=.225,spacing=3.9):
        # Downpipe with rodding eye, sockets, offsets, straps and wall shoes.
        title=PVC
        _tube(self,title,[(u,v-.24,z+.139),(u,v-.172,z+.139),(u,v-.025,z+.26),
              (u,v,z+.32),(u,v,z+h-.192),(u,v+.032,z+h-.113),
              (u,v+.137,z+h-.036),(u,v+depth+.042,z+h-.036)],.059,12)
        self.rod('trim',(u,v-.25,z+.139),(u,v-.228,z+.139),.067,10)
        self.rod('vent',(u,v-.252,z+.139),(u,v-.246,z+.139),.052,10)
        self.rod(title,(u,v,z+.68),(u,v-.079,z+.68),.052,10)
        self.rod('cap',(u,v-.079,z+.68),(u,v-.106,z+.68),.061,10)
        self.box('trim',u,v-.112,z+.68,.046,.017,.024)
        for i in range(math.ceil(h/spacing)):
            level=z+.846+i*spacing
            if level>z+h-.3: break
            self.rod(title,(u,v,level-.029),(u,v,level+.066),.071,10)
            for delta in (.104,spacing*.55):
                p=level+delta
                if p>z+h-.26:continue
                self.rod('trim',(u,v,p-.016),(u,v,p+.016),.067,10)
                self.box('metal',u,v+.5*depth,p,.028,depth,.037)
                self.box('trim',u,v+depth-.011,p,.128,.026,.112)

    def wire(self,m,points,r=.014,n=7):
        _tube(self,m,points,r,n)

    def roof_fence(self,u,v,z,w):
        # Two continuous upper rails and regular balusters with anchored posts.
        self.railing(u,v,z,w,.996,'steel',.154)
        self.box('steel',u,v,z+.83,w,.039,.039)
        count=max(1,round(w/.154))
        for i in range(0,count+1,8):
            self.box('metal',u-w*.5+i*w/count,v,z+.023,.107,.115,.052)
        if count%8:
            self.base('steel',u+w*.5,v,z,.044,.049,.998)

def flatroof(g,x,y,z,w,d,par=.82,m='roof',edge='wall',seams=True):
    """Flat roof with a built-up parapet, edge flashings and joint covers."""
    _roof(g,x,y,z,w,d,par,m,edge,False)
    if seams:
        # Roll membrane edges and a pair of perimeter drains. Spacing reflects the
        # near-orthographic reference, not a repeat of oversized black grooves.
        count=max(1,round(w/3.18))
        for i in range(1,count):
            px=x-w/2+i*w/count
            g.box('seam',px,y,z+.047,.026,d-.51,.007)
        for s in (-1,1):
            g.base('drip',x,y+s*(d*.5-.432),z+.042,w-.46,.148,.018)
    if par>=.29:
        for side in (-1,1):
            for wall,span in ((Wall(g,x,y+side*d/2,pi if side>0 else 0),w),
                              (Wall(g,x+side*w/2,y,side*pi/2),d)):
                _sweep(wall,FLASH,0,.206,z,span-.427,
                       [(-.02,.036),(.19,.036),(.19,.055),(.061,.055),(.014,.103),(.014,.201),(-.02,.201)])
                wall.box('drip',0,-.032,z+par-.016,span+.005,.035,.039)
                # Step the folded covers over the cap instead of coplanar decals.
                n=max(1,round(span/2.28))
                for i in range(1,n):
                    wall.box('roofedge',span*(i/n-.5),.098,z+par+.076,.023,.303,.008)

def tie_letters(w,ob,u,v,z,wall_v,depth,r=.017):
    """Give each separate cast stroke a real mounting pin into the return wall."""
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    for vv in bm.verts: vv.tag=False
    for vv in bm.verts:
        if vv.tag:continue
        stack=[vv]; vv.tag=True; faces=set()
        while stack:
            vertex=stack.pop()
            for f in vertex.link_faces:
                if f.normal.z<-.87:faces.add(f)
            for e in vertex.link_edges:
                other=e.other_vert(vertex)
                if not other.tag:other.tag=True; stack.append(other)
        if not faces:continue
        c=max(faces,key=lambda t:(t.calc_area(),-t.index)).calc_center_median()
        a=u+c.x; h=z+c.y
        w.rod('bronze',(a,v+depth/2-.012,h),(a,wall_v+.034,h),r,7)
    bm.free()
