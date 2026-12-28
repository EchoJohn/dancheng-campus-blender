"""Locally generated plant meshes and street lights. Shared geometry for all repetitions."""
from dc import *
import random, math
import botany

PALETTES={
 'broad':['334D22','516B27','536B28','738D32','82953D','8FA84D','9DB356'],
 'round':['253F21','375328','3C5924','4B6924','647F30','7D973C','8FA445'],
 'red':['432722','612F23','77372B','903829','A3462F','A55834','B8693B'],
 'conifer':['203D2D','2B5032','275031','365D32','3D6A39','4B7439','688141'],
 'poplar':['334A24','41642E','4F7337','618239','6E923C','84A64B','A3B459'],
 'shrub':['274018','31551D','3F5E1C','4A7823','64852D','739938','90AC4A'],
 'lime':['3D5D1B','4F731F','618520','839E23','93B42F','A7C947','BBD34D'],
 'green':['253C17','314D18','3E5F1C','527329','608634','76973B','91AE45'],
 'photinia':['273820','384E23','415523','5D6B2D','91502F','A94629','BC5130']}
TREES={}
BLOCKS={}
LAMPS={}
def material_pool():
    mat('植栽 · 嫩枝','554834',.79,0,.12)
    mat('tree_bark','655440',.89,0,.64)
    mat('tree_paint','C8C7B1',.9,0,.42)
    mat('tree_ring','8A3D30',.72)
    mat('lamp_blue','1E4259',.37,.45)
    mat('lamp_solar','243B50',.31,.51)
    for name,colors in PALETTES.items():
        for j,color in enumerate(colors):
            key=name+' LEAF '+str(j)
            if key in MATS:continue
            m=mat(key,color,.65)
            b=bsdf(m);b.inputs['Specular IOR Level'].default_value=.23
            b.inputs['Sheen Weight'].default_value=.034
            nt=m.node_tree
            output=next(k for k in nt.nodes if k.type=='OUTPUT_MATERIAL')
            output.location=(780,80)
            # soft light transmitted through the thin leaves
            t=node(nt,'ShaderNodeBsdfTranslucent',118,-390)
            t.inputs[0].default_value=scale_rgb(lin(color),1.28)
            mix=node(nt,'ShaderNodeMixShader',502,108)
            mix.inputs[0].default_value=.216
            nt.links.new(b.outputs[0],mix.inputs[1]); nt.links.new(t.outputs[0],mix.inputs[2])
            nt.links.new(mix.outputs[0],output.inputs[0])
            # per-specimen variation, keeping the individual mesh linked
            oi=node(nt,'ShaderNodeObjectInfo',-466,160)
            ramp=node(nt,'ShaderNodeValToRGB',-220,174)
            c=lin(color)
            ramp.color_ramp.elements[0].color=(c[0]*.74,c[1]*.82,c[2]*.89,1)
            ramp.color_ramp.elements[1].color=(c[0]*1.18,c[1]*1.12,c[2]*1.02,1)
            nt.links.new(oi.outputs['Random'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],b.inputs['Base Color'])

def leaf(g,k,x,y,z,a,el,length,width,tilt):
    # folded leaf with raised midrib and tapered, curling ends
    u,v=cos(a),sin(a)
    dx,dy,dz=u*cos(el)*length*.50,v*cos(el)*length*.50,sin(el)*length*.50
    ex,ey,ez=-v*width*cos(tilt)*.5,u*width*cos(tilt)*.5,width*sin(tilt)*.5
    mid=width*.16
    g.mesh(k,[(x-dx,y-dy,z-dz-mid),(x-ex,y-ey,z-ez),(x+dx,y+dy,z+dz-mid),(x+ex,y+ey,z+ez)],[(0,1,2),(0,2,3)])

def specimen(kind,idx,c,hero=False):
    R=random.Random(61427+idx*91+sum(map(ord,kind)))
    clear=(kind=='plane')
    if clear:kind='broad'
    g=Geo()
    if kind=='conifer':botany.conifer(g,R)
    else:
        shrub=kind=='shrub'
        # Relative crown on the eight-metre exemplar
        width={'broad':2.64,'poplar':1.39,'round':2.903,'shrub':4.23,'red':2.79}[kind]
        zmin={'broad':2.73,'poplar':1.85,'round':2.73,'shrub':.29,'red':1.985}[kind]
        # Long, pollarded stems along the east side of the playing field.
        if clear:width,zmin=1.884+idx*.101,4.05+idx*.082
        zmax=7.80
        zc=(zmax+zmin)*.5
        zrad=(zmax-zmin)*.47
        shift=Vector((R.uniform(-.42,.42),R.uniform(-.41,.41),0))
        trunk=lambda z: Vector((.075*sin(z*1.8+idx)*z/4,.094*cos(z*1.23+idx)*z/5,z))+shift*(z/7)
        botany.paint_base(g,R,kind,trunk)
        for za,zb in [(-.04,.27),(.269,1.19),(1.187,1.282),(1.279,1.57),(1.568,2.56),(2.556,3.54),(3.532,4.40),(4.391,5.07),(5.065,6.248),(6.229,7.023)]:
            m='tree_bark'
            if zb<=1.3 and not shrub and kind!='red':
                m='tree_ring' if za==1.187 else 'tree_paint'
            r=lambda z: max(.021,(.169 if kind!='poplar' else .142)*(1-(z/7.29)**1.5) if z>0 else .221)
            g.rod(m,trunk(za),trunk(zb),r(za),9,r(zb))
        levels=14 if not shrub else 9
        for j in range(levels):
            t=(j+.48)/levels
            az=j*2.399+R.uniform(-.4,.4)
            z=zc+(2*t-1)*zrad
            w=width*sqrt(1-(t*2-1)**2)
            if kind in ['broad','red']: w*=R.uniform(.81,1.14)
            q=trunk(z)+Vector((cos(az)*w*.69,sin(az)*w*.69,0))
            p=trunk(max(.09,z-R.uniform(1.01,2.37)))
            if clear and p.z<2.88:p=trunk(2.88+R.random()*.38)
            if p.z>5.35:p=trunk(5.36)
            mid=p.lerp(q,.56)+Vector((R.uniform(-.18,.18),R.uniform(-.18,.18),-.126))
            g.rod('tree_bark',p,mid,.081 if j<7 else .065,6,.052)
            g.rod('tree_bark',mid,q,.055,6,.029)
            for sub in range(4):
                angle=az+(sub-1.5)*.56+R.uniform(-.2,.2)
                u=R.uniform(.731,1.027) if sub<3 else R.uniform(.15,.52)
                if j>=levels-2 and sub>0:u*=.84
                tip=trunk(z)+Vector((cos(angle)*w*u,sin(angle)*w*u,R.uniform(-.274,.39)))
                origin=q if sub<3 else mid
                g.rod('tree_bark',origin,tip,.028,5,.013)
                for k in range(3):
                    an=angle+tau*k/3+R.uniform(-.28,.28)
                    radius=width*(.129 if kind!='poplar' else .165)
                    centre=tip+Vector((cos(an)*radius,sin(an)*radius,R.uniform(-.225,.289)))
                    if k==2: centre.z+=.196
                    g.rod('tree_bark',tip,centre,.015,5,.0055)
                    botany.spray(g,R,kind,centre,an,t,hero)
    names={'broad':'悬铃木','poplar':'杨树','round':'香樟','red':'红叶李','shrub':'球灌','conifer':'松柏'}
    return botany.finish_blades(g,('悬铃木 · 高干' if clear else names[kind])+(' · 近景' if hero else '')+' · %02d'%(idx+1),c)

def lamppost(c):
    g=Geo()
    g.base('steel',0,0,.004,.416,.414,.065)
    g.cyl('lamp_blue',0,0,.366,.107,.68,14,.097)
    g.rod('white',(0,0,.632),(0,0,6.5),.088,14,.056)
    for h in [.068,.65,6.334]:g.cyl('trim',0,0,h,.119,.068,12)
    for s in (-1,1):
        g.rod('white',(0,0,5.298),(s*.78,0,5.819),.039,8)
        g.rod('white',(s*.78,0,5.819),(s*1.625,0,6.038),.037,8)
        g.rod('white',(0,0,4.874),(s*.582,0,5.672),.022,7)
        g.ball('lamp_blue',s*1.571,0,6.010,.412,.144,.091,12,6)
        g.ball('light',s*1.621,0,5.963,.341,.126,.071,10,5)
    g.rod('metal',(0,0,6.43),(.03,0,6.76),.043)
    for x,y in [(-.491,-.308),(-.491,.308),(.491,.308),(.491,-.308)]:
        g.rod('trim',(0,0,6.57),(x,y,6.831+y*.28),.017,6)
    g.face('lamp_solar',[(-.50,-.317,6.742),(.50,-.317,6.742),(.50,.317,6.920),(-.50,.317,6.920)])
    g.line('alum',[(-.50,-.317,6.742),(.50,-.317,6.742),(.50,.317,6.920),(-.50,.317,6.920)],.021,6,True)
    botany.solar_details(g)
    return g.finish('双臂太阳能路灯',c)

def place(plants):
    if not plants:return
    material_pool()
    for row in plants:
        typ,c,x,y,*args=row
        # Stable local seeds: a changed courtyard does not shuffle unrelated streets.
        R=random.Random((87574+round(x*100)*159833+round(y*100)*729271+len(typ)*7411)&0xffffffff)
        if typ=='tree':
            h,kind,z=args
            if kind not in ('broad','poplar','round','red','conifer','shrub','plane'):kind='broad'
            hero=(kind=='plane' or kind in ('broad','round','red') and ((abs(x)<42 and -13<y<85) or (abs(x)<28 and 123<y<239) or (abs(x)<56 and 250<y<286)))
            index=R.randrange(2 if hero else 4 if kind in ('round','broad') else 3)
            key=(kind,index,hero)
            if key in TREES:o=dupe(TREES[key],TREES[key].name,c)
            else:o=TREES[key]=specimen(kind,index,c,hero)
            o.location=(x,y,z)
            size=h/8
            o.rotation_euler=(0.,0.,R.uniform(0,tau))
            o.scale=(size*R.uniform(.901,1.09),size*R.uniform(.898,1.07),size)
        elif typ=='hedge':
            w,d,h,z,kind=args
            if kind=='red' and abs(y)<2.09:kind='photinia'
            turn=d>w
            length=max(d,w);width=min(d,w)
            count=max(1,math.ceil(length/(1.02 if kind=='photinia' else 1.94)))
            for i in range(count):
                index=R.randrange(4 if kind=='photinia' else 2)
                key=kind,index
                if key in BLOCKS:o=dupe(BLOCKS[key],BLOCKS[key].name,c)
                else:o=BLOCKS[key]=botany.hedge_unit(c,kind,index)
                delta=((i+.5)/count-.5)*length
                o.location=(x if turn else x+delta,y+delta if turn else y,z)
                o.rotation_euler=(0,0,(pi/2 if turn else 0)+(pi if i%2 else 0))
                o.scale=(length/count*1.012,width,h*R.uniform(.953,1.048))
        else:
            a,h=args
            if 0 in LAMPS:o=dupe(LAMPS[0],'双臂太阳能路灯',c)
            else:o=LAMPS[0]=lamppost(c)
            o.location=(x,y,0);o.rotation_euler=(0,0,a)
            o.scale=(1,1,h/6.5)
    print('Plant and light placements',len(plants),len(TREES),'tree meshes',len(BLOCKS),'hedge meshes',flush=True)
