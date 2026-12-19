"""Render the saved diorama with the original linked cameras or make inspection shots."""
from pathlib import Path
from mathutils import Vector as V
import sys,os,bpy,time
BU=Path(__file__).resolve().parent
TMP=Path(os.environ.get('SARIA_TEMP',str(BU)))
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0]
album=sorted(bpy.data.scenes,key=lambda s:s.name)
if mode in ('full','stage'):
    outdir=BU.parent/'成片'
    if mode=='stage':
        assert args[1].isalnum()
        outdir=TMP/args.pop(1)
    outdir.mkdir(exist_ok=True)
    sequence=args[1:] or [str(i+1) for i in range(len(album))]
else:
    prefix,width,samples,sequence=args[1],int(args[2]),int(args[3]),args[4:]
def device():
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for backend in ('OPTIX','CUDA'):
        try:
            prefs.compute_device_type=backend
            prefs.refresh_devices()
            ds=[d for d in prefs.devices if d.type==backend]
            if not ds:continue
            for d in prefs.devices:d.use=(d.type==backend)
            print(backend,[d.name for d in ds])
            return 'GPU'
        except (TypeError,RuntimeError) as err:print(backend,str(err))
    return 'CPU'
def detail(scene,view):
    loc,target,mm={
        'ltrunk':((-10.4,-19.61,7.345),(-11.32,-.74,7.573),59),
        'rtrunk':((6.284,-18.479,7.592),(11.078,.41,7.514),64),
        'gate':((5.447,.168,14.047),(3.61,10.50,13.875),23.72),
        'blue':((-5.34,-8.684,7.12),(-2.958,-3.1,5.664),65),
        'yellow':((3.38,-12.15,5.1),(5.853,-5.21,5.57),63),
        'bells':((-9.7,-15.5,4.33),(-8.6,-8.85,1.84),55),
        'flowers':((-8.61,-19.504,7.88),(-5.893,-8.473,1.616),49.87),
        'edge':((5.73,-18.99,4.37),(6.56,-11.877,1.65),39.47),
        'canopy':((-12.2,-12.584,18.627),(-10.281,-.743,16.956),53.37),
        'boots':((2.194,-20.1,4.43),(.51,-6.673,4.268),64),
        'balance':((-16,-10.63,7.111),(0,-4.24,5.717),64),
        'side':((12.09,-11.49,9.633),(.23,-6.353,9.814),68),
        'hand':((1,-16.58,11.716),(.08,-6.556,9.955),59),
        'belt':((.54,-13.452,7.8),(.18,-4.822,7.796),54),
        'rose':((-6.13,-9.59,10.211),(-4.961,-3.741,10.371),65),
        'script':((1.25,-46.53,.83),(0,-18.44,-1.51),61),
        'temple':((-.48,32.923,17.112),(3.61,11.178,11.281),50),
        'plinth':((1.74,-47.97,12.57),(.18,-11.799,1.336),50),
        'tilt':((-8.274,-18.54,12.98),(.1,-5.123,9.47),40),
    }[view]
    cam=scene.camera.copy()
    cam.data=scene.camera.data.copy()
    scene.collection.objects.link(cam)
    cam.data.dof.use_dof=False
    cam.data.lens=mm
    cam.location=loc
    cam.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
    scene.camera=cam
    return cam
gpu=device()
for view in sequence:
    scene=album[0 if mode=='detail' else int(view)-1]
    bpy.context.window.scene=scene
    scene.cycles.device=gpu
    if mode in ('full','stage'):
        assert scene.camera.name[:2]==view.zfill(2)
        path=outdir/(scene.camera.name+'.png')
        assert not path.exists(),path
    else:
        path=TMP/(prefix+view+'.png')
        if mode=='detail':
            detail(scene,view)
            ratio=.774
        else:
            ratio=scene.render.resolution_y/scene.render.resolution_x
        scene.render.resolution_x=width
        scene.render.resolution_y=round(width*ratio)
        scene.cycles.samples=samples
        scene.cycles.adaptive_min_samples=min(8,samples)
        scene.cycles.adaptive_threshold=.052 if samples<40 else .021
    scene.render.filepath=str(path)
    print('Rendering',scene.name,scene.camera.name,path,scene.render.resolution_x,scene.render.resolution_y,scene.cycles.samples,flush=True)
    t0=time.monotonic()
    result=bpy.ops.render.render(scene=scene.name,write_still=True)
    assert 'FINISHED' in result and path.exists() and path.stat().st_size>1024
    print('Finished',view,path.stat().st_size,'bytes in',round(time.monotonic()-t0,2),'sec',flush=True)
