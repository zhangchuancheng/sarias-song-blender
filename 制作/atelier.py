# Camera definitions. Every delivered image uses actual scene geometry.
studio={
'gate':((16,-27,19),(3,8,11),65),
'bay':((-11,-30,8),(-5,-7,2),69),
'stump':((3,-42,18),(0,-2,7.96),73),
'profile':((32,-28,15),(0,-2,7.88),79),
'low':((1,-31,6.2),(0,-3,8.12),52),
'full':((1,-82,35.2),(0,0,12.3),58),
'plan':((0,-9,88),(0,0,4),66),
'detail':((-12,-27,12.8),(-.22,-4.7,10.23),58),
'belt':((0,-47,4.2),(.0,-18.0,-1.5),56),
'back':((-25,75,39),(0,0,11),58)
}
if mode=='studio':
    sky('def2ff',.46,'2a3f42')
    lamp('柔光',(-18,-24,32),(0,0,10),13200,'ffe0b9',16)
    lamp('水色补光',(16,-20,14),(0,0,9),6560,'c1e6ff',17)
    lamp('金边',(10,12,26),(0,-1,10),23400,'ffeba4',9)
    for view in args[4:]:
        loc,tar,lens=studio[view]
        draw(camera(view,loc,tar,lens),TMP/(label+view+'.png'),width,width,samples)

if mode in ['light','save','album']:
    extend('sunlight')
    extend('horizon')
    print(len(scene.objects),'objects',sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH'),'polygons.')
    if mode=='album':extend('album')
    if mode=='save':
        scene.camera=cams[0]
        scene.render.resolution_x=3200;scene.render.resolution_y=4000
        scene.cycles.samples=256;scene.cycles.adaptive_threshold=.015
        scene.render.filepath='//'+camSpec[0][0]+'.png'
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(TMP/(label+'.blend')),compress=True)
    for view in args[4:]:
        i=int(view)-1
        atmosphere_on(i)
        if not label.endswith('c'):expression(i in (0,3,4,5))
        draw(cams[i],TMP/(label+view+'.png'),width,round(width*camSpec[i][-1]/camSpec[i][-2]),samples)
