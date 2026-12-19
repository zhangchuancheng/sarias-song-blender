"""Check shallow terminal contact, side relief, windway and mesh integrity."""
def check_mouth(face,fluteBody,strict=True):
    import bpy,bmesh,math
    from mathutils import Vector as V
    from mathutils.bvhtree import BVHTree
    rel=face.matrix_world.inverted()@fluteBody.matrix_world
    tip=rel@V(fluteBody['风道入口'])
    inside=rel@V(fluteBody['风道前段'])
    u,v,w=V((1,0,.007)),V((0,-.335,1)),V((0,1,0))
    tree=bpy.context.evaluated_depsgraph_get()
    body=fluteBody.evaluated_get(tree)
    me=face.data
    points=[p.co.copy() for p in me.vertices]
    fs=[p.vertices[:] for p in me.polygons]
    skin=BVHTree.FromPolygons(points,fs)
    cer=BVHTree.FromPolygons([rel@p.co for p in body.data.vertices],[p.vertices[:] for p in body.data.polygons])
    hits=set(ij[0] for ij in skin.overlap(cer))
    samples=[me.polygons[i].center-tip for i in hits]
    sectors={(p.x>0,p.z>0) for p in samples}
    print('Terminal contacts',len(hits),'quadrants',len(sectors),'lateral / depth / height',[(round(min(q),5),round(max(q),5)) for q in ([p[i] for p in samples] for i in range(3)) if q])
    def clearance(p):
        q,n,k,d=cer.find_nearest(p)
        return 10*d*(-1 if (p-q).dot(n)<0 else 1)
    minimum=min(clearance(p) for p in points if (p-tip).length<.22)
    print('Minimum signed clearance (mm)',round(minimum,5))
    air=[]
    for x in (-.05,0,.05):
        for z in (-.005,0.,.005):
            q=tip+u*x+v*z
            p=inside+u*x+v*z
            d=skin.ray_cast(q-w*.018,w,.22)[3]
            assert not cer.ray_cast(p,q-p,(q-p).length+.003)[0]
            air.append(10*(d-.018) if d else 0)
    print('Open lip depth behind air slot (mm)',[round(d,4) for d in air])
    wings=[]
    for x in (-.115,-.101,.101,.115):
        for z in (-.016,0,.016):
            q=tip+u*x+v*z
            a=skin.ray_cast(q-w*.065,w,.135)[3]
            b=cer.ray_cast(q+w*.065,-w,.135)[3]
            if a is not None and b is not None:wings.append(10*(a+b-.13))
    print('Lateral gap, mm:',[round(d,4) for d in wings])
    def topology(mesh,bvh,indices):
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
        volume=bm.calc_volume(signed=True)
        bm.free()
        clashes=[(i,j) for i,j in bvh.overlap(bvh) if i<j and set(indices[i]).isdisjoint(indices[j])]
        print(mesh.name,'bad edges',bad,'volume',round(volume,6),'overlaps',len(clashes),clashes[:4])
        if strict:assert not bad and not clashes and volume>0.
    topology(me,skin,fs)
    topology(body.data,cer,[p.vertices[:] for p in body.data.polygons])
    if strict:
        assert len(sectors)==4 and hits and max(abs(p.x) for p in samples)<.092
        assert min(air)>.22
        assert len(wings)==12 and min(wings)>.025
        assert minimum>-.045
        assert not any(o.name.startswith(('上唇','下唇','唇隙')) for o in bpy.context.scene.objects)
