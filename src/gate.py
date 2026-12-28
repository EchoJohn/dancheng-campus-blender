"""Polished-granite monument, garden beds, and porters' pavilions flanking the entrance."""
from construction import *
import json, math
from mathutils import Matrix
import bmesh
import gate_detail as detail
WIDTH=16.04
TILT=.123
TOP=2.215
FACE_Y=-.165

def stone_finish():
    mat('gate_rose','862E20',.24,.024,.12)
    mat('gate_edge','69322D',.45,0,.24)
    mat('gate_grout','B38B75',.55,.0)
    mat('gate_gold','F4CE80',.246,.83)
    mat('gate_grey','AAA39B',.41,.12,.66)
    mat('gate_dark','5B5A58',.37,.06,.79)
    mat('gate_glass','354546',.21,.37)
    mat('gate_yellow','E0A42E',.461,.18)
    mat('gate_panel','254B79',.315,.171)
    mat('花坛 · 条石压顶','AFABA1',.494,.02,.28)
    detail.palette()
    mat('gate_matte','8D918C',.352,.449,.22)
    mat('gate_screen','A4A499',.45,.615)

def inscription(col):
    data=json.loads((HERE/'inscription.json').read_text('utf-8'))
    names=list('郸城县第一高级中学')+['沈鹏 · 落款']
    for idx,paths in enumerate(data):
        cu=bpy.data.curves.new('题字轮廓','CURVE')
        cu.dimensions='2D';cu.fill_mode='BOTH';cu.resolution_u=2
        cu.extrude=.0295;cu.bevel_depth=.0052;cu.bevel_resolution=2;cu.use_fill_caps=True
        allx=[u*WIDTH for p in paths for u,v in p]
        cx=(min(allx)+max(allx))*.5
        for contour in paths:
            points=cu.splines.new('POLY')
            # modest corner rounding on the traced outline
            pts=[]
            for j,(u,v) in enumerate(contour):
                before=contour[j-1];after=contour[(j+1)%len(contour)]
                for o in [before,after]:
                    pts.append(((.823*u+.177*o[0])*WIDTH-cx,(.823*v+.177*o[1])*WIDTH,0.,1.))
            points.points.add(len(pts)-1)
            for p,co in zip(points.points,pts):p.co=co
            points.use_cyclic_u=True
        t=bpy.data.objects.new('outline',cu)
        me=bpy.data.meshes.new_from_object(t)
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-6)
        bm.to_mesh(me);bm.free()
        me.name='铜字轮廓 · '+names[idx]
        me.materials.append(MATS['gate_gold'])
        o=bpy.data.objects.new('镏金题字 · '+names[idx],me)
        col.objects.link(o)
        o.location=(cx,FACE_Y-.040*cos(TILT),TOP+.04*sin(TILT))
        o.rotation_euler=(pi/2-TILT,0,0)
        o['参考']='校名石照片 · 轮廓拟合，局部笔画近似'
        bpy.data.objects.remove(t,do_unlink=True);bpy.data.curves.remove(cu)

def plaque(root):
    c=collection('校名石 · 沈鹏题字',root)
    g=Geo();grout=Geo()
    # A battered profile faced with individual granite tiles
    def p(x,z,v=0):
        return (x,FACE_Y+(z-TOP)*math.tan(TILT)+v,z)
    def hexa(g,m,x1,x2,z1,z2,v,w):
        vs=[p(x,z,y) for y in (v,w) for x,z in ((x1,z1),(x2,z1),(x2,z2),(x1,z2))]
        g.mesh(m,vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
    hexa(grout,'gate_grout',-WIDTH/2+.01,WIDTH/2-.01,.236,TOP-.014,.023,.046)
    hexa(grout,'gate_edge',-WIDTH/2,WIDTH/2,.215,TOP-.009,.041,.642)
    for i in range(16):
        for j in range(3):
            hexa(g,'gate_rose',-WIDTH/2+WIDTH*i/16+.002,-WIDTH/2+WIDTH*(i+1)/16-.002,
                TOP-(3-j)*.653+.002,TOP-(2-j)*.653-.002,0,.031)
        g.box('gate_rose',(i-7.5)*WIDTH/16,FACE_Y+.335,TOP-.011,WIDTH/16-.004,.651,.029)
    grout.finish('校名石 · 斜背与填缝',c)
    g.finish('霞红花岗岩 · 三皮十六列',c,bevel=.0021)
    inscription(c)
    b=Geo()
    for s in (-1,1):
        for i in range(20):
            b.base('gate_grey',(i-9.5)*.973,s*2.07,.001,.97,.168,.311)
            b.base('stone',(i-9.5)*.973,s*2.07,.002,.969,.182,.046)
        b.base('gate_grey',s*9.648,0,.001,.16,3.97,.311)
    b.base('soil',0,0,-.01,19.204,4.013,.277)
    b.finish('入口 · 花坛侧石',c,bevel=.007)
    detail.stonework(c)
    hedge(c,0,-1.242,19.02,1.319,.53,.277,'red')
    hedge(c,0,1.241,19.02,1.266,.614,.277,'green')
    for s in (-1,1):hedge(c,s*8.781,0,1.431,1.26,.563,.274,'red')

def pavilion(col,s):
    nm='东门亭' if s>0 else '西门亭'
    x=s*23.64
    g,b,r=Geo(),Geo(),Geo()
    g.base('gate_grey',x,.36,0,6.021,7.515,.143)
    # Curved casement on the corner towards the centre of the drive.
    xc=x-s*.458;yc=-.748;radius=1.551;n=7
    def plan(d):
        pts=[(x+s*(2.744+d),-2.299-d)]
        pts.extend((xc-s*(radius+d)*sin(j*pi/(2*n)),yc-(radius+d)*cos(j*pi/(2*n))) for j in range(n+1))
        pts.extend([(x-s*(2.009+d),3.878+d),(x+s*(2.744+d),3.878+d)])
        return pts
    g.slab('gate_matte',plan(0),.142,3.178)
    g.slab('base',plan(.019),.141,.376)
    g.slab('trim',plan(.047),.985,.077)
    g.slab('trim',plan(.039),2.763,.091)
    g.slab('gate_matte',plan(.008),3.302,.105)
    # Broad silver portal frame and recessed reveal.
    g.base('南门 · 银灰蒙皮',x,-2.983,3.638,6.648,.766,.718)
    for d in (-1,1):
        g.base('南门 · 银灰蒙皮',x+d*3.09,-2.98,0,.458,.77,3.658)
        g.base('gate_grey',x+d*3.09,-2.98,.052,.56,.815,.11)
        g.base('steel',x+d*3.03,1.12,.003,.18,.18,3.88)
        for k in range(6):g.box('steel',x+d*3.091,-3.368,.625+k*.518,.434,.012,.008)
    def casement(w,width,cols):
        w.panes(0,-.023,1.908,width,1.744 if cols==1 else 1.749,cols,.28,gl='gate_glass',apron=False)
        # Stainless diagonal grille behind the vertical mullions.
        half=width*.5-.055
        zmin=1.089;zmax=2.732
        for direction in (-1,1):
            for i in range(1,math.ceil((2*half+zmax-zmin)/.218)):
                h=i*.218
                u=max(0.,h-(zmax-zmin));v=min(half*2,h)
                if v-u<.04:continue
                w.rod('gate_screen',(direction*(u-half),-.047+direction*.006,zmin+h-u),
                      (direction*(v-half),-.047+direction*.006,zmin+h-v),.0068,5)
    for j in range(n):
        t=(j+.5)*pi/(2*n)
        rad=radius*cos(pi/(4*n))
        f=Wall(b,xc-s*rad*sin(t),yc-rad*cos(t),-s*t)
        casement(f,2*radius*sin(pi/(4*n))+.009,1)
    w=Wall(b,x+s*.984,-2.299)
    casement(w,2.896,4)
    v=Wall(b,x-s*2.009,.217,-s*pi/2)
    casement(v,1.944,3)
    v.door(-s*1.842,-.055,.147,1.237,2.462)
    v.box('alum',-s*1.843,-.156,2.931,1.35,.096,.318)
    v.box('steel',-s*1.843,-.211,2.929,.95,.016,.051)
    w=Wall(b,x+s*.37,3.888,pi)
    w.panes(.0,.012,1.844,3.577,1.628,5,.3,gl='gate_glass')
    w=Wall(b,x+s*2.751,.8,s*pi/2)
    w.panes(.0,-.012,1.818,2.462,1.504,3,.27,gl='gate_glass')
    flatroof(r,x,.56,3.983,6.51,7.53,.294,'stone',edge='gate_matte',seams=False)
    r.base('ivory',x,.742,3.651,6.267,6.393,.212)
    for u in [-1,1]:
        r.base('steel',x+u*1.861,1.368,3.394,.142,.142,.323)
    detail.fascia(r,col,nm,x,s)
    d=Geo();detail.booth_trim(d,x,s)
    grouped(col,nm,(x,.35,0),[('构架',g),('弧面窗扇',b),('檐口与门楣',r),('板缝、收口与落水',d)])

def build():
    finishes();stone_finish()
    root=collection('01 · 校园路南门')
    plaque(root)
    c=collection('双门亭与伸缩门',root)
    for s in (-1,1):pavilion(c,s);detail.folding(c,s)
    detail.bollards(c)
