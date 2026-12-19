# The UV coordinate follows the length of each sculpted lock. Fine striations
# in the shader bend with the volume; no flat hair cards or image textures.
def silkmat(name,c1,c2):
    m=mat(name,c2,.284,spec=.337,coat=.058)
    m.diffuse_color=interp(col(c1),col(c2),.56)
    t=m.node_tree;b=t.nodes.get('Principled BSDF')
    P(b,'Anisotropic',.39);P(b,'Anisotropic IOR Level',.429)
    P(b,'Anisotropic Rotation',.246)
    uv=node(t,'ShaderNodeTexCoord',-1081,310)
    v=node(t,'ShaderNodeVectorMath',-862,341);v.operation='MULTIPLY';v.inputs[1].default_value=(335.0,4.3,1.0)
    t.links.new(uv.outputs['UV'],v.inputs[0])
    noise=node(t,'ShaderNodeTexNoise',-649,318);t.links.new(v.outputs[0],noise.inputs[0]);P(noise,'Scale',1.9);P(noise,'Detail',3.7);P(noise,'Roughness',.607);P(noise,'Distortion',.16)
    r=node(t,'ShaderNodeValToRGB',-425,330);r.color_ramp.elements[0].position=.211;r.color_ramp.elements[1].position=.796
    r.color_ramp.elements[0].color=col(c1);r.color_ramp.elements[1].color=col(c2)
    t.links.new(noise.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs[0])
    bump=node(t,'ShaderNodeBump',-247,-28);P(bump,'Strength',.338);P(bump,'Distance',.0033)
    t.links.new(noise.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],b.inputs['Normal'])
    tn=node(t,'ShaderNodeTangent',-453,-270);tn.direction_type='UV_MAP';t.links.new(tn.outputs[0],b.inputs['Tangent'])
    return m
silk=[
    silkmat('发丝 · 绿茶底绒','475421','95a738'),
    silkmat('发丝 · 梨青','596417','a7b631'),
    silkmat('发丝 · 新叶','637417','b2c434'),
    silkmat('发丝 · 芽尖','849422','bdce3a'),
    silkmat('发丝 · 果绿','526305','9bb424')]
def hair_uv(o,L,N):
    uv=o.data.uv_layers.new(name="梳理方向")
    a=np.tile(np.arange(N),(L-1,1)).ravel()/N;b=np.repeat(np.arange(L-1),N)/(L-1)
    uv0=np.stack([a,b,a+1/N,b,a+1/N,b+1/(L-1),a,b+1/(L-1)],axis=1).ravel()
    v=np.zeros(len(uv.data)*2,dtype=np.float32);v[:len(uv0)]=uv0
    uv.data.foreach_set('uv',v)
    return o
# The hair at the nape is a single turned-under surface. Its continuous
# ridges follow the same parting as the anisotropic fibre coordinates.
nape_profile=[(-1.18,1.227,1.367,-2.188),(-1.115,1.534,1.682,-2.326),(-1.039,1.905,1.954,-2.313),(-.932,2.212,2.119,-2.242),(-.83,2.421,2.342,-2.081),(-.649,2.593,2.444,-1.81),(-.442,2.757,2.561,-1.381),(-.236,2.837,2.608,-.847),(.018,2.818,2.557,-.167),(.246,2.716,2.463,.777),(.396,2.595,2.278,1.369),(.598,2.31,2.027,2.05),(.9,1.71,1.497,2.763)]
def capxyz(a,t):
    cb=cos(a);u=sin(a);brim=-1.091+1.276*sm((cb+.38)/1.108)+.204*gauss((cb-.238)/.32,0)
    blend=sm((.126-cb)/.441)
    brim=lerp(brim,-1.18,blend)
    phi=lerp(brim,1.5665,t)
    r=cos(phi)
    x,y,z=2.767*r,2.405*r,.348+3.095*sin(phi)
    if phi<.707:
        rx,ry,h=slices(nape_profile,phi)
        f=blend*sm((.707-phi)/.221)
        x=lerp(x,rx,f);y=lerp(y,ry,f);z=lerp(z,h,f)
    w=sm((.45-cb)/.648)
    freq=22*a+.612*sin(6*a)+.171*sin(12*a-phi)+1.18*sin(1.745*phi+.86*cos(3*a))
    wave=(.509+.487*cos(freq))**.475
    edge=sin(t*pi)**.641
    groove=(wave-.55)*.151+.016*sin(2*freq-1.332)+.026*cos(7*a-phi*1.3)
    b=.012*cos(16*a+sin(phi*2.6))*edge+groove*edge*w
    z+=w*sm((.24-t)/.19)*(.052*cos(freq)+.043*sin(4*a-.62))
    return V(((x+b)*u,.235-(y+b)*cb,z))
def sweep(ps,radii,depth,idx=1,normal=-Y,k=7,n=60,twist=0,tag="发绺",strength=.024):
    path=cv(ps,k)
    w=scalars(radii,len(path),k,False);h=scalars(depth,len(path),k,False);rr=[]
    ref=unit(normal)
    for j,p in enumerate(path):
        t=j/(len(path)-1);dir=unit(path[min(j+1,len(path)-1)]-path[max(0,j-1)])
        a=unit(dir.cross(ref))
        if j>0 and a.dot(oldu)<0:a*=-1
        oldu=a.copy()
        v=dir.cross(a)
        if twist:a,v=a*cos(t*twist)+v*sin(t*twist),v*cos(t*twist)-a*sin(t*twist)
        row=[]
        for i in range(n):
            phi=tau*i/n
            f=1.+strength*(sin(8*phi+1.27*t)*.793+.44*sin(14*phi-t*3.194)+.26*cos(23*phi+t*1.91))
            row.append(p+f*(a*(max(.001,w[j])*cos(phi))+v*(max(.001,h[j])*sin(phi))))
        rr.append(row)
    return hair_uv(rings(tag,rr,silk[idx]),len(rr),n)
def hair_remaster():
    n=416;L=101
    cap=[[capxyz(tau*i/n,t/(L-1)) for i in range(n)] for t in range(L)]
    faces=grid(L,n,caps=False)+[tuple(range((L-1)*n,L*n))]
    scalp=mesh('发髻 · 梳理层',[p for row in cap for p in row],faces,silk[1])
    solid(hair_uv(scalp,L,n),.063)
    for s in (-1,1):
        def side(pts):return [(s*x,y,z) for x,y,z in pts]
        for j,(y,a) in enumerate([(.192,.14)]):
            sweep(side([(1.883,y+.19,1.039),(2.218,y+.273,.13),(2.242,y+.312,-.90),(2.18,y-.012,-1.415),(1.975,y-.257,-1.793),(1.721,y-.402,-1.968),(1.078,y-.374,-1.694)]),
                [.231,.465,.506,.54,.531,.4,.011],[.256,.412,.554,.541,.387,.231,.021],j+1,V((s,.53,0)),tag="耳后 · 内卷")
        sweep(side([(1.641,.561,-.937),(1.634,.198,-1.749),(1.948,-.119,-2.073),(2.308,-.32,-2.105),(2.756,-.48,-1.911),(3.021,-.509,-1.535),(3.108,-.478,-1.204)]),
            [.171,.484,.556,.559,.463,.24,.0003],[.296,.681,.820,.763,.502,.251,.0003],1,-Y,n=78,tag="叶尖 · 外翻长卷")
        sweep(side([(1.519,-1.421,-1.319),(1.711,-1.382,-1.809),(2.115,-1.281,-2.026),(2.547,-1.094,-2.014),(2.916,-.812,-1.731),(3.068,-.548,-1.327)]),
            [.001,.225,.322,.292,.178,.002],[.002,.186,.228,.229,.146,.001],2,tag='内侧小卷',strength=.021)
        sweep(side([(1.486,-.828,2.319),(1.832,-.876,1.436),(1.944,-1.081,.644),(2.061,-1.236,-.102),(1.955,-1.239,-.393),(1.846,-1.274,-.818)]),[.145,.326,.254,.135,.083,.006],[.15,.311,.336,.197,.112,.002],1,(-.42*s,-1.,0),tag="鬓边细发")
        sweep(side([(1.69,.064,2.387),(2.08,-.191,1.62),(2.354,-.339,.815),(2.415,-.197,.079),(2.351,.132,-.568)]),[.087,.468,.542,.464,.009],[.097,.228,.191,.173,.006],2,(s,-.12,0),tag='发箍后 · 鬓发')
    # the velvet band passes behind the side-swept fringe
    path=[]
    for a in np.linspace(-.245,pi+.245,91):
        y=.186-.927*sin(a)
        f=sqrt(1-((y-.235)/2.412)**2)
        path.append((-2.804*cos(a)*f,y,.33+3.171*sin(a)*f))
    tube('墨玉发带',path,.236,band,n=30,k=1,up=Y,d=.115)
    for j in [-1,1]:
        trim=[(x*.996,y+j*.173,z+.014) for x,y,z in path]
        tube('发带细滚边',trim,.033,band,n=8,k=1)
    # fringe: part on the left, one crescent on the right and two small locks at the left temple
    sweep([(-1.223,-1.076,2.423),(-1.809,-1.464,2.14),(-2.299,-1.378,1.46),(-2.461,-1.246,.869),(-2.356,-1.291,.321),(-2.009,-1.358,-.085)],
         [.146,.321,.327,.278,.241,.003],[.161,.258,.317,.242,.192,.001],1,tag='额角 · 后')
    sweep([(-1.136,-1.174,2.743),(-1.647,-1.564,2.24),(-1.971,-1.669,1.443),(-1.99,-1.716,.791),(-1.846,-1.678,.31),(-1.551,-1.711,-.092)],
         [.03,.433,.502,.417,.243,.003],[.041,.256,.281,.274,.173,.002],2,tag='额角 · 前')
    sweep([(-1.114,-1.446,2.451),(-1.368,-1.74,1.754),(-1.416,-1.951,1.059),(-1.181,-2.073,.564),(-.868,-2.091,.173)],
        [.124,.373,.322,.204,.001],[.15,.264,.284,.196,.002],1,tag='小钩 · 鬓前')
    sweep([(-1.209,-.836,2.706),(-1.139,-1.511,2.189),(-.743,-1.936,1.424),(-.065,-2.059,.916),(.864,-2.02,.65),(1.644,-1.732,.617),(2.211,-1.457,.796)],
        [.146,.335,.482,.564,.473,.273,.001],[.133,.271,.292,.318,.24,.185,.002],1,tag='侧分 · 内缘')
    sweep([(-1.419,-.841,2.503),(-1.131,-1.205,2.453),(-.581,-1.551,2.181),(.269,-1.898,1.594),(1.079,-1.86,1.166),(1.853,-1.739,.941),(2.372,-1.497,.987),(2.803,-1.192,1.267)],
        [.134,.641,1.026,1.221,.996,.721,.365,.001],[.223,.641,.747,.727,.632,.477,.247,.002],2,n=124,k=9,tag='主刘海 · 弦月',strength=.018)
    sweep([(-.674,-.741,2.861),(-1.014,-1.119,3.12),(-1.26,-1.423,3.068),(-1.359,-1.751,2.849),(-1.287,-1.897,2.557),(-1.065,-1.968,2.238),(-.679,-1.913,1.887)],
        [.002,.135,.19,.209,.193,.113,.001],[.003,.116,.167,.186,.136,.065,.002],3,n=51,tag='发旋 · 拂起')
hair_remaster()
