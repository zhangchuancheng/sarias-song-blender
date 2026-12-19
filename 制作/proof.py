"""Read back the delivered scene from disk, check shared data and camera settings."""
import os
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V
from math import isfinite
from collections import Counter
TMP=Path(os.environ.get('SARIA_TEMP',str(Path(__file__).resolve().parent)))
views=sorted(bpy.data.scenes,key=lambda s:s.name)
hero=views[0]
print('Blender',bpy.app.version_string,'asset',bpy.data.filepath,'opened',bpy.context.scene.name)
print('Cameras',len(bpy.data.cameras),'objects',len(bpy.data.objects),'materials',len(bpy.data.materials),'collections',len(bpy.data.collections))
print('Polycount',sum(len(m.polygons) for m in bpy.data.meshes if m.users),'base faces.',len(bpy.data.meshes),'meshes')
print('Dependencies',bpy.utils.blend_paths(absolute=True,packed=False))
print('Scenes',[(q.name,q.camera.name) for q in views])
assert bpy.context.scene==hero
assert len(views)==6 and len(bpy.data.cameras)==6
assert not bpy.utils.blend_paths(absolute=True,packed=False)
assert not bpy.data.libraries
assert all(t.name.endswith('森林圣域') and not t.use_module for t in bpy.data.texts)
assert all(o.type!='MESH' or o.data.color_attributes.active_color is not None for o in hero.objects)
assert len({q.compositing_node_group for q in views})==6
assert hero.objects.get('萨莉亚 | 整体位移')
assert hero.objects.get('陶笛 · 唇间风道与音室').parent==hero.objects.get('萨莉亚 | 整体位移')
assert all(isfinite(k) for o in hero.objects for c in o.matrix_world for k in c)
print('3D viewport')
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        sp=a.spaces.active
        print(sp.region_3d.view_perspective,sp.shading.type,sp.shading.color_type,sp.overlay.show_overlays,sp.camera,sp.region_3d.view_camera_zoom)
        assert sp.region_3d.view_perspective=='CAMERA'
        assert sp.shading.color_type=='VERTEX' and not sp.overlay.show_overlays
hero_objects=set(hero.objects)
dims=[(3200,4000),(3840,2160),(3200,4000),(3840,2160),(3200,3200),(3200,4000)]
def viewcheck(i,q):
    bpy.context.window.scene=q
    layer=q.view_layers[0];layer.update()
    print('Checking',q.name,'camera',q.camera.name,'layer',len(layer.objects),'samples',q.cycles.samples,'denoise',q.cycles.denoiser,'path',q.render.filepath,flush=True)
    assert q.render.filepath.replace(os.sep,'/')=='//成片/'+q.camera.name+'.png'
    assert q.render.resolution_percentage==100 and (q.render.resolution_x,q.render.resolution_y)==dims[i]
    assert q.render.image_settings.color_depth=='16' and q.render.image_settings.file_format=='PNG'
    assert q.render.engine=='CYCLES' and q.cycles.samples>=256 and q.cycles.use_adaptive_sampling
    assert q.cycles.use_denoising and q.cycles.denoiser=='OPENIMAGEDENOISE'
    assert q.camera.name.startswith('%02d-'%(i+1))
    assert set(q.objects)==hero_objects
    t=q.compositing_node_group
    n=next(n for n in t.nodes if n.bl_idname=='CompositorNodeRLayers')
    print('Compositor',t.name,n.scene.name,n.layer)
    assert n.scene==q and n.layer==layer.name
    assert any(k.bl_idname=='CompositorNodeGlare' for k in t.nodes)
    for col,visible in [('蓝眸 · 凝神',i in (1,2)),('合眼 · 听歌',i not in (1,2)),('13 · ',i in (1,3)),('14 · ',i==3)]:
        c=next(c for c in bpy.data.collections if c.name.startswith(col))
        assert not(c.hide_viewport or c.hide_render)
        assert all((o.name in layer.objects)==visible for o in c.all_objects),(col,visible)
    for ob in layer.objects:
        if ob.type=='MESH' and ob.display_type=='WIRE':
            assert ob.hide_get(view_layer=layer) and not ob.hide_render,(ob.name,ob.hide_get(view_layer=layer))
    for obj in ('萨莉亚 | 整体位移','妖精陶笛 · 一体成形的吹嘴与陶腔','右手 · 食指','左手 · 中指','听歌的妖精'):
        assert obj in layer.objects
    # Check the framing of the head, both wrists and flute. The plinth cameras
    # should see the entire display, including the extremities of the crown.
    keyparts=['妖精陶笛 · 一体成形的吹嘴与陶腔','右手 · 连指底与掌骨','左手 · 连指底与掌骨','主刘海 · 弦月','萨莉亚 · 面型与手绘肤色','萤玉']
    if i not in (1,3):keyparts+=['绒面防滑底','胡桃木 · 回转车制','石碑 · 绿片岩']
    points=[]
    for obj in keyparts:
        ob=q.objects[obj]
        points.extend(world_to_camera_view(q,q.camera,ob.matrix_world@v.co) for v in ob.data.vertices[:][::max(1,len(ob.data.vertices)//300)])
    bounds=[round(k([p[j] for p in points]),4) for j in (0,1) for k in (min,max)]
    print('Projection bounds (selected subjects)',bounds)
    assert min(bounds)>.0 and max(bounds)<1.
for i,q in enumerate(views):viewcheck(i,q)
bpy.context.window.scene=hero
bpy.context.view_layer.update()
print('File validated. All views share one figure and one set of woodland geometry.',flush=True)
if args and args[0]=='bench':
    for a in args[2:]:
        q=views[int(a)-1];bpy.context.window.scene=q
        # Workbench final renders normally include objects hidden in the
        # viewport. Apply per-layer visibility when emulating the solid view.
        for ob in q.view_layers[0].objects:
            if ob.type=='MESH':ob.hide_render=ob.hide_get(view_layer=q.view_layers[0])
        q.render.engine='BLENDER_WORKBENCH'
        q.render.use_compositing=False
        q.view_settings.view_transform='Standard'
        q.view_settings.look='None'
        q.render.resolution_percentage=29
        q.render.image_settings.color_depth='8'
        q.render.filepath=str(TMP/(args[1]+a+'.png'))
        print('Workbench',q.name,q.display.shading.color_type,flush=True)
        assert 'FINISHED' in bpy.ops.render.render(scene=q.name,write_still=True)
