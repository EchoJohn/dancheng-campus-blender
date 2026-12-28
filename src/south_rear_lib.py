"""南院后区独立色板。全部在 build 内注册，便于局部复核和重载。"""
from dc import dupe, mat
from south_base import bind

TRACK = '一中·红棕聚氨酯跑道'
HARD = '一中·灰绿内场'
KEY = '一中·珊瑚红球区'
LINE = '一中·日晒白运动线'
FAINT = '一中·褪白训练线'
GRATE = '一中·内缘盖板'
MARK = '一中·修补绿面'
RACK = '一中·篮球架绿烤漆'
BOARD = '一中·篮板玻璃'
RIM = '一中·篮圈橘漆'
VC = '一中·排球柱海蓝'
MESH = '一中·球网绳'
BAND = '一中·网带本白'
TYRE = '一中·体育器材橡胶'
POST = '一中·隔离网墨绿立柱'
ZINC = '一中·包塑勾花网丝'
TT = '一中·乒乓球台面'
TL = '一中·乒乓球台红管'
TN = '一中·球台挡网'
TARP = '一中·西侧浅色棚膜'
FRAME = '一中·架体镀铝灰'
WINTER = '一中·西带草坪'
DIRT = '一中·西带裸土'
BRICK = '一中·寝楼陶红面砖'
PIER = '一中·寝楼暖白面层'
RECESS = '一中·寝楼窗洞侧壁'
PLINTH = '一中·寝楼暗红勒脚'
CORNICE = '一中·寝楼压顶'
FLAT = '一中·寝楼卷材'
TILE = '一中·寝楼上人面层'
BLUE = '一中·寝楼廊门'
EAVE = '一中·寝楼檐边绿漆'
SILL = '一中·寝楼窗台石'
SASH = '一中·寝楼银白窗料'
FROST = '一中·寝楼高窗'
GLAZE = ('一中·寝楼雾灰玻璃', '一中·寝楼青黑玻璃', '一中·寝楼天光玻璃',
         '一中·寝楼灰帘玻璃', '一中·寝楼暗帘玻璃')
PVC = '一中·寝楼排水管'
FAN = '一中·室外机叶片'
VENT = '一中·室外机风道'
HOSE = '一中·室外机胶管'
GRILLE = '一中·室外机格栅'
CASE = '一中·室外机外壳'
LUSH = '一中·生活院花坛'
ASPH = '一中·生活院灰地'
PATH = '一中·生活院步砖'
PATCH = '一中·生活院旧深色面层'
LOCKER = '一中·生活院绿面设施'
ROSE = '一中·生活院红面板'


def palette():
    from south_school_parts import facing_brick
    for name, color, ref, rough, metallic in (
        (TRACK, 'AD564C', 'sp_track', .79, 0),
        (HARD, '576F6B', 'sp_court', .71, 0),
        (KEY, 'C26861', 'sp_court', .66, 0),
        (LINE, 'E7E1D6', 'paint', .65, 0),
        (FAINT, 'BFB5A4', 'paint', .78, 0),
        (GRATE, '8D4E42', 'sp_track', .70, 0),
        (MARK, '7A8074', 'sp_court', .86, 0),
        (RACK, '177947', 'enamel', .38, .26),
        (RIM, 'BA4B29', 'enamel', .39, .24),
        (VC, '234586', 'enamel', .36, .36),
        (MESH, '353632', 'fabric', .82, 0),
        (BAND, 'E7DECD', 'fabric', .72, 0),
        (TYRE, '2E2D2C', 'rubber', .78, 0),
        (POST, '255048', 'enamel', .42, .31),
        (ZINC, '45625B', 'steel', .47, .43),
        (TT, '2A587D', 'enamel', .49, .11),
        (TL, 'A03930', 'enamel', .39, .29),
        (TN, '364957', 'steel', .50, .25),
        (TARP, 'DFB593', 'fabric', .68, 0),
        (FRAME, 'B9C0C1', 'metal', .37, .64),
        (WINTER, '718543', 'grass', .84, 0),
        (DIRT, '907C64', 'soil', .87, 0),
        (BRICK, 'AC503C', 'red', .75, 0),
        (PIER, 'E5DDC8', 'wall', .72, 0),
        (RECESS, 'CCBBA4', 'wall', .78, 0),
        (PLINTH, '884030', 'base', .73, 0),
        (CORNICE, 'BCB9AD', 'stone', .68, 0),
        (FLAT, '666464', 'roof', .80, 0),
        (TILE, 'BBB1A0', 'concrete', .73, 0),
        (BLUE, '285E86', 'enamel', .47, .20),
        (EAVE, '365952', 'enamel', .45, .22),
        (SILL, 'CAC4B7', 'stone', .57, 0),
        (SASH, 'E3E3D9', 'metal', .38, .42),
        (FROST, '8E9B9A', 'ds_fog', .49, .12),
        *((m, c, 'ds_fog', .31, .19) for m, c in zip(GLAZE,
          ('53656A', '283236', '81949B', '878679', '645959'))),
        (PVC, 'DDD9CB', 'enamel', .43, .08),
        (FAN, '767D76', 'rubber', .55, .07),
        (VENT, '3E4846', 'steel', .55, .18),
        (HOSE, 'C7BCAB', 'rubber', .59, 0),
        (GRILLE, 'ADB3AD', 'metal', .47, .28),
        (CASE, 'DAD6C9', 'enamel', .45, .13),
        (LUSH, '70834E', 'grass', .84, 0),
        (ASPH, '888785', 'asphalt', .85, 0),
        (PATH, 'BEB5A8', 'paver', .74, 0),
        (PATCH, '575C61', 'asphalt', .81, 0),
        (LOCKER, '79A08B', 'enamel', .52, .16),
        (ROSE, 'AC574F', 'enamel', .41, .23),
    ):
        mat(name, color, rough, metallic)
        bind(name, ref)
        if name in (BRICK,PLINTH):
            # 近照隔层间砖缝亮度周期 72–74 mm，取 3.60 m 对应 50 皮。
            facing_brick(name,width=.250,height=.072,joint=.0055,world=True)
    # 独立透明篮板。住宅玻璃的背板、窗帘节点不适用于这里。
    from dc import bsdf
    mat(BOARD, 'C3E2D9', .09)
    glass = bsdf(BOARD)
    glass.inputs['IOR'].default_value = 1.48
    glass.inputs['Transmission Weight'].default_value = .94
    glass.inputs['Coat Weight'].default_value = .24


def repeat(g, title, col, poses):
    """以局部原点生成原型，位置、旋转保持对象级编辑。"""
    proto = None
    for n, (x, y, z, a) in enumerate(poses, 1):
        name = f'{title} {n:02d}'
        if proto is None:
            proto = obj = g.finish(name, col)
        else:
            obj = dupe(proto, name, col)
        obj.location = (x, y, z)
        obj.rotation_euler.z = a
    return proto
