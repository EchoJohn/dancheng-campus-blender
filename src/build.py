"""Build in one Blender background process, or render selected cameras from an existing .blend."""
from pathlib import Path
import bpy,sys,os,time,json,importlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dc import *
import studio
import argparse
start=time.perf_counter()
def stamp(op):
    print('[%6.1f s] %s' % (time.perf_counter()-start,op),flush=True)
parser=argparse.ArgumentParser()
parser.add_argument('--zones',default='grounds,classes,office,gate,monument,garden,sports,dorms,courtyards,street,south')
parser.add_argument('--from-blend',action='store_true')
parser.add_argument('--scene',choices=['model','street','dawn'],default='model')
parser.add_argument('--save',default='')
parser.add_argument('--shots',default='')
parser.add_argument('--width',default=1152,type=int)
parser.add_argument('--samples',default=6,type=int)
parser.add_argument('--out',default='work')
parser.add_argument('--prefix',default='preview')
parser.add_argument('--no-plants',action='store_true')
parser.add_argument('--exposure',default=None,type=float)
parser.add_argument('--album',action='store_true',help='Use the full-size PNG settings of the delivered album')
parser.add_argument('--quick',action='store_true',help='Render a second set of small JPEG previews directly in Blender')
parser.add_argument('--resume',action='store_true',help='Skip previously completed output files')
parser.add_argument('--cpu',action='store_true',help='Render on the CPU')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if args.quick and args.album:parser.error('Choose one output preset')
if args.album or args.quick:
    presets=json.loads((HERE/'catalog.json').read_text(encoding='utf-8'))
    if not args.shots:
        args.shots=','.join(k for k,v in presets.items() if v['scene']==args.scene)
if not args.from_blend:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    init();sc=bpy.context.scene
    sc.name='郸城一高与一中 · 双校区'
    mods=args.zones.split(',')
    if 'grounds' not in mods and 'south' not in mods:
        g=Geo();g.box('paver',0,229,-.21,680,720,.42);g.finish('草图地面',collection('草图'))
    for mod in mods:
        stamp('Build '+mod)
        importlib.import_module(mod).build()
    import joints
    joints.finish()
    if not args.no_plants:
        stamp('Planting');plant_all()
    import organize
    organize.build()
    if 'street' in mods:
        import campus_road
        campus_road.anchor()
    if 'south' in mods:
        import south
        south.anchors()
    cams=studio.build()
    if 'grounds' in mods:studio.showroom(sc,cams)
    import surfaces,bindings
    stamp('Material layers')
    surfaces.finish()
    stamp('Bind metric UV and architectural attributes')
    bindings.finish()
    import wear_controls
    wear_controls.setup()
    for m in bpy.data.materials:surfaces.arrange(m.node_tree)
    guide='使用说明.md' if (BASE/'使用说明.md').is_file() else 'README.md'
    for rel,title in [(guide,'00 请先阅读 · 尺度、来源与镜头'),('精度与资料.md','01 建模依据 · 影像判读与精度')]:
        if (BASE/rel).exists():
            doc=bpy.data.texts.load(str(BASE/rel),internal=True)
            doc.use_fake_user=True
            doc.name=title
            if rel==guide:
                for screen in bpy.data.screens:
                    for area in screen.areas:
                        if area.type=='TEXT_EDITOR':
                            space=area.spaces.active
                            space.text=doc;space.show_word_wrap=True
                            space.show_line_numbers=False;space.show_syntax_highlight=False
    studio.set_viewport(sc)
    sc['校内尺度']='1 Blender 单位 = 1 米 | 南门题字花坛中心为原点 | 校园轴线约西偏 1.86°'
    bpy.context.view_layer.update()
    # All text now consists of owned meshes. Drop Blender's loading references, too.
    assert not [o for o in bpy.data.objects if o.type=='FONT']
    FONTS.clear()
    for m in list(bpy.data.fonts):
        if m.filepath not in ('<builtin>',''):bpy.data.fonts.remove(m,do_unlink=True)
    stamp('Objects %d | Meshes %d | Unique faces %d'%(len(sc.objects),len(bpy.data.meshes),sum(len(m.polygons) for m in bpy.data.meshes)))
    if args.save:
        out=(BASE/args.save).resolve();out.parent.mkdir(parents=True,exist_ok=True)
        result=bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
        assert 'FINISHED' in result
        stamp('Saved '+str(out))
else:
    sc=bpy.context.scene
    cams={ob.name[:2]:ob for ob in sc.objects if ob.type=='CAMERA'}
if args.shots:
    import dual_views as dv
    tag={'model':'01','street':'02','dawn':'03'}[args.scene]
    if len(bpy.data.scenes)>1:
        sc=next(k for k in bpy.data.scenes if k.name.startswith(tag))
        bpy.context.window.scene=sc
    if args.scene in ('street','dawn') and not any(k.name.startswith('09 ·') for k in sc.collection.children):
        raise RuntimeError('Street context is absent in this saved scene')
    stamp('Active scene '+sc.name+' | objects '+str(len(sc.objects)))
    if args.cpu:sc.cycles.device='CPU'
    else:studio.use_device(sc)
    sc.cycles.denoising_use_gpu=(sc.cycles.device=='GPU')
    sc.cycles.use_auto_tile=True
    sc.cycles.tile_size=1536
    if not args.album and (args.samples<=10 or args.quick):
        sc.cycles.max_bounces=3; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=2
    sc.render.use_stamp_filename=False
    sc.render.image_settings.file_format='JPEG' if args.quick else 'PNG'
    if args.quick:sc.render.image_settings.quality=90
    if args.album:sc.render.image_settings.compression=54
    sc.render.use_persistent_data=(len(args.shots.split(','))>1)
    outdir=(BASE/args.out).resolve();outdir.mkdir(parents=True,exist_ok=True)
    for k in args.shots.split(','):
        k=k.zfill(2);ca=cams[k];sc.frame_set((int(k)-1)*10+1);sc.camera=ca
        if args.exposure is not None:sc.view_settings.exposure=args.exposure
        ratio=dv.ratio(k)
        width=presets[k]['long'] if args.album else (6000 if k=='10' else 1600 if k in ('01','02','03','07','08','20','27','34','43','44','50','63','74','79') else 960) if args.quick else args.width
        samples=presets[k]['samples'] if args.album else (12 if k in ('10','01','08','43','74','79') else 7) if args.quick else args.samples
        sc.cycles.samples=samples
        sc.cycles.use_adaptive_sampling=(samples>10)
        if args.album:
            sc.cycles.adaptive_min_samples=20 if k in ('01','10','22','08','43','74','79') else 12
            sc.cycles.adaptive_threshold=.012 if k in ('01','10','22','08','43','74','79') else .016
        sc.render.resolution_x=width if ratio>=1 else round(width*ratio)
        sc.render.resolution_y=round(width/ratio) if ratio>=1 else width
        dest=outdir/(args.prefix+'_'+k+('.jpg' if args.quick else '.png'))
        if args.resume and dest.is_file() and dest.stat().st_size>16384:
            with dest.open('rb') as f:
                f.seek(-12,2);tail=f.read()
            if (b'IEND' in tail and not args.quick) or (args.quick and tail.endswith(bytes([255,217]))):
                stamp('Resume / already present '+str(dest));continue
        intermediate=dest.with_name('.'+dest.stem+'.rendering'+dest.suffix)
        sc.render.filepath=str(intermediate)
        stamp('Render '+ca.name+' | '+str(sc.render.resolution_x)+' × '+str(sc.render.resolution_y)+' | '+str(samples)+' samples')
        result=bpy.ops.render.render(write_still=True,scene=sc.name)
        assert 'FINISHED' in result
        intermediate.replace(dest)
        stamp('Created '+str(dest))
stamp('Complete')
