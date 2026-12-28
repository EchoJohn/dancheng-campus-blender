"""公共建筑、广场和庭院；使用相同世界坐标，交给 south_base.handles 统一建立定位点。"""
from south_public_parts import finishes
import south_public_hall,south_public_square,south_public_courts,south_public_services


def build(parent):
    from south_public_clips import CACHE
    CACHE.clear()
    finishes()
    south_public_hall.build(parent)
    south_public_courts.build(parent)
    south_public_square.build(parent)
    south_public_services.build(parent)
