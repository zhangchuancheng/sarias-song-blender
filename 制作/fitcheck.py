"""Geometry audit. All distances in mm. This script is only run during construction."""
from mathutils.bvhtree import BVHTree
def test_fit():
    bpy.context.view_layer.update()
    dd=flute.inverted()@seat.inverted()
    def xyz(o):
        matrix=dd@o.matrix_world
        return [matrix@v.co for v in o.data.vertices]
    def surface(o):return BVHTree.FromPolygons(xyz(o),[list(p.vertices) for p in o.data.polygons])
    def separation(verts,bvh):
        values=[]
        for j,u in enumerate(verts):
            p,n,f,d=bvh.find_nearest(u)
            if (u-p).dot(n)<0:
                # At a sharp rim, use the first exit ray instead of just the
                # normal of one of the neighbouring polygons.
                r=V((.0583,.246,.968))
                q,n1,g,t=bvh.ray_cast(u,r)
                if n1 is not None and n1.dot(r)>0:d=-d
            values.append(d)
        return np.array(values)*10
    N=96
    cloud=[[skin_at(x,-tau*j/N) for j in range(N)] for x in np.linspace(-1.871,1.444,134)]
    shell=BVHTree.FromPolygons([p for r in cloud for p in r],grid(len(cloud),N))
    oc=surface(ceramic)
    bvs=[surface(f) for f in fingers]
    glove=[o for o in scene.objects if '掌骨' in o.name or '连指底' in o.name or '虎口' in o.name]
    g0=[surface(z) for z in glove]
    print('---------- CONTACT STUDY (mm) ----------')
    for k,obj in enumerate(fingers):
        vs=xyz(obj);nail=bpy.data.objects[obj.name+' · 指甲']
        pad,p,t,n,lift,r=pads[obj.name]
        d=separation(vs,shell);j=int(d.argmin());u=vs[j]
        dist,seated=separation(vs,oc),separation(xyz(nail),bvs[k])
        info=[]
        for m in range(k):
            if k//5!=m//5:continue
            q=separation(vs,bvs[m])
            if min(q)<.12:info.append((fingers[m].name,round(float(q.min()),3),int(q.argmin()//26)))
        print(obj.name,'surface %+.3f vs expected %.3f at %s, drilled %+.3f, nail %+.3f .. %+.3f, neighbours'%(d.min(),lift*10,tuple(round(x,2) for x in u),dist.min(),seated.min(),seated.max()),info)
        print('   Base signed distance to nearest glove',round(float(min(separation([finger_roots[obj.name]],bvh)[0] for bvh in g0)),3))
    for obj in glove:
        d=separation(xyz(obj),shell);print(obj.name,'ceramic',round(float(d.min()),3),'neg vertices',int((d<0).sum()))
    for obj in scene.objects:
        if obj.name.endswith(('半指皮套',' · 缝边')) or obj.name.startswith('护腕 · 植鞣革'):
            d=separation(xyz(obj),shell)
            if d.min()<.025:print(obj.name,'ceramic',round(float(d.min()),3),int((d<0).sum()))
    bm=bmesh.new();bm.from_mesh(ceramic.data)
    print('Ceramic non-manifold edges',sum(not e.is_manifold for e in bm.edges),'volume',bm.calc_volume())
    bm.free()
    print('----------------------------------------')
test_fit()
extend('lipcheck')
extend('sealcheck')
check_mouth(bpy.data.objects['萨莉亚 · 面型与手绘肤色'],ceramic)
def shell_test():
    bpy.context.view_layer.update()
    for ob in (ceramic,ceramic.evaluated_get(bpy.context.evaluated_depsgraph_get())):
        m=ob.data
        tree=BVHTree.FromPolygons([v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons])
        pairs=tree.overlap(tree)
        intersections=[(k,j) for k,j in pairs if k<j and not (set(m.polygons[k].vertices)&set(m.polygons[j].vertices))]
        bm=bmesh.new();bm.from_mesh(m)
        bad=[e for e in bm.edges if not e.is_manifold or not e.is_contiguous]
        print('SHELL',len(m.vertices),'verts, Euler',len(bm.verts)-len(bm.edges)+len(bm.faces),'bad edges',len(bad),'self overlaps',len(intersections))
        for k,j in intersections[:6]:
            print('intersection',m.polygons[k].center,m.polygons[j].center)
        bm.free()
        z=[]
        for x,ang,r,h in r_keys+l_keys+thumbs+subholes:
            p=skin_at(x,rad(ang));n=oca_normal(x,rad(ang))
            d=tree.ray_cast(p+n*.083,-n,3.)[-1]
            if d is None:z.append('through')
            else:z.append(round(10*d,3))
            assert d is None or d>.392
        print('12 bores, first internal hit (mm)',z)
        # Every centreline segment must lie in air from the lips to the wind exit.
        entry=V(ceramic['风道入口'])
        inner=V(ceramic['风道前段'])
        pts=[entry+(entry-inner).normalized()*.025,entry,inner]
        pts+=[windroot+wind*d+crosswind*t-X*.048 for d,t in [(1.142,.013),(1.044,.035),(.92,.071),(.816,.105),(.725,.133),(.638,.155),(.576,.177),(.516,.203),(.471,.226)]]
        pts+=[V((.194,.497,.128)),V((.194,.486,.079)),V((.194,.357,.056)),V((.194,0.,.056))]
        for a,b in zip(pts,pts[1:]):
            assert tree.ray_cast(a,b-a,(b-a).length)[0] is None,(a,b)
        assert not bad and not intersections and len(m.vertices)-len(m.edges)+len(m.polygons)==-26
        u,v=[skin_at(x,rad(ang)) for x,ang,r,h in eyelets]
        n1,n2=[oca_normal(x,rad(ang)) for x,ang,r,h in eyelets]
        route=cv([u+.077*n1,u,u-.09*n1,V((-1.431,-.041,.004)),V((-1.341,-.052,.022)),v-.097*n2,v,v+.069*n2],5)
        assert not any(tree.ray_cast(a,b-a,(b-a).length)[0] for a,b in zip(route,route[1:]))
        print('Connected airway, separate cord passage. Tone holes passed.')
shell_test()
if len(args)>4 and args[4]=='export':
    export_form(ceramic,TMP/'glaze01',label)
