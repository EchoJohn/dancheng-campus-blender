"""一中南院 · 东部四座生活楼及西运动场。单位 m，定位留在校园世界坐标。"""
from south_rear_lib import palette
from south_base import group


def sport(parent):
    from south_rear_ground import X, Y, paint
    from south_rear_gear import courts, table_tennis
    from south_rear_edge import perimeter
    root = group(parent, '南院运动场', X, Y)
    paint(root)
    courts(root)
    table_tennis(root)
    perimeter(root)


def dwellings(parent):
    from south_rear_dorm import buildings
    from south_rear_yard import yards
    buildings(parent)
    yards(parent)


def build(parent):
    palette()
    sport(parent)
    dwellings(parent)
