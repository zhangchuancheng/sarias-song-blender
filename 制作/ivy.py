"""Fit climbing vines and epiphytes directly to the bent bark and root flares."""
def creepers():
    R.seed(5202)
    group(trees+'/05 · Ivy | 藤与附生叶')
    bpy.context.view_layer.update()
    parts=[o for o in scene.objects if o.type=='MESH' and o.name.startswith(('左古树','右古树','古树 · 横柯','盘根','细根','细杈','缠墙的根'))]
    blocked=tree_skin(parts+[o for o in scene.objects if o.name.startswith(('蜜色层孔菌','菌托','菌纹'))])
    vines=Batch();orchids=Batch()
    count=[0,0,0]
    def frond(b,p,t,normal,w,m,wide,bank,collider=blocked,result=count):
        # Keep the petiole, the folded blade and the midrib outside the wood.
        # If a fork blocks the first attempt, lift the tip before shortening it.
        for j,(reach,rise) in enumerate(((1.,.0),(.951,.39),(.702,.71))):
            h=w*reach
            d=unit(t+normal*rise)
            x=p+d*(h*.113)+normal*(h*.107)
            y=x+d*h
            start=len(b.v);f0=len(b.f);b0=len(b.blades)
            b.pipe([p,(p+x)*.5+normal*(.023*h),x],[.032*w,.027*w,.018*w],slim,6)
            leaf(b,x,y,h*wide,m,normal,bow=.137*h,fold=.216,roll=bank,vein=leafhi[2],shape=.74,steps=8)
            v=b.v[start:];fs=[tuple(i-start for i in f) for f in b.f[f0:]]
            if not collider.overlap(BVHTree.FromPolygons(v,fs)):
                result[0]+=1;result[1]+=int(j>0)
                return
            del b.v[start:];del b.f[f0:];del b.idx[f0:];del b.blades[b0:]
        result[2]+=1
    starts=[[5.0383,3.7846,1.6681,3.4907],[2.3850,1.5132,.8138,1.3758]]
    for j,(ps,ws) in enumerate(trunks[:14]):
        main=j<2
        if main:
            side='左古树' if j==0 else '右古树'
            owned=[o for o in parts if o.name.startswith(side) or
                   (o.name.startswith('盘根') and (o.data.vertices[0].co.x<0)==(j==0))]
        else:
            suffix='.%03d'%(j-2) if j>2 else ''
            owned=[bpy.data.objects['古树 · 横柯'+suffix],bpy.data.objects['古树 · 横柯 · 隆起纹与沟槽'+suffix]]
        skin=tree_skin(owned)
        pts=cv(ps,24);rr=scalars(ws,len(pts),24,False)
        axes=list(frames(pts,X))
        def bark(i,a):
            u,v,t=axes[i]
            n=V((cos(a),sin(a),0)) if main else u*cos(a)+v*sin(a)
            c=pts[i];r=rr[i]
            reach=r*1.283+(1.623 if main and c.z<9.5 else .144)
            hit,n0,_,_=skin.ray_cast(c+n*reach,-n,reach+.18)
            if hit is None:return c,n,r
            return c,n,max(r*.85,(hit-c).dot(n))
        for k,angle in enumerate(starts[j] if main else [U(0,tau)]):
            profile=[];radii=[]
            for i in range(len(pts)):
                z=pts[i].z
                if main and (z<3.312+k*.291 or z>26.455):continue
                if rr[i]<.228:continue
                t=i/(len(pts)+5)
                phase=angle+3.417*pi*t+.316*sin(t*15)
                profile.append(bark(i,phase))
                radii.append((.143 if main else .068)*(1-.95*t)**.621)
            if len(profile)<6:continue
            # An envelope with bounded slope bridges very narrow crevices.
            D=[r for _,_,r in profile]
            for order,inc in ((range(1,len(D)),1),(range(len(D)-2,-1,-1),-1)):
                for i in order:
                    a,b,_=profile[i];c,d,_=profile[i-inc]
                    slope=.492*((a-c).length+(b-d).length*D[i])
                    D[i]=max(D[i],D[i-inc]-slope)
            path=[];normals=[]
            for i,(c,n,r) in enumerate(profile):
                h=D[i]
                if 0<i<len(D)-1:h=max(h-.009,(D[i-1]+D[i]*4+D[i+1])/6)
                shift=radii[i]*.735
                if i in (0,len(D)-1):
                    h=r
                    shift=-radii[i]*1.47
                    radii[i]*=.51
                path.append(c+n*(h+shift))
                normals.append(n)
            vines.pipe(path,radii,slim,9)
            since=0.;nextleaf=.185;turn=1
            for i in range(1,len(path)-1):
                p=path[i];n=normals[i];r=radii[i]
                since+=(p-path[i-1]).length
                if since<nextleaf:continue
                since=0.;nextleaf=U(.18,.349) if main else U(.174,.344)
                tang=unit(path[i+1]-path[i-1])
                lat=unit(tang.cross(n));turn*=-1
                if i%37==7 and r>.042:
                    pad(vines,p-n*r*.63,min(.886,rr[min(i+18,len(rr)-1)]*.357),R.choice(mosses),n,size=.31)
                if R.random()<.124:continue
                size=(.385+r*2.96)*U(.718,1.242)
                d=unit(lat*turn*U(.57,1.)+n*U(.112,.38)-Z*U(.18,.861))
                frond(vines,p+n*r*.86,d,n,size,R.choice(leafmid),U(.299,.398),U(-.681,.617))
        if not main:continue
        # Sympatric epiphyte fans nest in the grooves, facing out and up.
        clusters=[(7.331,-.738,.81),(12.53,-2.42,.691),(8.353,2.571,1.132),(16.62,1.189,.837),(21.758,-1.782,.84)]
        if j:clusters=[(7.109,-2.067,1.002),(6.907,-.22,.889),(9.674,1.707,.982),(14.927,2.812,.892),(18.63,-1.847,.799)]
        for z,a,r in clusters:
            i=min(range(len(pts)),key=lambda i:abs(z-pts[i].z))
            c,n,w=bark(i,a);p=c+n*w
            pad(orchids,p,.437*r,R.choice(mosses),n,size=.447)
            cross=unit(Z.cross(n))
            for k in range(9):
                s=k/4-1
                t=unit(n*U(.362,.972)+cross*s*1.38+Z*U(.86,1.49)*(1-.73*abs(s)))
                frond(orchids,p+n*.116*r,t,n,r*U(1.156,1.761),R.choice(leafmid),U(.158,.237),U(-.593,.53))
    vines.finish('攀援 · 青藤')
    orchids.finish('附生兰 · 树上花园')
    print('Bark clear leaves, curved to fit, suppressed at blocked forks',count,flush=True)
    cliff_drapes(frond)

def cliff_drapes(frond):
    group('06 · Terrain | 林地与石路/02 · Outcrop | 岩层')
    b=Batch();counts=[0,0,0]
    dg=bpy.context.evaluated_depsgraph_get()
    rock=bpy.data.objects['切面 · 板岩与碎石'].evaluated_get(dg)
    solid=tree_skin([rock,bpy.data.objects['断面 · 岩生藓']])
    anchors=0
    for seq,(ps,n,w,leafset) in enumerate(cliff_sites):
        side=Z.cross(n)
        top=solid.ray_cast(n*17.18+Z*12,-Z,14.)[0]
        if top is None:continue
        y0=top.z+.021;dy=max(.63,y0-max(-.154,ps[-1].z))
        axis=[];rays=[]
        for i,x in enumerate(ps):
            p=side*side.dot(x)+Z*(y0-dy*i/(len(ps)-1))
            projected=[17.263]
            for lateral,rise in [(0.,0.),(.115,.092),(-.115,-.084),(0.,-.196)]:
                point=solid.ray_cast(p+side*lateral+Z*rise+n*19.75,-n,2.84)[0]
                if point is not None:projected.append(n.dot(point))
            axis.append(p)
            rays.append(max(projected)+.057)
        # Gravity pulls the strand over the convex envelope of the ledge.
        # It can round a corner but cannot follow a recessed rock joint.
        for i in range(len(rays)-2,-1,-1):rays[i]=max(rays[i],rays[i+1]-.058)
        for i in range(1,len(rays)):rays[i]=max(rays[i],rays[i-1]-.034)
        chain=[p+n*r for p,r in zip(axis,rays)]
        shoulder=top.lerp(chain[0],.61)+Z*.092
        pts=[top-Z*.102,top+Z*.047,shoulder]+chain
        radii=[.064*w,.079*w,.09*w]+[w*.089*(1-.89*i/(len(chain)-1)) for i in range(len(chain))]
        b.pipe(pts,radii,slim,n=7,k=3)
        anchors+=1
        for k,(v,a,shade) in enumerate(leafset):
            if not k:continue
            bank=side.dot(v);bend=(1 if (seq+k)%2 else -1)
            growth=unit(n*.18+side*(.691*bend+.196*bank)-Z*.872)
            frond(b,chain[k]+n*radii[k+3]*.74,growth,n,a*.941,shade,.393,bank*.62,solid,counts)
    assert anchors==len(cliff_sites),(anchors,len(cliff_sites))
    b.finish('断面 · 垂挂的藤蔓')
    print('Cliff stems',anchors,'clear leaves, curved to fit, blocked',counts,flush=True)
creepers()
