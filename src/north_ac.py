"""公寓窄窗组。室外机、支承、两侧管束与雨水收集分别使用实体截面。
参数 x 为凹槽中轴，y 为外墙控制线。原型朝南，北向在调用处旋转。
"""
from math import tau, sin, cos, sqrt
from dc import Geo, mat
from north_parts import bevel_box, ring, tube


def finishes():
    mat('ds_vent','353E3D',.52,.19,.15)
    mat('ds_hose','CABCA7',.69,.02,.14)
    mat('ds_pvc','E2DED0',.51,.03,.09)
    mat('ds_case','D7D6CD',.41,.18,.15)
    mat('ds_grille','ABAFA9',.40,.34,.10)


def _unit(g,x,y,z,side):
    """812 × 354 × 562 mm 室外机。机架落在窗间挑板，软管向较宽窗洞一侧返回。"""
    cy,zc = y-.194,z+.344
    front = cy-.177
    for s in (-1,1):
        g.base('steel',x+.267*s,cy,z+.014,.074,.287,.049)
        g.base('ds_grille',x+.267*s,cy,z+.041,.104,.306,.018)
    bevel_box(g,'ds_case',x,cy,zc,.812,.354,.562,.012)
    g.box('ds_frame',x,cy,zc+.284,.816,.356,.016)
    # 风机舱以浅凹圆面、叶片和外罩三层呈现。格栅留实际缝隙。
    fx = x-.081*side
    g.rod('ds_vent',(fx,front+.003,zc),(fx,front-.007,zc),.217,20)
    for j in range(5):
        a = tau*j/5
        pts = [(fx+r*cos(a+t),front-.0084,zc+r*sin(a+t)) for r,t in
               ((.035,-.245),(.126,-.091),(.194,.033),(.205,.424),(.143,.537),(.063,.32))]
        g.face('ds_fan',pts)
    g.rod('ds_grille',(fx,front-.005,zc),(fx,front-.014,zc),.046,10)
    ring(g,'ds_frame',(fx,front-.015,zc),(1,0,0),(0,0,1),.214,.010,20,4)
    for k in range(-5,6):
        xx = .0377*k
        span = 2*sqrt(.212**2-xx**2)
        g.box('ds_grille',fx+xx,front-.021,zc,.008,.008,span)
    for dz in (-.09,.09):
        g.box('ds_frame',fx,front-.0255,zc+dz,.394,.006,.009)
    # 非文字的分色铭牌、检修盖缝、侧面百叶。
    g.box('ds_grille',x+.181*side,front-.0015,zc,.006,.004,.495)
    g.box('ds_blue',x+.281*side,front-.003,zc+.154,.136,.009,.046)
    g.box('ds_grille',x+.272*side,front-.003,zc+.073,.117,.007,.017)
    for j in range(6):
        xx = x-.405*side
        zz = zc+.044*(j-2.5)
        pts = [(xx-(0 if dz>0 else .006)*side,cy+dy,zz+dz) for dy,dz in
               ((-.104,-.008),(.116,-.008),(.116,.008),(-.104,.008))]
        g.face('ds_fan',pts if side<0 else pts[::-1])
    # 穿墙管束向上绕出托板，凝结水软管汇入旁边的细立管。
    joint = x+side*.413
    target = x+side*.644
    g.rod('metal',(x+.394*side,cy,zc-.086),(joint+side*.031,cy,zc-.086),.034,7)
    tube(g,'ds_hose',[(joint,cy,zc-.086),(joint+side*.061,cy,zc-.082),
                      (joint+side*.095,cy+.014,zc-.034),
                      (joint+side*.115,cy+.051,zc+.098),
                      (joint+side*.128,y+.136,zc+.147)],.025,6)
    tube(g,'ds_pvc',[(joint,cy,zc-.145),(joint+side*.06,cy,zc-.147),
                     (joint+side*.13,y-.132,zc-.159),(target,y-.118,zc-.171)],.011,5)


def _rain(g,x,y,floors,roof):
    py = y-.068
    top = roof-.414
    # 落水斗上接墙内出水口，下接带套管立管。末端避开勒脚向外翻。
    g.cyl('ds_pvc',x,py,(top+.426)/2,.054,top-.426,10)
    g.cyl('ds_pvc',x,py,top+.042,.060,.103,10,.115)
    bevel_box(g,'ds_pvc',x,y-.051,top+.171,.254,.252,.171,.008)
    g.box('ds_grille',x,y-.053,top+.247,.27,.27,.027)
    g.box('ds_vent',x,y-.055,top+.262,.21,.21,.006)
    # 屋面同轴格栅与外侧雨水斗为同一个可移动组件。
    g.base('ds_steel',x,y+.471,roof-.006,.309,.335,.021)
    g.base('ds_vent',x,y+.467,roof+.013,.267,.266,.011)
    for j in range(-3,4):
        g.base('ds_grille',x+j*.037,y+.467,roof+.021,.014,.287,.023)
    g.box('trim',x,y+.301,roof+.132,.285,.059,.169)
    g.box('ds_vent',x,y+.331,roof+.115,.24,.014,.114)
    for k in (-1,0,1):
        g.box('ds_grille',x+k*.063,y+.339,roof+.11,.015,.019,.136)
    for z in floors:
        g.cyl('ds_frame',x,py,z+.53,.062,.076,10)
        g.box('trim',x,y+.031,z+.53,.142,.238,.034)
        g.cyl('ds_pvc',x,py,z+.96,.059,.078,10)
    tube(g,'ds_pvc',[(x,py,.426),(x,py-.008,.375),(x,py-.041,.334),
                     (x,y-.226,.235),(x,y-.251,.197)],.054,9)
    g.rod('ds_vent',(x,y-.249,.198),(x,y-.255,.19),.043,9)
    # 柱脚处短箅置于散水带上，留出紧邻首排的种植带。
    g.base('stone',x,y-.304,.001,.342,.199,.021)
    g.base('steel',x,y-.304,.022,.281,.155,.009)
    for j in range(-3,4):
        g.base('ds_grille',x+j*.039,y-.304,.031,.016,.141,.006)


def stack(x,depth,floors,roof,single=False,door=False):
    g = Geo()
    y = -depth
    if not door:
        _rain(g,x-.525 if single else x,y,floors,roof)
    # 门洞正上方不设落到踏面的主管，细管在门头上方折回墙内。
    for side in ((1,) if single else (-1,1)):
        pos = x+side*(.152 if single else .872)
        pipe = pos+side*.644
        base = .205 if not door else 3.114
        g.cyl('ds_pvc',pipe,y-.118,(roof-.635+base)/2,.016,roof-.635-base,8)
        for z in floors[1:]:
            if not door or z!=floors[1]:   # 庭院实拍中，门头正上的首块挑板空置。
                _unit(g,pos,y,z,side)
            # 两道抱箍和接到大窗边的弯管。管束沿红色竖边布设。
            for dz in (.683,2.38):
                g.box('ds_frame',pipe,y-.091,z+dz,.061,.095,.035)
            tube(g,'ds_pvc',[(pipe,y-.118,z+2.485),
                             (pipe+side*.119,y-.118,z+2.491),
                             (pipe+side*.174,y-.087,z+2.515),
                             (pipe+side*.174,y+.022,z+2.515)],.012,5)
        g.rod('ds_pvc',(pipe,y-.118,roof-.635),(pipe,y+.026,roof-.555),.016,7)
        if door:
            g.rod('ds_pvc',(pipe,y-.118,base),(pipe,y+.013,base-.033),.016,7)
        else:
            g.rod('ds_pvc',(pipe,y-.118,base),(pipe,y-.236,.132),.016,7)
    return g
