def device():
    scene.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for backend in ['OPTIX','CUDA']:
        try:
            prefs.compute_device_type=backend;prefs.refresh_devices()
            ds=[d for d in prefs.devices if d.type==backend]
            if not ds:continue
            for d in prefs.devices:d.use=(d.type==backend)
            scene.cycles.device='GPU'
            print("Cycles",backend,[d.name for d in ds]);break
        except Exception as e:print("backend",e)
    else:scene.cycles.device='CPU'
    scene.cycles.use_denoising=True
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.cycles.max_bounces=7
    scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=3
    scene.cycles.transparent_max_bounces=14
    scene.cycles.sample_clamp_indirect=4
    scene.cycles.use_adaptive_sampling=True
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.image_settings.compression=18
def camera(label,loc,target,lens,fstop=0,focus=None):
    group('12 · Cameras | 镜头')
    c=bpy.data.cameras.new(label);o=link(bpy.data.objects.new(label,c),tr(loc)@(V(target)-V(loc)).to_track_quat('-Z','Y').to_matrix().to_4x4())
    c.lens=lens;c.sensor_width=36;c.clip_start=.1;c.clip_end=800
    c.display_size=1.0;c.passepartout_alpha=1
    if fstop:
        c.dof.use_dof=True;c.dof.aperture_fstop=fstop;c.dof.aperture_blades=9
        c.dof.focus_distance=(V(focus or target)-V(loc)).dot((V(target)-V(loc)).normalized())
    return o
def lamp(label,loc,target,power,c,size,kind='AREA',angle=35,blend=.5):
    group('11 · Lights | 灯光')
    l=bpy.data.lights.new(label,kind)
    o=link(bpy.data.objects.new(label,l),tr(loc)@(V(target)-V(loc)).to_track_quat('-Z','Y').to_matrix().to_4x4())
    l.energy=power;l.color=col(c)[:3]
    if kind=='AREA':l.shape='DISK';l.size=size
    elif kind=='SUN':l.angle=rad(size)
    else:
        l.shadow_soft_size=size
        if kind=='SPOT':l.spot_size=rad(angle);l.spot_blend=blend
    return o
def sky(c='cfebff',strength=.48,bg='404c50'):
    w=bpy.data.worlds.new('天光');scene.world=w;w.use_nodes=True
    t=w.node_tree;n=t.nodes.get('Background');n.inputs[0].default_value=col(c);n.inputs[1].default_value=strength
    l=node(t,'ShaderNodeLightPath',-550,400);b=node(t,'ShaderNodeBackground',-120,-260)
    b.inputs[0].default_value=col(bg);m=node(t,'ShaderNodeMixShader',180,220)
    t.links.new(l.outputs[0],m.inputs[0]);t.links.new(n.outputs[0],m.inputs[1]);t.links.new(b.outputs[0],m.inputs[2])
    o=t.nodes.get('World Output');o.location=(460,240);t.links.new(m.outputs[0],o.inputs[0])
def draw(cam,path,w,h,samples):
    scene.camera=cam;scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.cycles.samples=samples;scene.cycles.adaptive_threshold=.055 if samples<40 else .016
    scene.render.filepath=str(path)
    print('Render:',cam.name,path,w,h,samples,flush=True)
    start=time.monotonic()
    bpy.ops.render.render(write_still=True)
    print('Saved',path,'in',round(time.monotonic()-start,2),'s',flush=True)
def booth():
    sky('d9eeff',.321,'ffffff')
    lamp('蜜糖柔光',(-8.5,-11.77,16.3),(0,0,6),2165,'fff8f2',7.47)
    lamp('溪水补光',(8,-10,9),(0,0,6),1156,'f6f6fd',11.34)
    lamp('边光',(4,6,15),(0,-1,5),1913,'fffefa',5.8)
    lamp('顶光',(-6,2,13),(0,0,6),698,'f3faff',4.9)
    scene.world.node_tree.nodes.get('Background.001').inputs[1].default_value=3.61
    scene.view_settings.view_transform='Khronos PBR Neutral'
    scene.view_settings.look='None'
    scene.view_settings.exposure=-.181
    lamp('正面柔光',(0,-18,4.192),(0,-1,5),1660,'fff4f0',11.83)
