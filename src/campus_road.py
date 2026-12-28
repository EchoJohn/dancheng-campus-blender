"""The strip of Campus Road shared by the two campuses and all presentation scenes."""
from dc import *
from street import TARMAC,PAVE,SIDE,ROAD,DECK,SOUTH
ROOT='13 · 校园路（两院之间）'
A=-111.33
B=110.17
NE=(115.991,-7.17)
NW=(-127.4,5.58)
def build():
    import campus_utility
    root=collection(ROOT)
    root.color_tag='COLOR_03'
    root['标高']='车行面 Z−0.155 m，两侧人行道 Z−0.018 m / −0.019 m，两处缓坡接入校门。'
    c=collection('校园路 · 车行面、铺装与侧石',root)
    u=(A+(NW[0]-A)*5.36/(NW[1]+12.99),-7.63)
    v=(B+(NE[0]-B)*5.36/(NE[1]+12.99),-7.63)
    g=Geo()
    g.base(TARMAC,(A+B)/2,SOUTH,-.643,B-A,16.96,ROAD+.643)
    g.finish('校园路 · 沥青车行面',c,((A+B)*.5,SOUTH,0))
    # North walk is die-cut at the pedestrian gate. The east and west wings meet street.roadbed().
    g.slab(PAVE,[(A,-12.99),(-27.41,-12.99),(-27.41,-12.475),(27.41,-12.475),
                 (27.41,-12.99),(B,-12.99),v,u],-.338,.32)
    for a,b in [(A-.064,-27.412),(27.412,B+.064)]:
        g.base(SIDE,(a+b)*.5,-12.99,-.192,b-a,.201,.181)
    # South kerb and walk stop at the sloping slab of the gate. No flat walk through the ramp.
    for s in (-1,1):
        g.base(PAVE,s*64.831,-33.2585,-.311,85.82,6.617,.292)
        g.base(SIDE,s*64.849,-30.07,-.218,85.757,.24,.212)
    g.finish('校园路 · 南北透水砖及花岗石路沿',c,(-1.44,-21.47,0))
    campus_utility.build(root)
    return root

def anchor():
    if ROOT not in bpy.data.collections:return
    root=bpy.data.collections[ROOT]
    master=bpy.data.objects.new('定位 · 校园路',None)
    root.objects.link(master);master.empty_display_size=1.83
    master.location=(0,SOUTH,0)
    master['图面原坐标_m']=list(master.location)
    master['编辑提示']='移动该定位点带动路面、街树、架空线和车辆。校园门坡和校外路网保留原位。'
    for ob in root.all_objects:
        if ob.type=='MESH' and not ob.parent:
            ob.parent=master
            ob.location-=master.location
