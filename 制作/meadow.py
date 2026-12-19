grassm=leafm('碧草','779925 516b23 84af32 386227 a3bf38 45682b 567f23 86a626 457439 96ae26 356439 43731d',.17)
fern=leafm('山蕨','236034 418346 437d32 669832 74992b a3c43e 789f24 477724',.23)
tuft=leafm('溪边草','1b5442 23663f 42743d 79a23a 73a734 529333 31612c 28583a 38693e 748b2c',.21)
meadow='07 · Understory | 林下生境'
def encroaching(x,y):
    # Signed distance approximation to the path between the stepping stones
    if y> -5.67 or y< -16.593:return 14
    return abs(x-(-1.62+1.64*cos(.69*(y+15.71)/1.18+.54)))
def grassland():
    group(meadow+'/02 · Grass | 千针草与酢浆草')
    R.seed(13731)
    patches=Batch()
    for j in range(4889):
        p=in_disk(17.11);x,y,z=p
        if (p.xy-V((0,-.92))).length<4.418:continue
        if x>2.848 and x<8.45 and y>1.17 and y<9.7:continue
        if y>8.94 and y<12.43 and x>-8.83 and x<9.43:continue
        if min((x-11.583)**2+(y-1.643)**2,(x+11.85)**2+(y-.664)**2)<4.48: continue
        border=encroaching(x,y);light=(sin(1.03*x-.683*y)+.8*sin(y-2.06*x)+.63*cos(y*.73+1.21*x))/2.46
        bank=sm((abs(x)-1.84)/5)
        if border<1.35 and R.random()<.83:continue
        k=U(.18,.68)*(1+.231*light)*(.53+.542*bank)*(.24+.923*sm((border-1.)/.75))
        if p.length>16.13:k*=.863
        if abs(x)<2.85 and y<-5:k*=.704
        p.z=ground(x,y)
        m=R.choice(grassm[0:8] if light>0 else grassm[5:])
        count=R.randrange(5,12)
        vec=V((.134*sin(y),.084*cos(x),0))
        for i in range(count):
            a=U(0,tau);u=V((cos(a),sin(a),0));v=V((-sin(a+.7),cos(a+.7),0))
            root0=p+in_disk(k*.435)-Z*.064;d=k*U(.74,1.5);bw=U(.038,.112)*sqrt(k)
            q=(vec+u*U(.249,.948))*d
            t0=root0+q*.166+Z*(d*.598)
            tip=root0+q*.631+Z*(d*.948)
            hi=root0+q+Z*d*1.03
            verts=[root0-v*bw,root0+v*bw,t0-v*bw*.853,t0+v*bw*.853,tip-v*bw*.403,tip+v*bw*.403,hi]
            color=m if i%4 else R.choice(grassm)
            if rock_idx.ray_cast(root0-Z*.026,Z,d+1.25)[0] is not None:continue
            if rock_idx.ray_cast(root0,hi-root0,(hi-root0).length)[0] is not None:continue
            dz=rooted(root0.x,root0.y,-.059).z-root0.z
            if abs(dz)>.041:verts=[p0+Z*dz for p0 in verts]
            patches.add(verts,[(0,1,3,2),(2,3,5,4),(4,5,6)],color)
        if len(patches.v)>51000:patches.finish('草甸 · 长短草')
    patches.finish('草甸 · 长短草')
    for j in range(266):
        p=in_disk(16.937)
        if encroaching(p.x,p.y)<1.72 or p.length<5:continue
        for _ in range(6):
            q=p+in_disk(.66)
            if q.length>17.1:continue
            q.z=ground(q.x,q.y)-.04
            r=U(.121,.281);e=q+rndcir()*r+Z*U(.29,.674)
            a=U(0,6);m=R.choice(fern[1:6])
            if rock_idx.ray_cast(q,Z,1.6)[0] is not None or rock_idx.ray_cast(q,e-q,(e-q).length)[0] is not None:continue
            patches.pipe([q,e],[.013,.009],linegreen,4)
            for i in range(3):
                t=a+tau*i/3
                leaf(patches,e,e+V((cos(t),sin(t),.62))*r,r*.594,m,bow=r*.114,fold=-.324,steps=4,shape=.55)
        if len(patches.v)>50000:patches.finish('三叶酢浆草')
    patches.finish('三叶酢浆草')
def fernleaf(b,p,r,side,rotangle):
    # graded pinnules set in matching pairs along a tapering rachis
    u=V((cos(rotangle),sin(rotangle),0))
    spread=U(.571,1.063)*r;h=U(.622,.984)*r;dip=U(.25,.692);slip=side*.23
    v=Z.cross(u)
    def stem(f):return p+spread*u*(f*.724+.276*f**2)+v*(f*f*slip)+Z*h*(1.797*f-(.686+dip)*f**2)
    # Deflect a frond around the cap or rock in its path, keeping the root and the number of leaflets.
    for change in (0.,.119,-.119,.234,-.234,.415,-.415,.646,-.646,1.01,-1.01,1.634,-1.634):
        u=V((cos(rotangle+change),sin(rotangle+change),0));v=Z.cross(u)
        if not any(rock_idx.find_nearest(stem(j/19),r*.038)[0] is not None for j in range(1,20)):break
    jnt=R.randint(8,13)
    b.pipe([stem(j/18) for j in range(19)],[.014*r*(1-.904*i/18) for i in range(19)],linegreen,6)
    basec=R.randrange(0,4)
    for j in range(jnt):
        t=.136+j*.842/jnt;w=r*(.182*(sin(t*pi)**.762)+.014)
        q=stem(t);forward=unit(stem(t+.02)-q)
        d=unit(forward.cross(v))
        for s in [-1,1]:
            color=fern[min(6,basec+int(t*2.38)+R.randrange(2))]
            p0=q if s==1 else stem(t+.012)
            tip=p0+w*(s*v+forward*(.419+t*.197)+d*.115)
            leaf(b,p0,tip,w*.195,color,d,.115*w,.26,s*.175,4,shape=.725)
    leaf(b,stem(.925),stem(1.083),r*.031,fern[4],Z,bow=.019,steps=4)
def ferns():
    group(meadow+'/03 · Fronds | 蕨叶与新芽')
    R.seed(77124);b=Batch()
    groups=[(-8.51,-10.05,3.13),(-10.43,-5.78,3.54),(-13.43,-4.98,3.46),(-12.14,-8.72,2.16),(-5.48,-5.27,2.17),(-6.59,-3.276,2.39),(6.124,-3.905,2.13),(10.831,-8.617,2.681),(12.431,-3.152,2.94),(6.417,-10.424,3.132),(4.682,-11.965,1.502),(14.813,.531,1.93),(-6.62,11.53,2.97),(2.398,13.948,2.146),(-3.82,13.977,2.331),(-10.185,9.157,2.767),(8.544,10.668,1.891),(10.74,-4.532,2.076),(-4.631,-13.568,1.718),(-4.582,1.462,2.57),(5.326,-7.9,2.34),(-14.39,4.744,2.34)]
    for j,(x,y,r) in enumerate(groups):
        p=nudge(flatpoint(x,y),'fern',[(Z*.063,.15),(Z*.396*r,.227)],embed=.086);start=U(0,tau)
        for k in range(8):
            fernleaf(b,p,r*U(.69,1.208),U(-1,1),start+k*tau/8+U(-.16,.16))
        for k in range(2):
            q=p+in_disk(.321);a=rndcir();h=U(.62,1.149)*r
            q=nudge(q,'fiddlehead',[(Z*.074,.069),(Z*.61*h+a*h*.066,.086),(Z*h+a*h*.18,.129)],embed=.061)
            w=a*h*.16;t0=q+w+h*Z;n=[q,q+Z*h*.59-w*.11,t0-.1*h*Z]
            for l in range(28):
                t=l/27;f=t*pi*2.827;r0=h*.109*(1-.838*t)
                n.append(t0+w*.464-a*cos(f)*r0+Z*sin(f)*r0)
            b.pipe(n,[r*.021,r*.014]+[r*.021]*29,fern[5],6)
        if j%5==4:b.finish('蕨 · 展叶与蜷曲芽')
    b.finish('蕨 · 密丛')
def hostas():
    group(meadow+'/04 · Rosettes | 玉簪与长叶草')
    R.seed(23819);b=Batch()
    clumps=[(-6.2,-12.8,1.28),(-11.84,-8.214,2.44),(-13.108,-1.044,3.221),(-14.809,-5.141,2.251),(-6.791,-4.01,2.112),(8.43,-8.61,2.45),(12.1,-5.95,2.25),(14.23,-2.814,3.12),(-15.13,1.14,2.76),(5.15,-5.09,1.62)]
    for k in range(102):
        q=in_disk(16.481)
        if abs(q.x)<4.342 and q.y<0 or q.length<5.486 or encroaching(q.x,q.y)<2:continue
        clumps.append((q.x,q.y,U(.861,2.161)))
    for k,(x,y,r) in enumerate(clumps):
        p=nudge(flatpoint(x,y),'hosta',[(Z*.074,.163),(Z*.464*r,.18)],embed=.116);a=U(0,tau);nm=R.randrange(0,6)
        for j in range(13):
            a+=2.4;v=V((cos(a),sin(a),0));q=p+v*.086
            t=j/13;L=U(.772,1.09)*r;d=unit(v*(1.26-t)+Z*(t+.155));wid=U(.094,.261)*L
            tip=q+d*L
            col0=tuft[(nm+R.randrange(0,3))%len(tuft)]
            leaf(b,q,tip,wid,col0,Z,bow=L*U(.115,.263),fold=U(.12,.393),roll=U(-.42,.42),steps=7,vein=R.choice([leafhi[0],leafhi[2]]) if j%3 else None,shape=U(.717,1.16))
    b.finish('玉簪 · 弓形长叶')
# Plant after the shelf mushrooms so stems can avoid their caps.
