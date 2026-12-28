"""Shared, independently selectable condensers and other exterior service parts."""
from dc import *
from faculty_facade import Wall, WIRE, SEAL, PVC

def _fan(g,x,y,z):
    """Recessed scroll, swept fan blades, circular flange and fine grille."""
    g.rod('glass3',(x,y+.006,z),(x,y-.013,z),.263,32)
    g.rod('vent',(x,y-.012,z),(x,y-.019,z),.242,28)
    # 3 closed fan-blade profiles in local x/z, clear of the external cage.
    profile=[(.037,-.026),(.153,-.048),(.218,-.009),(.229,.027),
             (.193,.093),(.129,.122),(.101,.061),(.04,.032)]
    for i in range(3):
        a=tau*i/3
        xz=[(x+u*cos(a)-v*sin(a),z+u*sin(a)+v*cos(a)) for u,v in profile]
        g.mesh('steel',[(u,y+t,v) for t in (-.025,-.020) for u,v in xz],
               [tuple(range(8)),tuple(reversed(range(8,16)))]+[(j,j+8,8+(j+1)%8,(j+1)%8) for j in range(8)])
    g.rod('metal',(x,y-.017,z),(x,y-.034,z),.053,12)
    for radius,width,depth in ((.266,.015,.032),(.139,.006,.006)):
        inner=radius-width; count=32
        verts=[(x+r*cos(tau*i/count),y+t,z+r*sin(tau*i/count))
               for r,t in ((radius,-.04),(inner,-.04),(inner,-.04+depth),(radius,-.04+depth))
               for i in range(count)]
        faces=[]
        for i in range(count):
            j=(i+1)%count
            for m in range(4):
                n=(m+1)%4
                faces.append((m*count+i,m*count+j,n*count+j,n*count+i))
        g.mesh(WIRE,verts,faces)
    for i in range(-7,8):
        h=i*.033
        g.box(WIRE,x,y-.044,z+h,2*sqrt(.259**2-h*h),.009,.007)
    for d in (-.15,0,.15):
        g.box('trim',x+d,y-.038,z,.008,.009,2*sqrt(.257**2-d*d))

def _condenser(g,twin):
    # All these units rest on projecting sills. The short galvanised brackets
    # bolt into the wall AND the top of the sill, clear of the ventilation grille.
    h=1.226 if twin else .643
    w=Wall(g,0,0)
    for i in (-1,1):
        t=i*.316
        g.box('metal',t,-.014,.062,.053,.048,.136)
        g.box('trim',t,-.261,.011,.063,.489,.042)
        g.rod('metal',(t,-.025,.077),(t,-.089,.025),.012,6)
        g.box('trim',t,-.017,.067,.081,.025,.144)
        g.rod('steel',(t,.115,.105),(t,-.056,.105),.011,6)
        g.rod('metal',(t,-.036,.105),(t,-.045,.105),.021,8)
        g.rod('steel',(t,-.044,.105),(t,-.064,.105),.015,6)
        g.cyl('steel',t,-.301,-.012,.01,.105,8)
        g.cyl('metal',t,-.301,.032,.021,.007,10)
        g.cyl('steel',t,-.301,.039,.016,.009,6)
        for v in (-.422,-.157):
            g.box(SEAL,t,v,.044,.073,.057,.026)
    g.base('casing',0,-.289,.053,.94,.385,h-.012)
    g.base('trim',0,-.289,.043,.955,.391,.036)
    g.base('alum',0,-.289,h+.037,.957,.401,.023)
    for j in range(2 if twin else 1):
        _fan(g,-.105,-.4815,.372+j*.582)
    g.box('drip',.216,-.482,.055+h/2,.007,.009,h-.017)
    g.box('trim',.343,-.489,h-.075,.184,.017,.077)
    g.box('wg_blue',.343,-.502,h-.075,.158,.016,.048)
    g.box('ivory',.341,-.512,h-.075,.101,.006,.015)
    for j in range(6):
        g.box('drip',.346,-.487,.165+.025*j,.131,.016,.007)
    g.box('vent',-.472,-.271,.066+h/2,.012,.275,h-.135)
    for j in range(6):
        g.box('casing',-.485,-.384+.045*j,.066+h/2,.017,.019,h-.115)
    g.box('casing',.488,-.191,.232,.058,.134,.214)
    for k in (-1,1):
        w.rod('bronze',(.511,-.185,.246+k*.043),(.538,-.185,.246+k*.043),.018,8)
    # Foam-sleeved refrigerant pair and outgoing drain, bent at the wall sleeves.
    w.wire(PVC,[(.534,-.185,.289),(.573,-.185,.289),(.616,-.182,.327),
                (.626,-.165,.429),(.622,-.104,.513),(.614,.049,.526)],.027,8)
    w.wire('trim',[(.531,-.185,.203),(.581,-.176,.196),(.606,-.135,.174),(.607,.045,.16)],.013,7)
    w.rod('cap',(.614,-.029,.526),(.614,.037,.526),.049,10)

class Plant:
    """One linked mesh for each housing. Keep the original building as parent."""
    def __init__(self,col,title):
        self.col=collection(title+' · 外机与角钢托架',col)
        self.title=title
        self.count=0

    def place(self,w,u,v,z,twin=False):
        key=('faculty.outdoor.unit',bool(twin))
        self.count+=1
        name=self.title+' · '+('双扇' if twin else '单扇')+'外机 %02d'%self.count
        if key not in TEMPLATES:
            g=Geo(); _condenser(g,twin)
            obj=g.finish(name,self.col)
            TEMPLATES[key]=obj.data
        else:
            obj=bpy.data.objects.new(name,TEMPLATES[key])
            self.col.objects.link(obj)
        obj.location=w.p(u,v,z)
        obj.rotation_euler.z=w.a
        return obj

def roof_spigot(g,x,y,z,depth=.48):
    """Vent stack where the roof edge has a small, regularly spaced protrusion."""
    g.base('cap',x,y,z,.365,.365,.122)
    g.base('roofedge',x,y,z+.118,.278,.278,.036)
    g.cyl(PVC,x,y,z+.111+depth/2,.084,depth,12)
    g.cyl('trim',x,y,z+.11+depth,.101,.044,12)
    g.cyl('vent',x,y,z+.169+depth,.077,.081,12)
    g.cyl('cap',x,y,z+.222+depth,.131,.034,12,.102)
