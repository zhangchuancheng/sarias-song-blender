hide=mat('薄羊皮 · 栗色手套','643628',.52,noise=('4c2c24','895a3c',23.4),bump=(69,.006,.263),coat=.064)
tape=mat('羊皮滚条','a57351',.507,bump=(33,.003,.212))
leafpress=mat('压印 · 浅烟褐','c08b5d',.432,bump=(35,.002,.218))
def burnish(palm,side,center,norm,rx,ry):
    # Patch laid onto the glove surface, as on a leather dress glove.
    from mathutils.bvhtree import BVHTree
    A=flute.inverted()@palm.matrix_basis
    bvh=BVHTree.FromPolygons([A@v.co for v in palm.data.vertices],[tuple(f.vertices) for f in palm.data.polygons])
    n=unit(norm);u=unit(Z.cross(n));v=unit(n.cross(u))
    cen=V(center)
    def surface(x,z,h):
        start=cen+u*(x*rx)+v*(z*ry)+n*.83
        p,q,_,_=bvh.ray_cast(start,-n,2.5)
        if p is None:raise ValueError('Leather outline '+str((side,x,z)))
        return p+q*h
    outline=[]
    for j in range(52):
        a=tau*j/52;x=sp(cos(a),.79);z=sp(sin(a),.77)
        outline.append((x*(1-.134*z),z))
    rows=[[surface(x*r,z*r,h) for x,z in outline] for r,h in [(.001,.023),(.172,.024),(.394,.024),(.58,.023),(.789,.023),(.918,.024),(.974,.02),(1,.013),(1,-.005)]]
    rings('护掌 · 植鞣皮贴片',rows,suede,flute,cap=False,rev=True)
    loopline('护掌 · 翻折边',[surface(x*.933,z*.933,.021) for x,z in outline],.011,tape,flute,n=8)
    stamp=[]
    for g in range(49):
        t=g/48;f=8.716*t-.784;r=.725*(1-t*.885)
        stamp.append(surface(r*sin(f),r*cos(f),.03))
    tube('护掌 · 压纹',stamp,[.017+.006*(1-x/48) for x in range(49)],leafpress,flute,n=10,k=1)
    for j in range(0,52,4):
        tube('护掌 · 针脚',[surface(*[k*.827 for k in outline[j+i]],.0241) for i in (0,1)],.0049,leafpress,flute,k=1,n=6)

bodypart('03 · Hands | 手与半掌手套')
nail=mat('桃花 · 指甲','ffc19f',.333,spec=.266,sss=.11)
seal_color=mat('掌缝 · 蜜色蜡线','c09168',.578)
fingers=[];finger_roots={};pads={}
def pad_spacing(key,w):
    x,a,_,lift=key
    return w*.778+lift+(.0025 if x<0 else .0053)
def digit(name,knuckles,key,forward,radius,sleeve=.206):
    # The pad, not the fingertip, sits on the centre of a tone hole.
    x,angle,bore,lift=key
    n=oca_normal(x,rad(angle))
    tangent=unit(V(forward)-n*V(forward).dot(n))
    side=unit(tangent.cross(n))
    w=radius;pad=padposition(x,angle,pad_spacing(key,w))
    start=[V(k) for k in knuckles]
    # The nail is laid over the last phalanx; the pad flattens on the clay.
    joint=pad-w*.914*tangent
    end=[pad+(tangent*f+n*z)*w for f,z in [(-.37,.0),(0,0),(.48,.014),(.755,.021),(1.037,.023),(1.231,.036),(1.302,.043)]]
    curve=start+[joint]+end
    rads=[.939,1.043,.961,.985,.944,.925,.921,.843,.679,.372,.023]
    deps=[.91,.981,.892,.897,.841,.793,.793,.725,.574,.302,.026]
    ps=list(reversed(curve))
    o=tube(name,ps,[r*w for r in reversed(deps)],skin,flute,n=26,k=4,up=n,d=[r*w for r in reversed(rads)])
    # A little warmer over the knuckles and fingertips.
    o.data.materials[0]=blush
    colors=[]
    for j in range(41):
        f=j/40
        mix=.116*exp(-((f-.115)/.103)**2)+.215*exp(-((f-.764)/.093)**2)+.109*exp(-((f-.566)/.082)**2)
        c=interp(col('ffc898'),col('ef7952'),mix)
        colors.extend([c]*26)
    ca=o.data.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
    ca.data.foreach_set('color',np.asarray(colors,dtype=np.float32).ravel())
    fingers.append(o)
    pads[name]=(pad,skin_at(x,rad(angle)),tangent,n,lift,bore)
    # Tiny domed fingernails; translucent edges, rounded at the cuticle.
    nail_pts=[]
    for i in range(12):
        f=-.497+1.214*i/11
        span=.538*(.13+.87*max(.0,sin(pi*i/11))**.337)
        y=.855-.079*sm((f+.487)*1.91)-.02*sm((f-.413)*3.0)
        row=[]
        for j in range(11):
            a=span*(j/5-1)
            h=y*(1.-.438*a*a)+.051*max(.0,sin(pi*i/11))**.672*max(0,1.-(a/span)**2)
            row.append(pad+w*(tangent*f+n*h+side*a))
        nail_pts.append(row)
    vs=[p for row in nail_pts for p in row];fs=[]
    for i in range(11):
        for j in range(10):k=11*i+j;fs.append((k,k+1,k+12,k+11))
    solid(mesh(name+' · 指甲',vs,fs,nail,flute),.0045)
    # A fingerless glove joins the base of the proximal phalanx.
    path=cv(curve[:4],10)
    ds=[0]
    for p,q in zip(path,path[1:]):ds.append(ds[-1]+(q-p).length)
    def along(distance):
        j=min(len(ds)-1,max(1,bisect_left(ds,distance)))
        return path[j-1].lerp(path[j],sat((distance-ds[j-1])/(ds[j]-ds[j-1])))
    base=[along(sleeve*t) for t in [0,.33,.719,.85,.948,1]]
    tube(name+' · 半指皮套',base,[w*r for r in [1.299,1.246,1.159,1.188,1.175,1.053]],hide,flute,n=22,k=3)
    tube(name+' · 缝边',[along(sleeve*t) for t in [.819,.872,.917]],[w*r for r in (1.175,1.228,1.199)],tape,flute,n=18,k=2)
    finger_roots[name]=start[0]
def aim(key,v,w):
    x,a,bore,h=key
    n=oca_normal(x,rad(a));t=unit(V(v)-n*V(v).dot(n))
    return padposition(x,a,pad_spacing(key,w)),t,n
extend('tanning')
def place_hands():
    global wrist_targets
    names=('食指','中指','无名指','小指')
    # The right hand rolls over the narrower end. Its thumb remains on the far side.
    knuckles=[(-.508,.562,.335),(-.811,.496,.329),(-1.07,.442,.256),(-1.327,.418,.173)]
    proximal=[(-.394,.229,.647),(-.678,.192,.664),(-.944,.162,.559),(-1.193,.129,.467)]
    for i,(key,w) in enumerate(zip(r_keys,(.123,.123,.117,.101))):
        a=rad(key[1]);v=(.178+.018*i,-sin(a),-cos(a))
        p,t,n=aim(key,v,w)
        k2=p-t*[.254,.273,.244,.197][i]+n*.013
        digit('右手 · '+names[i],[knuckles[i],proximal[i],k2],key,t,w,.174 if i<2 else .152)
    key=thumbs[0];p,t,n=aim(key,(.418,-.774,-.621),.138)
    digit('右手 · 拇指',[(-1.171,.597,-.183),(-1.045,.521,-.273),p-.226*t+n*.015],key,t,.138,.214)
    wrist_r=V((-1.231,.656,-.324))
    right=tube('右手 · 掌骨',[wrist_r+V((-.052,.061,-.082)),wrist_r,(-1.104,.595,-.144),(-.969,.538,.068),(-.915,.483,.196),(-.885,.461,.266),(-.866,.449,.307)],[.243,.324,.453,.535,.533,.464,.343],hide,flute,n=48,k=5,up=X,d=[.234,.267,.238,.202,.176,.148,.103])
    web=ball('右手 · 虎口',(-.745,.58,.112),(.279,.145,.253),hide,flute,N=27)
    right=fit_mitten(-1,right,web)
    burnish(right,-1,(-.995,.543,.053),(-.273,.955,.06),.244,.211)
    # The left hand approaches from the front, four separated, gently curved fingers.
    bases=[]
    for i,(key,w) in enumerate(zip(l_keys,(.122,.124,.117,.104))):
        v=[(-.608,-.043,.785),(-.641,-.121,.74),(-.705,-.072,.704),(-.718,-.118,.684)][i]
        p,t,n=aim(key,v,w)
        # The MCP joints define the slope of the knuckle line on the glove.
        bend=unit(t.cross(n))
        k2=p-t*[.228,.244,.249,.196][i]+n*[.051,.074,.051,.063][i]
        k1=p-t*[.457,.494,.474,.388][i]+n*[.068,.124,.071,.094][i]+bend*[.005,.012,-.006,.015][i]
        base=p-t*[.713,.731,.693,.588][i]-n*[.119,.094,.101,.044][i]+bend*[.01,.005,-.005,.024][i]
        bases.append(base)
        print('L',i,*(tuple(round(x,3) for x in k) for k in (p,t,base)),flush=True)
        digit('左手 · '+names[i],[base,k1,k2],key,t,w,.29 if i<3 else .216)
    key=thumbs[1];p,t,n=aim(key,(-.769,.565,.339),.141)
    digit('左手 · 拇指',[(1.314,.005,-.534),(1.136,.255,-.477),p-.239*t+n*.028],key,t,.141,.254)
    wrist_l=V((1.477,-.088,-.861))
    mc=sum(bases,V((0,0,0)))*.25
    w0=unit(bases[0]-bases[-1])
    left=tube('左手 · 掌骨',[wrist_l+V((.05,.057,-.066)),wrist_l,wrist_l.lerp(mc,.477)+Z*.028,mc+V((.085,.088,-.057)),mc,mc+V((-.084,-.018,.067)),mc+V((-.165,-.026,.142))],[.246,.332,.461,.565,.566,.456,.253],hide,flute,n=48,k=5,up=w0,d=[.227,.302,.28,.244,.221,.168,.072])
    web=ball('左手 · 虎口',(1.328,-.153,-.541),(.285,.284,.29),hide,flute,N=28)
    left=fit_mitten(1,left,web)
    burnish(left,1,mc.lerp(wrist_l,.41)+Z*.021,(.326,-.907,-.208),.251,.212)
    wrist_targets={-1:flute@wrist_r,1:flute@wrist_l}
place_hands()
