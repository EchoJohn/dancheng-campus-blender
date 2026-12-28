"""寝楼外机挑板、管束和屋面落水。适配同种机型，位置与北院独立。"""
from dc import Geo
from north_parts import bevel_box,tube
from north_ac import _unit
from south_rear_lib import (PVC,FAN,VENT,HOSE,GRILLE,CASE,SASH,BLUE,RECESS,SILL)

FRONT = .077
BOARD = 3.266


def cooler(floors,side,door):
    # 局部原点在窄窗轴线，向外让至洞口侧边。上层楼板前沿的成对机位高于小窗。
    g = Geo()
    x = -.024*side
    y = FRONT-.008
    base = 3.786 if door else .189
    top = floors[-1]+BOARD+.62
    pipe = x+side*.644
    g.cyl(PVC,pipe,y-.118,(base+top)/2,.016,top-base,9)
    for i,z in enumerate(floors):
        if door and i==0:
            continue
        shelf = z+BOARD
        _unit(g,x,y,shelf,side)
        # 短管从包扎的接口下垂，沿窄窗外缘收进墙内。
        tube(g,PVC,[(pipe,y-.119,shelf+.191),(pipe+.014*side,y-.119,shelf-.374),
                    (pipe-.034*side,y-.114,shelf-.543),
                    (pipe-.114*side,y-.093,shelf-.635),
                    (pipe-.213*side,y-.011,shelf-.69),
                    (pipe-.22*side,y+.119,shelf-.69)],.014,6)
        for dz in (.698,2.32):
            g.box(GRILLE,pipe,y-.075,z+dz,.06,.097,.035)
    tube(g,PVC,[(pipe,y-.118,top),(pipe,y-.113,top+.033),
                (pipe,y-.031,top+.083),(pipe,y+.093,top+.083)],.016,8)
    if not door:
        tube(g,PVC,[(pipe,y-.118,base),(pipe,y-.138,.15),
                    (pipe,y-.215,.133)],.016,8)
    else:
        g.rod(PVC,(pipe,y-.118,base),(pipe,y+.041,base-.102),.016,8)
    aliases={'ds_vent':VENT,'ds_fan':FAN,'ds_case':CASE,'ds_pvc':PVC,
             'ds_grille':GRILLE,'ds_blue':BLUE,'ds_hose':HOSE,'ds_frame':SASH}
    old = list(g.materials)
    g.materials = {}
    slots = [g.slot(aliases.get(k,k)) for k in old]
    g.mi = [slots[i] for i in g.mi]
    return g


def shelves(g, slots, floors):
    # 同一组双窗只做一块贯通混凝土机板，不叠两块。
    for i,z in enumerate(floors):
        visible = [x for x,side,door in slots if not (door and i==0)]
        groups = []
        for x in sorted(visible):
            if groups and x-groups[-1][-1]<1.34:
                groups[-1].append(x)
            else:
                groups.append([x])
        for xs in groups:
            w = xs[-1]-xs[0]+1.03
            x = (xs[-1]+xs[0])*.5
            y = FRONT-.302
            bevel_box(g,SILL,x,y,z+BOARD-.057,w,.628,.114,.008)
            g.box(RECESS,x,y-.235,z+BOARD-.118,w-.021,.033,.011)


def down(g,x,y,floors,roof):
    """斗口、接口、固定卡及近地翻弯。"""
    py = y-.101
    top = roof-.321
    g.cyl(PVC,x,py,(top+.27)/2,.052,top-.27,12)
    tube(g,PVC,[(x,py,.27),(x,py-.031,.205),(x,py-.174,.148)],.051,10)
    g.cyl(PVC,x,py,top+.072,.052,.148,12,.112)
    bevel_box(g,PVC,x,py+.025,top+.233,.269,.272,.179,.008)
    g.box(SASH,x,py+.022,top+.326,.29,.286,.017)
    g.box(VENT,x,py+.022,top+.336,.223,.217,.005)
    for z in floors:
        for off in (.565,2.186):
            g.cyl(SASH,x,py,z+off,.059,.029,10)
            g.box(GRILLE,x,py+.068,z+off,.059,.083,.021)
        g.cyl(PVC,x,py,z+3.04,.058,.117,10)
