"""Shared façade parts. u runs to the viewer's right and v points into the wall."""
from dc import *
import random,math

def finishes():
    for k,c,r,metal in [
         ('wg_petrol','365461',.23,.32),('wg_cloud','667D84',.25,.24),('wg_blue','435C68',.17,.25),
         ('wg_shadow','1B2D35',.24,.25),('wg_curtain','65726E',.32,.2),('wg_pale','89918A',.26,.19),
         ('wg_green','306969',.21,.34),('wg_teal','245354',.2,.3),('wg_glint','53898B',.175,.3),
         ('drip','999894',.62,.08),('clearrail','B4BBB7',.29,.68),('porcelain','DCDAD2',.58,.12),
         ('door','989B93',.46,.18),('casing','DEE0D4',.53,.14),('vent','4A5351',.5,.32),
         ('brasschar','C19F5C',.27,.8),('roofedge','A9A8A4',.57,.14),('terra','B64A35',.69,.0),
         ('darkbid','392E2B',.44,.3),('bandblue','16618B',.5,.15),('linewhite','EDEEE9',.58,.0)]:
        mat(k,c,r,metal,.22 if k in ['terra','porcelain'] else 0)
rng=random.Random(9117)
glasses=['wg_blue','wg_petrol','glass','wg_blue','wg_shadow','wg_curtain','wg_petrol','glass','wg_blue','wg_cloud','wg_petrol']
class Wall:
    def __init__(self,g,x,y,a=0):
        self.g=g;self.x=x;self.y=y;self.a=a;self.c=cos(a);self.s=sin(a)
    def p(self,u,v,z):
        return (self.x+u*self.c-v*self.s,self.y+u*self.s+v*self.c,z)
    def box(self,m,u,v,z,w,d,h):
        self.g.box(m,*self.p(u,v,z),w,d,h,self.a)
    def base(self,m,u,v,z,w,d,h):
        self.g.base(m,*self.p(u,v,z),w,d,h,self.a)
    def rod(self,m,p,q,r,n=8):
        self.g.rod(m,self.p(*p),self.p(*q),r,n)
    def tag(self,col,body,u,v,z,w,h,m='brasschar',depth=.065,font='kai',name=None):
        return label(col,name or body,body,*self.p(u,v,z),w,h,m,self.a,depth,font)
    def seam(self,u,v,z,w):
        for h in (z-.18,z+.18):
            self.box('drip',u,v-.006,h,w,.018,.022)
    def panes(self,u,v,z,w,h,n=4,transom=.31,frame='alum',gl=None,apron=True,openable=True):
        # Recessed pane, perimeter extrusion and actual aluminium transoms.
        hbar=.061 if h>=1.2 else .038
        mat0=gl or rng.choice(glasses)
        self.box(mat0,u,v+.025,z,w-.074,.048,h-1.34*hbar)
        for a in (-1,1):
            self.box(frame,u+a*(w-.064)*.5,v-.026,z,.064,.10,h)
            self.box(frame,u,v-.025,z+a*(h-hbar)*.5,w-.129,.103,hbar)
        if transom:
            ht=z+h*(.5-transom)
            self.box(frame,u,v-.043,ht,w-.129,.084,.062)
        for j in range(1,n):
            self.box(frame,u-w/2+w*j/n,v-.033,z,.044 if j%2 or n<=2 else .076,.08,h-.05)
        if apron:
            self.box('cap',u,v-.085,z-h*.5-.022,w+.1,.29,.058)
            self.box('drip',u,v-.041,z+h*.5+.01,w+.044,.15,.03)
        if n>1 and transom and h>1.15 and openable and gl==None:
            if rng.random()<.48:
                i=rng.randrange(n)
                self.box(rng.choice(['glass3','wg_pale','wg_shadow','wg_curtain']),u+(i-(n-1)*.5)*w/n,v-.008,z-h*transom*.5,w/n-.067,.015,h*(1-transom)-.083)
            if rng.random()<.14:
                i=rng.randrange(n)
                t=u+(i-(n-1)*.5)*w/n
                self.box('glass3',t,v-.011,z+h*(1-transom)*.5,w/n-.063,.01,h*transom-.073)
                self.box('alum',t,v-.136,ht+.043,w/n-.029,.255,.038)
    def bay(self,m,u,v,z,w,h,ww,hh,sill=.93,n=4,transom=.31,gl=None,offset=0):
        # full opening in solid spandrel and jambs, v at the exposed face
        tt=.24
        if sill>0:self.base(m,u,v+tt/2,z,w,tt,sill)
        if h-hh-sill>.0001:self.base(m,u,v+tt/2,z+sill+hh,w,tt,h-hh-sill)
        for a in (-1,1):
            dw=(w-ww)*.5-a*offset
            if dw>1e-4:self.base(m,u+a*(w-dw)*.5,v+tt/2,z+sill,dw,tt,hh)
        self.panes(u+offset,v+.135,z+sill+hh*.5,ww,hh,n,transom,gl=gl)
    def door(self,u,v,z,w=1.09,h=2.42):
        self.base('steel',u,v,z,w,.105,h)
        self.base('door',u,v-.065,z+.027,w-.12,.04,h-.094)
        center=z+min(1.76,h*.72)
        self.box('vent',u,v-.091,center,w-.302,.024,.406)
        self.box('glass3',u,v-.102,center,w-.348,.016,.362)
        for k in (-1,1):
            self.box('trim',u,v-.109,center+k*.19,w-.324,.021,.016)
            self.box('trim',u+k*(w-.324)*.5,v-.108,center,.017,.026,.399)
        self.box('drip',u,v-.091,z+.117,w-.161,.013,.147)
        grip=u+w*.318
        self.box('steel',grip,v-.096,z+1.057,.051,.023,.201)
        self.rod('alum',(grip,v-.105,z+1.102),(grip,v-.161,z+1.102),.021,10)
        self.rod('metal',(grip+.01,v-.157,z+1.102),(grip-.132,v-.157,z+1.102),.0159,10)
        self.rod('brass',(grip,v-.104,z+1.002),(grip,v-.115,z+1.002),.014,9)
        self.box('black',grip,v-.116,z+1.002,.0038,.004,.016)
        for e in (.13,.51,.87):
            self.rod('metal',(u-(w-.122)/2,v-.073,z+h*e-.041),(u-(w-.122)/2,v-.073,z+h*e+.041),.012,8)
        self.box('alum',u,v-.01,z+h+.073,w+.06,.25,.08)
    def ac(self,u,v,z,twin=False):
        # Outdoor condenser on a shallow slab, grille, fan and cable run
        h=1.20 if twin else .64
        self.base('cap',u,v-.28,z-.075,1.2,.72,.095)
        self.base('casing',u,v-.249,z+.024,.95,.415,h)
        for j in range(2 if twin else 1):
            x=u-.09;zc=z+.34+j*.561
            self.rod('vent',(x,v-.444,zc),(x,v-.478,zc),.256,14)
            for i in range(-3,4):
                self.box('grey',x,v-.484,zc+i*.062,2*sqrt(.249**2-(i*.062)**2),.014,.014)
        self.box('wg_blue',u+.322,v-.461,z+h-.108,.156,.016,.051)
        self.rod('trim',(u+.45,v-.252,z+.24),(u+.54,v+.118,z+.46),.023,6)
    def railing(self,u,v,z,w,h=.95,m='steel',gap=.16):
        self.box(m,u,v,z+h,w,.061,.058)
        self.box(m,u,v,z+.14,w,.043,.035)
        count=max(1,round(w/gap))
        for i in range(count+1):
            r=.041 if i%8==0 else .021
            self.base(m,u-w*.5+i*w/count,v,z if i%8==0 else z+.14,r,r,h if i%8==0 else h-.14)
    def pipe(self,u,v,z,h):
        self.rod('alum',(u,v,z+.23),(u,v,z+h),.064,9)
        self.rod('alum',(u,v,z+.23),(u,v-.16,z+.123),.064)
        for j in range(max(1,int((h-.61)//3.75)+1)):
            self.rod('trim',(u,v,z+.53+j*3.75),(u,v,z+.61+j*3.75),.074)
    def narrow_glass(self,u,v,z,w,h,cols=1,rows=16,light=False,frame='alum'):
        # assembled curtain wall above an opaque insulated return
        unit=w/cols;rise=h/rows
        self.base('steel',u,v+.044,z,w,.09,h)
        choices=['wg_teal','teal','wg_green','teal'] if not light else ['wg_green','wg_glint','teal','wg_glint']
        for j in range(rows):
            for i in range(cols):
                self.base(rng.choice(choices),u+(i-(cols-1)*.5)*unit,v-.011,z+j*rise+.009,unit-.02,.031,rise-.018)
            self.box(frame,u,v-.034,z+j*rise,w,.057,.044)
        self.box(frame,u,v-.034,z+h,w,.057,.044)
        for i in range(cols+1):
            self.base(frame,u-w*.5+i*unit,v-.038,z,.049,.065,h)
    def roof_fence(self,u,v,z,w):
        self.railing(u,v,z,w,.99,'steel',.17)
        self.box('steel',u,v,z+.842,w,.04,.04)

def flatroof(g,x,y,z,w,d,par=.82,m='roof',edge='wall',seams=True):
    g.base('grey',x,y,z-.28,w+.12,d+.12,.28)
    g.base(m,x,y,z,w-.32,d-.32,.045)
    for s in [-1,1]:
        g.base(edge,x,y+s*(d/2-.1),z,w,.2,par)
        g.base(edge,x+s*(w/2-.1),y,z,.2,d-.4,par)
        g.base('cap',x,y+s*(d/2-.1),z+par,w+.12,.305,.074)
        g.base('cap',x+s*(w/2-.1),y,z+par,.305,d-.506,.074)
    if seams:
        for i in range(1,round(w/3.12)):
            px=x-w/2+i*w/round(w/3.12)
            g.box('seam',px,y,z+.048,.042,d-.44,.008)
        for s in [-1,1]:
            g.base('drip',x,y+s*(d*.5-.432),z+.04,w-.46,.155,.015)

def ventcap(g,x,y,z,w=.67,d=.62):
    g.base('cap',x,y,z,w,d,.47)
    g.base('steel',x,y,z+.46,w-.108,d-.108,.23)
    g.base('wall',x,y,z+.69,w+.17,d+.17,.08)
    for k in range(1,4):g.base('trim',x,y,z+.45+k*.06,w-.055,d-.055,.015)

def grouped(col,name,po,parts,bevel=0):
    result=[]
    for label0,g in parts:
        if g.f: result.append(g.finish(name+' · '+label0,col,po,bevel))
    return result

def ornament(col,wall,number,u,y,z,r=.54):
    pts=[(u+r*cos(tau*i/48),y,z+r*sin(tau*i/48)) for i in range(48)]
    wall.g.line('brasschar',[wall.p(*p) for p in pts],.035,6,True)
    wall.tag(col,str(number),u,y,z,.48*r*1.48,r*1.28,'brasschar',.066,'bold',str(number)+' 号楼')
