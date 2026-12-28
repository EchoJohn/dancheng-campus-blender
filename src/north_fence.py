"""球场护网。南侧实拍可见菱形编网，东边树篱前也有细网线。
分段位置和高度受树冠遮挡，均为估读。每段同宽网片共享一份网格，便于调整。
"""
from math import pi
from dc import Geo, dupe, mat
from north_parts import bevel_box

SOUTH = 269.105
EAST = 18.915
PAINT = 'sp_green_rail'
WIRE = 'sp_green_mesh'


def _panel(w):
    g = Geo()
    bottom, top = .152, 3.045
    for z in (bottom, top):
        bevel_box(g, PAINT, w/2, 0, z, w-.082, .044, .046, .0025)
    for left in (True, False):
        x = .079 if left else w-.079
        bevel_box(g, PAINT, x, 0, (bottom+top)/2, .021, .025, top-bottom-.046, .002)
        for z in (.345, 1.566, 2.852):
            g.box(PAINT, x, 0, z, .084, .033, .078)
            for k in (-1,1):
                g.rod('metal', (x,k*.014,z), (x,k*.022,z), .008, 6)
    # 双向列丝分置于两个相邻切面。每根都截到边框处，无整平面透明纹理。
    left, right, low, high = .084, w-.084, bottom+.017, top-.017
    nx, nz = 37, 32
    dx, dz = (right-left)/nx, (high-low)/nz
    radius = .00185
    for direction in (-1, 1):
        for j in range(-nx, nz):
            a = max(0., -j-.5)
            b = min(float(nx), nz-j-.5)
            def p(u):
                return (left + u * dx, direction*.0018,
                        low + (j+.5+u)*dz if direction>0 else high - (j+.5+u)*dz)
            g.rod(WIRE, p(a), p(b), radius, 5)
    return g


def _post(g,x,y):
    # 方钢立柱，柱顶压盖，落在防锈底板上，连接件位于地面饰层上方。
    bevel_box(g, PAINT, x, y, 1.572, .084, .084, 3.030, .004)
    bevel_box(g, PAINT, x, y, 3.098, .095, .095, .024, .004)
    floor = .035 if y > 388.8 else .028
    bevel_box(g, PAINT, x, y, (.062+floor)*.5, .136, .136, .062-floor, .0035)
    for k in (-1,1):
        for h in (-1,1):
            g.cyl('metal', x+.053*k, y+.053*h, .067, .008, .014, 6)


def build(col):
    mat(PAINT, '285A49', .44, .19, .14)
    mat(WIRE, '294943', .54, .21)
    posts = Geo()
    def run(x,y,n,north,title,end,skip_first=False):
        frame = None
        step = (end-(y if north else x))/n
        dx, dy = (0., step) if north else (step, 0.)
        for i in range(n+1):
            px, py = x+dx*i, y+dy*i
            if i or not skip_first:
                _post(posts,px,py)
            if i == n:
                continue
            name = f'菱形护网 · {title}  {i+1:02d}'
            if frame is None:
                frame = piece = _panel(step).finish(name,col)
                frame['轴线间距_m'] = step
                frame['构造'] = '双向细钢丝 · 目距约 77 × 89 mm · 防锈漆方钢边框'
                frame['依据'] = '球场实拍可辨网片，分段、高度和网孔尺寸为估计'
            else:
                piece = dupe(frame,name,col)
            piece.location = (px,py,0)
            piece.rotation_euler.z = pi/2 if north else 0
    # 按南侧林带和东边步道位置分段。南、东两边在同一根角柱处交接。
    # 端柱与 136 mm 地脚均留在五处通路之外。每跨约 3 m，同段网片共用网格。
    run(EAST-117., SOUTH, 11, False, '南西段', -65.18)
    run(-61.82, SOUTH, 16, False, '南中段', -14.18)
    run(-10.82, SOUTH, 10, False, '南东段', EAST)
    run(EAST, SOUTH, 16, True, '东南段', 316.988, skip_first=True)
    run(EAST, 323.11, 17, True, '东中段', 373.89)
    run(EAST, 379.11, 23, True, '东中北段', 447.89)
    run(EAST, 451.11, 9, True, '东北段', 478.)
    posts.finish('球场护网 · 方管立柱、镀锌地脚及压顶',col,(EAST,SOUTH,0.))
