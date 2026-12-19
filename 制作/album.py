"""One linked model, six independent shots. The saved file has no script dependency."""
def color_preview(m):
    if not len(m.vertices) or not m.materials:return
    a=m.color_attributes
    if a:
        a.active_color=a.get('Paint') or a[0]
        return
    colors=np.array([tuple(q.diffuse_color) if q else (.1,.1,.1,1.) for q in m.materials],dtype=np.float32)
    if len(colors)==1:
        ca=a.new(name='预览色',type='BYTE_COLOR',domain='POINT')
        arr=np.tile(colors[0],len(m.vertices))
    else:
        ca=a.new(name='预览色',type='BYTE_COLOR',domain='CORNER')
        indices=np.empty(len(m.polygons),np.int32);counts=np.empty_like(indices)
        m.polygons.foreach_get('material_index',indices)
        m.polygons.foreach_get('loop_total',counts)
        arr=np.repeat(colors[indices],counts,axis=0).ravel()
    ca.data.foreach_set('color',arr)
    a.active_color=ca
def layer_of(layer,col):
    if layer.collection==col:return layer
    for child in layer.children:
        q=layer_of(child,col)
        if q is not None:return q
    return None
def light_table(sh):
    sh.light='STUDIO';sh.studio_light='paint.sl'
    sh.color_type='VERTEX'
    sh.show_cavity=True;sh.cavity_type='BOTH'
    sh.cavity_ridge_factor=.295;sh.cavity_valley_factor=.561
    sh.curvature_ridge_factor=.344;sh.curvature_valley_factor=.533
    sh.show_specular_highlight=True;sh.show_shadows=False
    sh.show_object_outline=False
    sh.background_type='VIEWPORT';sh.background_color=(.021,.055,.059)
def layout():
    bpy.context.window.scene=scene
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            sp=area.spaces.active
            sp.overlay.show_overlays=False;sp.shading.type='SOLID'
            sp.clip_start=.01;sp.clip_end=1200;sp.lens=64
            sp.use_local_camera=False;sp.camera=cams[0]
            light_table(sp.shading)
            r=sp.region_3d
            r.view_location=(.53,0,12.378);r.view_distance=72.
            r.view_rotation=cams[0].matrix_world.to_quaternion()
            r.view_perspective='CAMERA'
            r.view_camera_offset=(0,0);r.view_camera_zoom=-4.1
    for c in scene.collection.children:
        i=int(c.name[:2])
        c.color_tag='COLOR_%02d'%([4,2,3,4,6,3,4,5,2,5,3,6,8,8][i-1])
def scene_views():
    bpy.context.view_layer.objects.active=None
    for c in [open_grp,rest_grp,distant_grove,foreground]:
        c.hide_viewport=False;c.hide_render=False
    for o in scene.objects:
        if o.select_get():o.select_set(False)
    for me in bpy.data.meshes:
        if me.users:color_preview(me)
    bpy.context.view_layer.update()
    figure['说明']='整个人物、双手及陶笛的共同父级。雕像以树桩座面为原点。'
    instrument['说明']='静态吹奏姿势。手指和吹嘴已与音孔、双唇对齐。'
    views=[scene]+[scene.copy() for i in range(5)]
    q0=scene.compositing_node_group
    for i,q in enumerate(views):
        layer=q.view_layers[0]
        q.camera=cams[i]
        q.name=camSpec[i][0]+(' · 合眼' if i in (0,3,4,5) else ' · 蓝眸')
        q.frame_start=1;q.frame_end=1
        q.render.filepath='//成片/'+camSpec[i][0]+'.png'
        q.render.resolution_percentage=100
        q.render.resolution_x,q.render.resolution_y=camSpec[i][-2:]
        q.render.image_settings.file_format='PNG'
        q.render.image_settings.color_mode='RGB'
        q.render.image_settings.color_depth='16'
        q.render.image_settings.compression=28
        q.cycles.use_adaptive_sampling=True
        q.cycles.adaptive_threshold=.0128 if i in (1,3) else .0165
        q.cycles.adaptive_min_samples=32 if i in (1,3) else 24
        q.cycles.samples=max(256,samples) if i not in (1,3) else max(384,samples)
        q.cycles.use_denoising=True
        q.cycles.denoiser='OPENIMAGEDENOISE'
        q.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
        q.cycles.denoising_prefilter='ACCURATE'
        q.render.use_compositing=True
        if i:q.compositing_node_group=q0.copy()
        g=q.compositing_node_group
        g.name='%02d · 林间光晕'%(i+1)
        for n in g.nodes:
            if n.bl_idname=='CompositorNodeRLayers':
                n.scene=q;n.layer=layer.name
        for c,selected in [(open_grp,i in (1,2)),(rest_grp,i not in (1,2)),(distant_grove,i in (1,3)),(foreground,i==3)]:
            layer_of(layer.layer_collection,c).exclude=not selected
        light_table(q.display.shading)
        q.display.render_aa='16';q.display.viewport_aa='FXAA'
        layer.update()
        # The camera sweep and the fog enclose the object. Stow their guides
        # per view layer so a sculpting viewport never opens inside a hull.
        for ob in layer.objects:
            if ob.type=='MESH' and ob.display_type=='WIRE':ob.hide_set(True,view_layer=layer)
        layer.update()
        print('Shot:',q.name,q.camera.name,layer.name,len(layer.objects),q.render.filepath,flush=True)
    layout()
    return views
views=scene_views()
note=bpy.data.texts.new('请先读我 · 森林圣域')
note.write("""森林圣域  ·  萨莉亚之歌
Sacred Forest Meadow     /     Saria’s Song

用 Blender 顶栏的场景下拉框切换六个镜头。按 F12 可渲染当前镜头。
01    收藏品全景        3200 × 4000        合眼
02    萨莉亚特写        3840 × 2160        蓝眸
03    森林侧景          3200 × 4000        蓝眸
04    林间的陶笛声      3840 × 2160        合眼
05    俯视全景          3200 × 3200        合眼
06    背面展示          3200 × 4000        合眼

六个场景共用同一套立体模型。修改其中一处几何或材质，会同步改变其他场景。
若需要单独调某个视角，请先切换到相应场景，再移动该场景的相机。

01 · Saria 下的「萨莉亚 | 整体位移」控制整个人物与陶笛。
面容集合中有「蓝眸 · 凝神」和「合眼 · 听歌」两套眼部造型。
在各自视图层中用复选框选用其中一套。
02 · Ocarina 包含中空陶腔、弯曲的风道、发音窗和十二个音孔。笛尾两点是穿绳孔。\n按静态雕像设计，未进行声学校音。
13 和 14 只给特写或低机位增加远林与前景，不改变收藏底座。
「摄影棚」「透过空气的阳光」「远山」三个辅助物体在实体视图中默认收起，渲染时自动启用。\n实体视图用颜色属性预览。丝发光泽、针织纹理、景深、光雾以 Cycles 渲染为准。
单位为厘米。材质与铭文均在文件内，打开文件不需要外部脚本。
""")
bpy.context.window.scene=scene
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
print('Dependencies',bpy.utils.blend_paths(absolute=True,packed=False))
dest=TMP/(label+'.blend')
assert dest.parent==TMP and not dest.exists()
assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
print('Saved',dest, dest.stat().st_size,flush=True)
