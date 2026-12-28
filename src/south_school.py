"""校园路南 · 一中教学与办公楼。由双校区主装配器传入父集合。"""
from south_school_parts import materials
from south_school_academic import WINGS,building

def build(parent):
    from joints import detail
    from south_school_office import administration
    materials()
    blocks=[building(parent,*arg) for arg in WINGS]
    blocks.append(administration(parent))
    n=sum(detail(list(c.objects)) for c in blocks)
    print('South teaching and office facade joints',n,flush=True)
    return blocks
