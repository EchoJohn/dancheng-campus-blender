"""以已保存的模型输出两院教学组团俯视详图和院内视角，不保存场景改动。
blender -b <成品.blend> -P src/courts_detail.py -- [输出目录] [--cpu] [--courts-only]
"""
from pathlib import Path
import sys,bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import studio
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=Path(next((x for x in args if not x.startswith('--')),'教学区详图')).resolve()
out.mkdir(parents=True,exist_ok=True)
test='--test' in args
def scene(prefix):
    sc=next(s for s in bpy.data.scenes if s.name.startswith(prefix))
    bpy.context.window.scene=sc
    sc.frame_set(91)
    ca=sc.camera
    if '--cpu' in args:sc.cycles.device='CPU'
    else:studio.use_device(sc)
    sc.cycles.denoising_use_gpu=(sc.cycles.device=='GPU')
    sc.cycles.samples=6 if test else (16 if '--cpu' in args else 56)
    sc.cycles.adaptive_min_samples=4 if test else (7 if '--cpu' in args else 18)
    sc.cycles.adaptive_threshold=.016
    sc.cycles.max_bounces=4
    sc.render.use_stamp_filename=False
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=96
    sc.render.resolution_x=1080 if test else 3200
    sc.render.resolution_y=round(.525*sc.render.resolution_x)
    sc.render.resolution_percentage=100
    sc.render.use_persistent_data=True
    return sc,ca
def render(name):
    target=out/(name+'.jpg')
    draft=target.with_name('.'+name+'.tmp.jpg')
    sc.render.filepath=str(draft)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True,scene=sc.name)
    draft.replace(target)
    print('Saved',target,flush=True)
if '--courts-only' not in args:
    sc,ca=scene('01')
    ca.location=(0,55,344)
    ca.rotation_euler=(0,0,0)
    ca.data.type='ORTHO'
    ca.data.ortho_scale=240
    ca.data.sensor_fit='HORIZONTAL'
    ca.data.shift_x=ca.data.shift_y=0
    # 屏外北部的建筑从这一次局部渲染中排除。
    hidden=[]
    for c in sc.collection.children_recursive:
        if c.name[:2] in {'05','06','07'} and not c.hide_render:
            hidden.append(c)
            c.hide_render=True
    for ob in sc.objects:
        if ob.type=='MESH' and ob.matrix_world.translation.y>174 and ob.dimensions.y<64 and not ob.hide_render:
            hidden.append(ob)
            ob.hide_render=True
    render('一高教学区俯视')
    ca.location=(0,-96,344)
    render('一中教学区俯视')
    ca.location=(0,-21,344)
    render('两校门沿街俯视')
    ca.location=(0,-258,344)
    ca.data.ortho_scale=252
    sc.render.resolution_y=sc.render.resolution_x
    render('一中操场与公寓')
    sc.render.use_persistent_data=False
    for item in hidden:item.hide_render=False
# 两院的实景外观使用完整街景和天空，穿过院角能看到外侧街树、相邻建筑。
sc,ca=scene('02')
ca.data.sensor_fit='HORIZONTAL'
ca.data.shift_x=ca.data.shift_y=0
ca.data.type='PERSP'
sc.render.resolution_x=960 if test else 2400
sc.render.resolution_y=round(sc.render.resolution_x*2/3)
for side,eye,look,lens,ev in [
    ('西',(-56.8,65.3,43.1),(-89.9,66.55,5.1),34.8,.44),
    ('东',(67,76.46,3.02),(92,71.32,6.75),23.2,.78),
    ('一中西',(-80.884,-89.184,27.21),(-51.616,-117.136,10.106),24.97,.935),
    ('一中东',(36.385,-102.254,4.36),(85.605,-103.345,10.48),26.45,.821),
]:
    sc.view_settings.exposure=ev
    ca.location=eye
    ca.data.lens=lens
    ca.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    render(side+'侧教学内院')
