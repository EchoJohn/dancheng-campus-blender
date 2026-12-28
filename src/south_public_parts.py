"""Materials and solid architectural details used around the two south-campus courts."""
import random
from dc import *
from south_base import bind
from construction import Wall
from courtyard_tools import _lathe, _tube, _blade, _yz


def _paving():
    # Unlike a single granite slab, the pale central square and its brick shoulders
    # have distinct, world-aligned paving joints. The full PBR layer adds grain later.
    from grounds import tiled
    for key,c1,c2,joint,l,w,gap in (
        ('一中·广场石','D1C8BC','C4BBAB','857F76',.61,.61,.0027),
        ('一中·广场边','AAA29A','BCB3A9','7A7570',.626,.326,.0029),
        ('一中·红砖铺地','BE8C79','AE786A','795C51',.214,.107,.0023)):
        if key in MATS:continue
        m=tiled(key,c1,c2,joint,l,w,gap,0)
        m['铺地模数']='%g × %g mm'%(l*1000,w*1000)
        if key!='一中·红砖铺地':continue
        # In the close oblique view at the planters, the 2:1 bricks turn 90° each course.
        # Index unit grid cells by (column + row) mod 4. Cells {0,1} form one
        # horizontal brick, {2,3} the vertical pair. No repeated tile insets.
        nt=m.node_tree
        brick=next(n for n in nt.nodes if n.type=='TEX_BRICK')
        brick.label='交错铺地 · 长短边 2∶1'
        geom=next(n for n in nt.nodes if n.type=='NEW_GEOMETRY')
        xy=node(nt,'ShaderNodeSeparateXYZ',-2040,-24)
        nt.links.new(geom.outputs['Position'],xy.inputs[0])
        def op(mode,x,y=None):
            n=node(nt,'ShaderNodeMath',-1440,-224,operation=mode)
            for item,sock in zip((x,y),n.inputs):
                if isinstance(item,(int,float)):sock.default_value=item
                elif item is not None:nt.links.new(item,sock)
            return n.outputs[0]
        x,y=(op('DIVIDE',xy.outputs[j],w) for j in range(2))
        cell=op('ADD',op('FLOOR',x),op('FLOOR',y))
        vertical=op('GREATER_THAN',op('FLOORED_MODULO',cell,4.),1.5)
        v=op('ADD',y,op('MULTIPLY',vertical,op('SUBTRACT',x,y)))
        u=op('SUBTRACT',op('ADD',x,y),op('FRACT',v))
        uv=node(nt,'ShaderNodeCombineXYZ',-817,66)
        for j,channel in enumerate((u,v)):nt.links.new(op('MULTIPLY',channel,w),uv.inputs[j])
        nt.links.new(uv.outputs[0],brick.inputs['Vector'])


def finishes():
    from construction import finishes as common
    from south_school_parts import facing_brick
    common()
    _paving()
    for title,colour,kind,rough,metal in (
        ('风华面砖','A34838','red',.69,0),
        ('风华粉墙','E6DFD1','wall',.76,0),
        ('风华窗套','D9D6C7','porcelain',.57,0),
        ('风华门厅','DDD2BB','stone',.43,.04),
        ('风华腰脚','AE987D','stone',.47,0),
        ('风华檐底','414449','steel',.52,.23),
        ('风华封边','66686D','metal',.40,.39),
        ('风华平屋顶','797873','roof',.81,0),
        ('风华金字','CB9B4F','brass',.24,.77),
        ('风华窗框','E7E5DA','metal',.37,.23),
        ('风华管','BE6648','enamel',.54,.12),
        ('超市帆布','194332','fabric',.77,0),
        ('超市收边','326040','fabric',.72,0),
        ('超市门框','3B3533','steel',.40,.56),
        ('超市字','AC201C','enamel',.38,.1),
        ('风华百叶','8C918F','metal',.39,.37),
        ('一中红砖铺地','BE8C79','square · 海棠红',.7,0),
        ('一中广场石','D1C8BC','square · 浅色花岗岩',.68,0),
        ('一中广场边','AAA29A','square · 银灰',.67,0),
        ('一中导线','D7B972','paint',.62,0),
        ('一中路面','747475','asphalt',.83,0),
        ('一中排水','515353','steel',.56,.41),
        ('一中红岗石','7D473C','stone',.39,.05),
        ('一中栏柱','2E5989','enamel',.39,.42),
        ('一中栏框','B6B5AD','metal',.34,.57),
        ('一中灯座','2C3A45','steel',.48,.47),
        ('一中旗红','CB1F23','fabric',.65,0),
        ('一中旗黄','F6CA2E','fabric',.68,0),
        ('一中红墙','AA3C30','red',.71,0),
        ('一中配套浅红','AF5943','red',.7,0),
        ('一中箱体深绿','345B43','enamel',.51,.14),
        ('一中箱体鲜绿','498A4D','enamel',.56,.16),
        ('一中箱体边','9BB08B','enamel',.47,.23),
        ('一中球场隔网','30433C','steel',.47,.55),
        ('一中活动房','B9BBB9','steel',.61,.08),
        ('一中棚顶','A5B0AA','metal',.46,.24),
        ('一中花盆','A04B38','terracotta',.65,0),
        ('一中栽植箱','914D39','wood',.66,0)):
        key='一中·'+title.removeprefix('一中')
        mat(key,colour,rough,metal)
        bind(key,kind)
    for key,swatches in (
        ('一中·风华面砖',('A74A38','9D4534','674236')),
        ('一中·红墙',('AD3F31','A03A2E','733427')),
        ('一中·配套浅红',('AF5943','A85239','723F35'))):
        facing_brick(key,width=.243,height=.068,joint=.0054,colors=swatches,world=True)
    for title,colour in (
        ('苏铁','30542D'),('苏铁新绿','446B35'),('苏铁叶心','637D44'),('花心','D6A035'),
        ('胭脂','C33940'),('紫叶','67253E'),('白纸','E8E5DD'),('栏底','CBD2CD'),
        ('栏头','9C3133'),('公告底','ABC0CC'),('公告图','617E86'),('公告栏蓝','4582AA'),
        ('窗内帘','8F9992'),('窗内暗','252C2A'),('深绿桶','26703A'),('金属夹','777B7A')):
        mat('一中·'+title,colour,.56,0,.16)


def slab(g,key,x0,x1,y0,y1,z0,z1):
    g.base(key,(x0+x1)/2,(y0+y1)/2,z0,x1-x0,y1-y0,z1-z0)


def onwall(w,key,u0,u1,v0,v1,z0,z1):
    w.base(key,(u0+u1)/2,(v0+v1)/2,z0,u1-u0,v1-v0,z1-z0)


def _moulding(w,u,z,wide,high):
    """Continuous outer frame, recessed metal reveal and stone drip on a single opening."""
    outer='一中·风华窗套'
    for s in (-1,1):
        w.base(outer,u+s*(wide-.068)/2,-.046,z,.068,.114,high)
    w.base(outer,u,-.043,z,wide-.136,.113,.081)
    w.base(outer,u,-.043,z+high-.082,wide-.136,.113,.082)
    w.base('cap',u,-.071,z-.024,wide+.034,.183,.032)
    w.base('drip',u,-.151,z-.031,wide+.012,.019,.012)


def window(w,u,z,wide,high,cols,seed,*,bars=(.501,.757),openings=(),sill=True):
    """Three registers and overlapping sliders, with the lower sash on its own rail."""
    rng=random.Random(seed)
    frame='一中·风华窗框'
    if sill:_moulding(w,u,z,wide,high)
    left,right=u-wide*.5+.078,u+wide*.5-.078
    bottom,top=z+.093,z+high-.094
    step=(right-left)/cols
    w.base('一中·窗内暗',u,.143,z+.058,wide-.082,.046,high-.115)
    levels=[bottom]+[bottom+(top-bottom)*f for f in bars]+[top]
    for h in levels:w.box(frame,u,.037,h,right-left+.06,.121,.053)
    palette=('wg_petrol','wg_blue','wg_green','glass','glass2','wg_curtain','wg_shadow')
    base=rng.randrange(len(palette))
    for j,(lo,hi) in enumerate(zip(levels,levels[1:])):
        for k in range(cols+1):
            x=left+k*step
            width=.058 if k in (0,cols) else (.062 if j==0 and not k%2 else .036)
            w.base(frame,x,.042,lo+.0265,width,.107,hi-lo-.053)
        for k in range(cols):
            a=left+step*k
            b=a+step
            c=(a+b)/2
            span=step-.042
            colour=palette[base if rng.random()<.76 else rng.randrange(len(palette))]
            # Two closely spaced tracks make the meeting stiles visible in silhouette.
            if not j and k in openings:
                w.base('glass3',c,.094,lo+.021,span,.032,hi-lo-.042)
                shift=.39*step*(1 if k+1<cols else -1)
                w.base(colour,c+shift,.013,lo+.031,span-.012,.025,hi-lo-.062)
                for s in (-1,1):
                    w.base(frame,c+shift+s*(span-.011)/2,.011,lo+.0265,.033,.046,hi-lo-.053)
                handle=c+shift+(-1 if shift>0 else 1)*(span-.012)/2
                w.base('steel',handle,-.017,lo+.212,.017,.012,.12)
            else:
                w.base(colour,c,.074 if j else .062+(k%2)*.021,lo+.024,span,.029,hi-lo-.048)
            if not j and not k%2 and step>.535:
                w.base('trim',a+.017,-.012,lo+.098,.012,.014,.035)


def drain(g,x,y,angle=0):
    """Removable grate set into the asphalt next to a kerb."""
    shell=Wall(g,x,y,angle)
    shell.base('一中·排水',0,0,.005,.696,.411,.009)
    for s in (-1,1):
        shell.base('metal',0,s*.19,.014,.688,.023,.008)
        shell.base('metal',s*.331,0,.014,.026,.357,.008)
    for i in range(13):
        shell.base('trim',(i-6)*.048,0,.013,.019,.364,.008)
    shell.base('metal',0,0,.020,.643,.018,.003)


def light(g,x,y,z=.008,a=0):
    """Small double asymmetric LED fitting in front of the refectory."""
    w=Wall(g,x,y,a)
    steel='一中·灯座'
    g.cyl('metal',x,y,z+.019,.163,.038,10)
    for i in range(4):
        q=pi*.5*i+pi*.25
        g.cyl(steel,x+.136*cos(q),y+.136*sin(q),z+.056,.016,.036,6)
    g.cyl('alum',x,y,z+2.638,.096,5.219,12,.061)
    g.cyl(steel,x,y,z+5.979,.063,1.469,12,.049)
    for s in (-1,1):
        u=s*.912
        h=z+(6.61 if s==1 else 6.46)
        w.rod(steel,(0,0,z+5.883),(u,0,h),.049,9)
        w.rod('alum',(u*.586,0,z+5.883+(h-z-5.883)*.586),(u*.917,0,h-.052),.052,8)
        w.base('steel',u,0,h-.043,.462,.256,.097)
        w.base('light',u,0,h-.061,.365,.198,.023)
        for i in range(-2,3):w.base('trim',u+.063*i,0,h-.065,.011,.201,.006)
    g.cyl('metal',x,y,z+6.714,.055,.034,10)


def sphere_stop(g,x,y,z=.008):
    _lathe(g,'stone',x,y,[(.2,z),(.202,z+.026),(.188,z+.054),(.136,z+.071),(.139,z+.104)],18)
    g.ball('cap',x,y,z+.245,.205,n=18,rings=10)
