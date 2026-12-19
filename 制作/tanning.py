"""Fuse glove palms, leather finger loops and thumb webs into a single fitted piece.
The trim and stamped motif remain individually editable."""
from mathutils.bvhtree import BVHTree
def fit_mitten(side,palm,thumb):
    global clay_proxy
    if not 'clay_proxy' in globals():
        N=88
        rows=[[skin_at(x,-tau*j/N) for j in range(N)] for x in np.linspace(-1.871,1.444,152)]
        clay_proxy=BVHTree.FromPolygons([v for row in rows for v in row],grid(len(rows),N))
    tag='左手' if side>0 else '右手'
    patches=[o for o in current.objects if o.name.startswith(tag) and o.name.endswith('半指皮套')]
    base=[V(v) for k,v in finger_roots.items() if k.startswith(tag)]
    palmcenter=(V((1.243,-.301,-.687)) if side>0 else V((-.965,.567,-.034)))
    # The web ends inside the cutting edge of the leather loop. Each digit
    # has its own insertion instead of a flat wall across the knuckles.
    for k,p in enumerate(base):
        l=p.lerp(palmcenter,.571 if k<4 else .481)
        mid=p.lerp(l,.483)
        if side>0 and k<4:mid+=V((.009,-.036,-.03))
        if side<0 and k<4:mid+=V((-.014,.039,0))
        radius=[.142,.155,.151,.122,.162][k]
        patches.append(ball('掌骨 · 指节',p,(radius*1.098,radius*1.072,radius*1.079),hide,flute,N=24))
        patches.append(tube('连接掌骨',[l,mid,p],[radius*1.43,radius*1.28,radius*.94],hide,flute,n=18,k=3))
    patches+=[palm,thumb]
    vertices=[];faces=[]
    for o in patches:
        start=len(vertices);A=flute.inverted()@o.matrix_basis
        vertices.extend([A@v.co for v in o.data.vertices])
        faces.extend([tuple(i+start for i in f.vertices) for f in o.data.polygons])
    mitten=mesh(tag+' · 连指底与掌骨',vertices,faces,hide,flute)
    for o in patches:
        d=o.data;bpy.data.objects.remove(o,do_unlink=True)
        if not d.users:bpy.data.meshes.remove(d)
    bpy.context.view_layer.objects.active=mitten;mitten.select_set(True)
    bpy.context.view_layer.update()
    mitten.data.remesh_voxel_size=.0123
    mitten.data.use_remesh_preserve_volume=True
    with bpy.context.temp_override(object=mitten,active_object=mitten):
        assert 'FINISHED' in bpy.ops.object.voxel_remesh()
    mitten.select_set(False)
    d=mitten.data;bm=bmesh.new();bm.from_mesh(d)
    for j in range(5):
        bmesh.ops.smooth_vert(bm,verts=list(bm.verts),factor=.715,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    for v in bm.verts:
        p,n,idx,dist=clay_proxy.find_nearest(v.co)
        off=(v.co-p).dot(n)
        if off<.015:
            v.co+=n*(.002+.013*exp(-max(0,.015-off)/.013)-off)
    for face in bm.faces:face.smooth=True
    bm.to_mesh(d);bm.free()
    d.materials.clear();d.materials.append(hide);d.update()
    print('Fitted mitt',tag,len(d.vertices),'verts')
    return mitten
