"""Assemble the campus south of Campus Road in the same metric reference system."""
from dc import *
from south_base import group,mark,handles
import south_gate,south_school,south_public,south_rear,south_house,south_site
import grounds,street,south_front
ROOT='12 · 郸城一中（校园路南）'

def build():
    if 'hwall' not in MATS:grounds.surface()
    if '道 · 沥青' not in MATS:street.palette()
    c=mark(collection(ROOT),'总基点',.423,-43.698)
    c.color_tag='COLOR_05'
    c['编辑']='定位 · 一中 · 总基点 对全南院有效，各子区有独立定位点。单位米。'
    for name,fn,x,y,col in [
       ('校名墙和两侧门房',south_gate.build,.423,-43.698,2),
       ('教学与办公楼',south_school.build,.31,-113.18,1),
       ('旗台、餐厅及庭院',south_public.build,.423,-93.,4),
       ('运动与生活区',south_rear.build,-39.26,-244.721,3),
       ('南侧楼群',south_house.build,-42.9,-349.075,7),
       ('北门内侧林带与车棚',south_front.build,.42,-47.,5),
       ('周界、绿化与校内道路',south_site.build,.42,-53.,6)]:
        print('一中分区 ·',name,flush=True)
        section=group(c,name,x,y)
        section.color_tag='COLOR_%02d'%col
        fn(section)
    return c

def anchors():
    handles(bpy.data.collections[ROOT])
