from mathutils.bvhtree import BVHTree
def tree_skin(objects):
    verts=[];polys=[]
    for obj in objects:
        off=len(verts)
        verts.extend(obj.matrix_world@v.co for v in obj.data.vertices)
        polys.extend(tuple(i+off for i in f.vertices) for f in obj.data.polygons)
    return BVHTree.FromPolygons(verts,polys)

R.seed(1971)
floorveg='07 · Understory | 林下生境'
cliff_sites=[]
accents='08 · Details | 森林来客'
def pad(buf,p,r,m,uz=Z,size=.43,detail=True):
    # moss cushions. The boundary has its own lobes, and a few taller fronds.
    w=unit(uz);u=unit(w.cross(Y if abs(w.dot(Y))<.9 else Z));v=w.cross(u)
    a=U(.67,1.19);b=U(.69,1.24);l=U(0,tau);N=14
    vs=[]
    for t,h in [(.78,-.34),(.972,.01),(.832,.57),(.537,.856),(.197,.993)]:
        for j,(x,y) in enumerate(polar(N)):
            d=t*(1+.118*sin(j*1.846+l)+.063*sin(j*3+l))
            vs.append(p+r*((a*u*x+b*v*y)*d+w*size*h*(1+.109*sin(j*.83+l))))
    buf.add(vs,grid(5,N),m)
    if detail:
        for i in range(int(r*12+2)):
            x,y,_=in_disk(.84)
            st=p+(u*a*x+v*b*y)*r+w*(r*size*sqrt(1.-x*x-y*y)*.895)
            buf.dot(st,U(.062,.182)*r,R.choice([m,m,m,R.choice(mosses)]),6,(1,1,.847))
def rock(buf,p,s,m):
    x,y,z=s;t=U(.032,.284);N=R.randint(6,11);phase=U(0,6)
    rr=[U(.847,1.138) for _ in range(N)]
    vs=[]
    for f,h in [(.7,-.691),(.989,-.089),(.937,.39),(.729,.724),(.363,.921)]:
        for i,(a,b) in enumerate(polar(N)):
            q=V((x*rr[i]*a,y*rr[i]*b,z*h))
            tilt=sin(phase+tau*i/N)*.141+cos(phase+tau*3*i/N)*.071
            vs.append(p+V((q.x*f+x*t*h,q.y*f-y*t*h*.58,z*(h+tilt)+z*U(-.039,.039))))
    buf.add(vs,grid(5,N),m)
def stones():
    group('06 · Terrain | 林地与石路/01 · Boulders | 露岩与砾石')
    rb=Batch();mb=Batch()
    for j in range(123):
        a=j*2.4;w=U(.163,.751)
        xx=U(-1,1)
        if j<17:
            p=flatpoint(*[(-9.6,-11.86),(8.13,-11.41),(-12.8,-7.35),(-5.116,-10.09),(13.88,-5.73),(-6.54,3.13),(8.97,-5.11),(-7.315,-1.711),(6.245,-6.419),(-12,7.065),(-9.34,10.255),(-4.652,12.653),(5.886,14.391),(8.745,13.416),(3.793,-12.614),(14.817,4.539),(-14.181,-4.89)][j])
            w=U(.823,1.529)
        else:
            h=U(6,16.27);x=cos(a)*h;y=sin(a)*h
            if abs(x)<3.35:continue
            p=flatpoint(x,y)
        for z in range(R.randint(2,5)):
            g=w if not z else w*U(.218,.573)
            pt=p+in_disk(w*1.35) if z else p
            if pt.xy.length+g>17.6:continue
            d=flatpoint(pt.x,pt.y,-g*.168);h0=U(.73,1.48)*g
            rock(rb,d,(g,g*.984,h0),R.choice(stone))
            if R.random()<.734:
                pad(mb,d+Z*(h0*.763),g*.723,R.choice(mosses))
    for j in range(305):
        q=in_disk(16.96)
        if q.y<-6.45 or q.length>7:
            ww=U(.064,.235)
            rock(rb,flatpoint(q.x,q.y,-ww*.212),(ww,ww*U(.61,1.38),.694*ww),R.choice(stone))
    o=rb.finish('林坡 · 风化的山石',False);bevel(o,.061,2,29)
    mb.finish('岩顶柔藓')
    group('06 · Terrain | 林地与石路/02 · Outcrop | 岩层')
    # Follow the visible height of the soil cut around the back.
    for j in range(82):
        a=pi*(j+U(-.177,.169))/81
        x=cos(a);y=sin(a)
        p=V((x,y,0));h=ground(17.13*x,17.13*y)
        if h<.97:continue
        g=U(.52,1.128);v=17.13*p
        n=math.ceil(h/U(1.31,2.179))
        for k in range(n):
            wt=U(.52,1.096);r=U(.394,.742);height=(h+.6)/n
            center=v+Z*(-.549+height*(k+.324))
            rock(rb,center,(wt,r,height*U(.74,1.309)),R.choice(stone[1:5]))
            if j%3==0 or k==n-1:
                pad(mb,center+Z*height*.648,r*1.239,R.choice(mosses),size=.557)
        if j%2==0:
            hang(mb,v+Z*(h+.17),U(.539,.987)*(h+.13),U(.525,.907),.09,p*.72,ledge=cliff_sites)
    o=rb.finish('切面 · 板岩与碎石',False);bevel(o,.076,2)
    mb.finish('断面 · 岩生藓')
    group(floorveg+'/01 · Moss | 苔絮')
    for j in range(195):
        v=in_disk(16.91)
        if v.length<4.94 or abs(v.x)<2.894 and v.y<0:continue
        w=U(.159,.929)
        pad(mb,flatpoint(v.x,v.y,-.009),w,R.choice(mosses),size=U(.27,.572),detail=j%2==1)
    mb.finish('岩隙与林床的球藓')
    for i in range(50):
        a=U(0,tau);r=U(3.779,4.052);w=U(.227,.592);d=V((cos(a),sin(a),0))
        if sin(a)<-.752:continue
        if i<24:
            p=V((0,-.92,5.169))+r*d
        else:
            p=V((0,-.92,0))+d*U(4.728,5.578)
            p.z=ground(p.x,p.y)+U(.018,.223)
        if i<24 and p.y<-2.326:continue
        pad(mb,p,w,R.choice(mosses))
    mb.finish('树桩 · 潮湿一侧')
    for A,x,y,z in ledges:
        if R.random()>.91:continue
        for j in range(R.randint(2,7)):
            px=U(-x*.832,x*.832);py=U(-y*.833,y*.812);r=min(x,y)*U(.18,.491)
            p=A@V((px,py,z-.016))
            pad(mb,p,r,R.choice(mosses),size=U(.324,.626),detail=False)
    mb.finish('石阶上的苔痕')
def serpent():
    group(ruin+'/05 · Ivy | 石壁藤萝')
    b=Batch()
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    masonry=tree_skin([ob.evaluated_get(dg) for ob in collections['/'+ruin].all_objects if ob.type=='MESH'])
    b.masonry=masonry
    for n,(A,w,d,h) in enumerate(ledges):
        p=A.translation
        if p.z<6.87 or w<.615 or p.z<10 and R.random()<.532:continue
        if p.z<10 and w>1.5:continue
        for j in range(R.randint(2,5)):
            x=U(-w*.983,w*.967);y= -d+.089 if p.y<12 else d-.063
            r0=U(.288,.864)
            a=A@V((x,y,h+.044))
            pad(b,a,r0,R.choice(mosses))
            for s in range(3):
                v=rndcir()*U(.48,1.18)+Z*U(.179,.627)
                flare(b,a,v,.454,6)
            if j<2:
                e= -1 if y<0 else 1
                hang(b,a+Y*(e*.176),U(1.27,5.619),U(.396,.713),.162,drift=Y*e*.291)
    # capping the voussoirs
    for i in range(21):
        a=U(.17,2.969)
        if abs(a-pi/2)<.21:a=pi/2+sign(a-pi/2)*(.241+abs(a-pi/2)*.634)
        p=gate@V((4.739*cos(a),U(-.85,.958),14.132+4.71*sin(a)))
        pad(b,p,U(.362,.846),R.choice(mosses))
        if i%4==3:
            flare(b,p,rndcir()*1.03+Z*.65,.571,7)
    b.finish('石缝 · 钟形藤')
    b.masonry=masonry
    for side in [-1,1]:
        for k in range(3):
            x=(-5.41 if side==-1 else 5.245)+(.41*(k-1))
            z=(19.18 if side<0 else 17.389)
            pts=[gate@V((x+1.11*sin(1.661*i+.34*k),-1.974-.508*exp(-.989*i),z-i*(.739+.164*k))) for i in range(12)]
            vine(b,pts,U(.093,.163),-Y)
    for s in (-1,1):
        for j in range(3):
            x=s*U(2.819,3.378);z=U(14.5,15.99)
            p=gate@V((x,3.21,z))
            hang(b,p,z*U(.329,.563),U(.615,.715),.267)
    for k in range(2):
        vine(b,[V(p) for p in [(-10.4,7.024,15.632),(-8.845,6.975,14.288),(-6.594,6.491,14.734),(-4.137,6.72,15.61),(-2.27,6.922,18.647)]],.062+k*.033,-Y)
    b.finish('常春藤 · 绕柱与过梁')
def vine(b,pts,w,normal):
    ps=cv(pts,5)
    b.pipe(ps,[w*(1-.94*i/len(ps))**.605 for i in range(len(ps))],slim,8)
    for i in range(1,len(ps)-1):
        if R.random()<.237:continue
        pos=ps[i];t=unit(ps[i+1]-ps[i-1]);v=unit(t.cross(normal))
        u=V(normal)*U(.123,.455)+v*U(.28,.74)*(-1 if i%2 else 1)-Z*U(.04,.663)
        size=max(.367, min(.84,2.19*w+.355))*U(.76,1.252)
        leaf(b,pos,pos+unit(u)*size,size*.379,R.choice(leafmid),normal,bow=.117*size,roll=U(-.715,.715),vein=leafhi[2],shape=.623)
stones()
serpent()
