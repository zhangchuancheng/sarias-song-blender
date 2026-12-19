"""Carve an actual sound chamber, windway, window, and separate cord passage.
The shape is for a sculpture; no acoustic tuning is assumed.
"""
def ceramic_cut(body,bit,ma):
    d=bit.data
    d.materials.clear()
    for m in body.data.materials:d.materials.append(m)
    bm=bmesh.new();bm.from_mesh(d)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    for f in bm.faces:f.material_index=ma
    bm.to_mesh(d);bm.free()
    mod=body.modifiers.new('修坯 · '+bit.name,'BOOLEAN')
    mod.object=bit;mod.operation='DIFFERENCE';mod.solver='EXACT'
    bpy.context.view_layer.update()
    with bpy.context.temp_override(object=body,active_object=body):
        assert 'FINISHED' in bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(bit,do_unlink=True)
    bpy.data.meshes.remove(d)
def open_soundbox(body):
    bm=bmesh.new();bm.from_mesh(body.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(body.data);bm.free()
    body.data.materials.append(cavity)
    body.data.materials.append(mat('陶笛 · 孔壁','a36332',.583,bump=(81,.003,.16)))
    # A sealed, rounded chamber ends before the lanyard bore in the pointed tail.
    xs=[-1.197,-1.191,-1.173,-1.141,-1.083,-.997]+list(np.linspace(-.923,1.197,77))+[1.254,1.307,1.34,1.357,1.363]
    def inner(x):
        d,h,m=slices(chamber,x)
        k=np.interp(x,[-1.197,-1.191,-1.173,-1.141,-1.083,-.997,-.757,.816,1.197,1.254,1.307,1.34,1.357,1.363],
          [.026,.248,.448,.625,.714,.756,.787,.794,.739,.705,.636,.503,.306,.029])
        return [(x,-k*d*cos(a),m+k*h*sin(a)) for a in (tau*j/92 for j in range(92))]
    form=rings('共鸣室内模',[inner(x) for x in xs],None,rev=True)
    ceramic_cut(body,form,1)
    # Air leaves the slit, crosses this window and meets a bevel.
    section=[(.328,.221),(.742,.221),(.742,-.207),(.447,-.043),(.328,-.052)]
    tool=rings('发音窗与切边',[[(x,y,z) for y,z in section] for x in (.067,.325)],None,smooth=False)
    ceramic_cut(body,tool,2)
    drill=bmesh.new()
    for x,ang,r,h in r_keys+l_keys+thumbs+subholes:
        p=skin_at(x,rad(ang));n=oca_normal(x,rad(ang))
        frame=tr(p-.047*n)@n.to_track_quat('Z','Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(drill,cap_ends=True,cap_tris=False,segments=40,radius1=r*.954,radius2=r*1.024,depth=.365,matrix=frame)
    cd=bpy.data.meshes.new('指孔加工')
    for f in drill.faces:f.smooth=len(f.verts)==4
    drill.to_mesh(cd);drill.free()
    ceramic_cut(body,link(bpy.data.objects.new('指孔与副孔',cd)),2)
    # The small pair at the tip belongs to a single arched cord passage.
    a,b=[skin_at(x,rad(ang)) for x,ang,r,h in eyelets]
    n1,n2=[oca_normal(x,rad(ang)) for x,ang,r,h in eyelets]
    hole=tube('挂绳孔',[a+.077*n1,a,a-.09*n1,V((-1.431,-.041,.004)),V((-1.341,-.052,.022)),b-.097*n2,b,b+.069*n2],
             [.037,.036,.035,.034,.038,.043,.046,.047],None,n=26,k=5,up=Z)
    ceramic_cut(body,hole,1)
    bm=bmesh.new();bm.from_mesh(body.data)
    defects=[e for e in bm.edges if not e.is_manifold or not e.is_contiguous]
    euler=len(bm.verts)-len(bm.edges)+len(bm.faces)
    print('Soundbox:',len(bm.verts),'vertices, volume',bm.calc_volume(),'defects',len(defects),'Euler',euler)
    bm.free()
    bevel(body,.0078,3,37)
