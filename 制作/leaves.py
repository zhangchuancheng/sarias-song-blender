# Curled, folded laminae with raised midribs, organised into boughs.
extend('lamina')
leafcan=leafm('树梢','144338 255931 386324 528028 799d24 8ea82a abc435 bcd34c aabb29 739832 477328')
leafmid=leafm('藤间','284d2a 395a26 617627 839137 5b842d 3c6b28 467a38 467228',.16)
leafhi=leafm('脉','92a940 b8c24c 729245 c4ce5a',.15)
slim=mat('藤蔓 · 榛','5f5c2c',.71,bump=(15,.01,.34))
linegreen=mat('嫩枝','628739',.73)

def flare(buf,p,dir,w,count,mats=leafmid,up=Z,stalk=slim):
    # alternate handed leaves along a flexible shoot
    t=unit(dir);u=unit(t.cross(up))
    if u.length<.2:u=X
    nodes=[p+dir*(j/count)+Z*(sin(pi*j/count)*.115*w) for j in range(count+1)]
    buf.pipe(nodes,[w*.033*(1-i/(count+1)) for i in range(count+1)],stalk,6)
    for j in range(count):
        x=nodes[j];h=1 if j%2 else -1;z=U(-.53,.64)
        y=x+unit(t*U(.28,.81)+u*h+Z*z)*w*U(.66,1.14)
        leaf(buf,x,y,U(.137,.324)*w,R.choice(mats),up,bow=w*.125,fold=U(.16,.32),roll=U(-.58,.58),steps=4)
    leaf(buf,nodes[-2],nodes[-1]+t*.654*w,w*.241,R.choice(mats),up,bow=.148*w,steps=4)
def crowns():
    R.seed(2845)
    group(trees+'/03 · Canopy | 春夏树冠')
    b=Batch()
    for k,(center,w,h) in enumerate(canopy):
        # Whorled twigs; each bud has room both above and below the branch axis.
        lumen=sm(1.35-(abs(center.x-2.7)*.209+abs(center.y)*.058))
        if center.z<18.6:lumen=0
        w*=.979-.395*lumen;h*=1.098-.462*lumen
        if center.x>15.3 and center.z<22:w*=.89
        if center.y < -2 and abs(center.x) < 4: w*=.826; h*=.826
        skew=U(-.433,.485);stem=V((skew,U(-.34,.35),U(.05,.59)))
        angle=U(0,tau);tone=U(-1.234,1.169)
        shoots=int(8.72*w**1.58+7)
        for i in range(shoots):
            f=(i+.35)/shoots
            z=2*f-1
            a=angle+i*2.399963
            u=V((cos(a),sin(a),0));s=Z.cross(u)
            rr=sqrt(max(0.,1.-z*z))
            offset=(u*rr*w+Z*z*h)*U(.618,1.039)+stem*z
            q=center+offset
            mid=center+offset*.457+Z*(.122*w)+s*U(-.279,.279)
            b.pipe([center,mid,q],[.037*w,.026*w,.009],R.choice([barks[0],barks[1],slim]),5)
            count=R.randint(6,10);length=min(1.253,.56+.177*w)*U(.739,1.175)
            if k<20:length*=1.12
            ti=2.792+z*2.14+tone+(center.z-21)*.071
            for j in range(count):
                x=q.lerp(mid,max(0.,U(-.061,.598)))
                direction=unit(u*U(.16,1)+s*U(-1,1)+Z*U(-.85,.755))
                if j==0:direction=unit(u+Z*.3)
                g=length*U(.749,1.259)
                y=x+direction*g
                c=max(0,min(7,int(ti+U(-1.13,2.30))))
                if R.random()<.069:c=R.randrange(8,11)
                leaf(b,x,y,g*U(.197,.334),leafcan[c],Z,bow=g*U(.135,.328),fold=U(.15,.46),roll=U(-.89,.92),steps=4,shape=U(.624,1.0))
        if k%6==4 or len(b.v)>53000:b.finish('密叶 · 分层枝梢')
    b.finish('密叶 · 末梢')
    group(trees+'/04 · Hangers | 垂藤')
    # trailing ivy denser close to the branch, thinned at tips
    for j,(path,ws) in enumerate(trunks):
        if j<2:continue
        for k in range(2 if j in [2,3,6,7,8,10,13] else 1):
            q=path[-2].lerp(path[-1],.13 if k else .86)
            d=U(2.584,6.16)
            if abs(q.x)<6.1:d=min(d,q.z-17.6)
            if d<1.5:continue
            hang(b,q,max(1.61,d),U(.46,.84),.24)
    b.finish('垂叶 · 细穗')
def hang(buf,p,h,w,amp=.25,drift=zero,ledge=None):
    r=U(0,tau);n=max(6,int(2.5*h));ang=U(0,tau)
    if abs(p.x)<1.38 and p.y<-2.97 and p.z>20:
        h=max(.66*h,h-1.236)
    ps=[]
    for i in range(n+1):
        t=i/n
        ps.append(p+V((sin(t*7+r)-sin(r),sin(t*5.9),0))*amp-Z*h*t+drift*t)
    if ledge is None:buf.pipe(ps,[.078*w*(1-.891*i/n) for i in range(n+1)],slim,n=7)
    pendant=[]
    for j,x in enumerate(ps[:-1]):
        t=j/n;ang+=U(2.276,3.08);v=V((sin(ang),cos(ang),0))
        a=w*(1.021-.526*t)*U(.82,1.16)
        y=x+v*(a*.651)-Z*a
        shade=R.choice(leafmid)
        if ledge is None:
            leaf(buf,x,y,a*.445,shade,v,bow=.174*a,steps=5,shape=.669,vein=leafhi[2] if j%2 else None)
        else:pendant.append((v,a,shade))
    if ledge is not None:ledge.append((ps,unit(drift),w,pendant))
crowns()
