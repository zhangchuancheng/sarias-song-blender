"""Tailored clothes for a seated pose, in coordinates relative to the cut stump."""
# Follow each knitted panel's own centre line, including the elbow bend. Yarn
# loops share their gauge across different radii, with a UV seam at the underarm.
def stocking_stitch():
    m=mat('松针 · 平针毛线','45472b',.776,spec=.24,sheen=.167)
    t=m.node_tree;b=t.nodes.get('Principled BSDF')
    b.location=(863,396);t.nodes.get('Material Output').location=(1168,396)
    def op(kind,a,v,x,y):
        n=node(t,'ShaderNodeMath',x,y);n.operation=kind
        t.links.new(a,n.inputs[0])
        if isinstance(v,(int,float)):n.inputs[1].default_value=v
        elif v is not None:t.links.new(v,n.inputs[1])
        return n.outputs[0]
    coord=node(t,'ShaderNodeTexCoord',-2010,135)
    sep=node(t,'ShaderNodeSeparateXYZ',-1820,312);t.links.new(coord.outputs['UV'],sep.inputs[0])
    warp=op('MULTIPLY',sep.outputs[0],tau*128,-1610,538)
    weft=op('MULTIPLY',sep.outputs[1],tau*128,-1610,-18)
    ply=op('COSINE',warp,None,-1400,249)
    fine=op('COSINE',op('MULTIPLY',warp,2.,-1400,547),None,-1190,547)
    ribs=op('ADD',op('MULTIPLY',fine,-.127,-979,547),op('MULTIPLY',ply,.205,-979,273),-759,452)
    arcs=op('COSINE',op('SUBTRACT',weft,op('MULTIPLY',ply,3.21,-1190,31),-979,20),None,-759,20)
    yarn=op('ADD',ribs,op('MULTIPLY',arcs,.191,-549,20),-349,374)
    noise=node(t,'ShaderNodeTexNoise',-555,-218)
    t.links.new(coord.outputs['Object'],noise.inputs[0]);P(noise,'Scale',74.);P(noise,'Detail',2.);P(noise,'Roughness',.62)
    pile=op('MULTIPLY',noise.outputs[0],.44,-341,-216)
    weave=op('ADD',op('ADD',yarn,pile,-121,190),.28,89,190)
    ramp=node(t,'ShaderNodeValToRGB',323,448)
    for elem,pos,c in zip(ramp.color_ramp.elements,(.017,.91),('33361e','585a35')):
        elem.position=pos;elem.color=col(c)
    t.links.new(weave,ramp.inputs[0]);t.links.new(ramp.outputs[0],b.inputs['Base Color'])
    bn=node(t,'ShaderNodeBump',568,73);P(bn,'Strength',.402);P(bn,'Distance',.009)
    t.links.new(weave,bn.inputs['Height']);t.links.new(bn.outputs[0],b.inputs['Normal'])
    return m

def dress_uv(o,N,columns,closed=True):
    d=o.data;nr=len(d.vertices)//N
    points=np.empty(len(d.vertices)*3,dtype=np.float32)
    d.vertices.foreach_get('co',points);points=points.reshape(nr,N,3)
    delta=points[1:]-points[:-1]
    length=np.zeros(nr,dtype=np.float32)
    length[1:]=np.cumsum(np.sqrt((delta*delta).sum(axis=2)).mean(axis=1))/(.052*128)
    spans=N if closed else N-1
    u0=np.tile(np.arange(spans),(nr-1,1)).ravel()*(columns/(128*spans))
    u1=u0+columns/(128*spans)
    v0=np.repeat(length[:-1],spans);v1=np.repeat(length[1:],spans)
    data=np.stack((u0,v0,u1,v0,u1,v1,u0,v1),axis=1).ravel()
    uv=d.uv_layers.new(name='线圈走向')
    vals=np.zeros(len(uv.data)*2,dtype=np.float32);vals[:len(data)]=data
    uv.data.foreach_set('uv',vals)
    return o

# Each item has its own surface finish, from soft-matte twill to pressed hide.
knit=stocking_stitch()
fir=mat('冷杉 · 罗纹羊毛','55572f',.725,noise=('393c20','656737',16.),sheen=.127,bump=(51,.011,.37))
warp_green=mat('林叶 · 橄榄斜纹布','7a883c',.662,noise=('647635','899244',6.3),sheen=.071,bump=(48,.009,.33))
broadcloth=mat('月桂 · 领边','75863b',.678,noise=('62712d','8a9749',6.8),sheen=.08,bump=(38,.007,.34))
welt_green=mat('叶尖 · 缎带','89934a',.649,noise=('666f31','98a052',12.),sheen=.087,bump=(27,.009,.37))
tassel_yarn=mat('松球 · 肩穗','585d2e',.548,noise=('52552c','72713b',13),bump=(36,.011,.28))
piping=mat('麦穗 · 暖金滚绳','ac8e3d',.49,spec=.30,bump=(46,.006,.2))
floss=mat('螺纹 · 嫩苗','adb453',.66,sheen=.078,bump=(49,.007,.24))
belt_hide=mat('鞍皮 · 栗壳色','674032',.533,noise=('512e26','794937',19),bump=(38,.010,.45),coat=.036)
belt_rim=mat('鞍皮 · 擦色','955d40',.51,bump=(39,.007,.29))
boot_felt=mat('垫布 · 山毛榉','555b2d',.678,noise=('474d21','646833',11),bump=(39,.009,.377))
russet=mat('鞋头 · 栗棕皮','8a4c2c',.496,noise=('7b4027','9a5b39',22),bump=(37,.013,.48),coat=.063)
chestnut=mat('鞋底 · 褐木','683721',.582,noise=('592b1b','713e26',10),bump=(24,.009,.32))
warm_thread=mat('蜂蜡线','d39b59',.67,sheen=.07)
brass=mat('黄铜 · 橡子','c18a49',.363,.266,coat=.05)
honey=mat('木牌 · 蜜色','e7ae5a',.472,noise=('d79b48','e2b265',9),bump=(35,.007,.261))
stamp=mat('印色 · 烟褐','72391d',.613)
def cut_panel(name,rows,ma,thickness,rev=False,A=None):
    nr=len(rows);n=len(rows[0]);faces=[]
    for j in range(nr-1):
        for i in range(n-1):
            k=n*j+i;q=(k,k+1,k+n+1,k+n)
            faces.append(q[::-1] if rev else q)
    return solid(mesh(name,[p for row in rows for p in row],faces,ma,A),thickness)

def fern_scroll(name,point,s,relief=.027):
    # A tapering open curl. Variable width follows the direction of the needle.
    pts=[];width=[]
    for j in range(52):
        t=j/51;a=-.53*pi+2.235*pi*t
        r=.992-.861*t
        pts.append(point(s*(r*cos(a)-.061),r*sin(a)+.126))
        width.append(relief*(.02+.98*sm(6.6*t)*sm((1.-t)*10.3))*(1.-.31*t))
    tube(name,pts,width,floss,n=9,k=1)

def lapel(s):
    # Bias-cut lapel: centre, local width and outward normal for every section.
    points=[(.004,-1.406,2.967),(.311,-1.379,3.188),(.659,-1.244,3.487),(.968,-1.054,3.853),(1.15,-.815,4.242),
            (1.092,-.484,4.509),(.894,.062,4.512),(.69,.307,4.381),(.408,.481,4.238),(-.026,.531,4.216)]
    widths=[.008,.206,.302,.334,.345,.336,.298,.279,.212,.196]
    normals=[(0,-1,.09),(.13,-1,.162),(.451,-1,0),(.68,-1,.191),(.741,-.87,.617),(.414,-.363,1),(.231,.401,1),(.195,.79,.6),(.286,1,.289),(0,1,.1)]
    curve=cv(points,9);ns=cv(normals,9);ws=scalars(widths,len(curve),9,False)
    T=[]
    for i,p in enumerate(curve):
        forward=unit(curve[min(i+1,len(curve)-1)]-curve[max(0,i-1)])
        side=unit(forward.cross(ns[i]));out=unit(side.cross(forward))
        T.append((p,side*ws[i],out))
    def pos(t,u,h=0.):
        x=sat(t/9)*(len(T)-1);i=min(int(x),len(T)-2);f=x-i
        p,side,out=[a.lerp(b,f) for a,b in zip(T[i],T[i+1])]
        v=p+u*side+out*(.051*sm(t*1.29)*(1.-u*u)+h)
        return V((v.x*s,v.y,v.z))
    rows=[[pos(j/9,2*i/12-1) for i in range(13)] for j in range(len(curve))]
    cut_panel('翻领 · 斜裁',rows,broadcloth,.083,s<0)
    for u in (-.97,.97):
        pts=[pos(j/9,u,.043+.018*(1.-sm(j/9))) for j in range(len(curve))]
        tube('翻领 · 麦穗滚边',pts,[.027+.026*sm(j/9) for j in range(len(pts))],piping,n=12,k=1)
    for j in range(6):
        t=1.286+1.297*j
        fern_scroll('翻领 · 蕨卷刺绣',lambda a,b:pos(t+.469*a,.677*b,.044),1 if j%2 else -1,.031)

def skirt():
    # The two front edges climb up towards the belt buckle; a split down the
    # middle lets the tunic rest over the rounded tops of the breeches.
    def lower(a,f):
        c=cos(a);s=sin(a);p=sat(c)
        r=1.932+.042*cos(8*a)+.059*sm(-c*1.60)
        d=1.328+.867*sm(p*1.73)+.037*cos(6*a)+.151*sm(-c*1.56)
        lift=sm((c+.194)*1.311)
        jewel=exp(-(a/.201)**2)
        z=.531+1.126*lift+.045*cos(8*a)+.405*jewel
        x0=s*r+.049*jewel
        y0=-.108-c*d+.819*jewel
        w=sin(pi*f)*(.042+.031*cos(7*a)+.103*sm(-c*1.87))
        return V((lerp(x0,1.202*s+.031*jewel,f)+w*s,lerp(y0,-.281-.932*c,f)-w*c,lerp(z,2.253-.061*jewel-(.124*s*sm(c*2.08) if side<0 else 0.),f)+w*.42))
    def bound(a,t,clearance):
        dx=unit(lower(min(pi,a+.001),t)-lower(max(0.,a-.001),t))
        dy=unit(lower(a,min(1.,t+.001))-lower(a,max(0.,t-.001)))
        return lower(a,t)+unit(dx.cross(dy))*clearance
    for side in [-1,1]:
        def pos(a,f,h=0):
            v=lower(a,f) if h==0 else bound(a,f,h)
            return V((side*v.x,v.y,v.z))
        def curve(t,h):
            return [pos(pi*j/108,t,h) for j in range(109)]
        cut_panel('围摆 · 开衩', [curve(j/22,0) for j in range(23)],warp_green,.088,side<0)
        cut_panel('围摆 · 绸边',[curve(.17*j/5,.042) for j in range(6)],welt_green,.019,side<0)
        tube('围摆 · 缎绳',curve(0,.013),.047,welt_green,n=11,k=1)
        tube('围摆 · 绣线',curve(.169,.049),.044,piping,n=11,k=1)
        tube('围摆 · 内襟',[pos(0,j/23,.036) for j in range(24)],.039,piping,n=11,k=1)
        for j,a0 in enumerate([.467,.92,1.46,1.94,2.395,2.9]):
            fern_scroll('围摆 · 新蕨刺绣',
                lambda u,v:pos(a0+(.179 if j<2 else .224)*u,.505+(.267 if j<2 else .184)*v,.052),(-1)**j,.039)
    tube('围摆 · 合缝',[bound(pi,j/29,.045) for j in range(30)],.021,welt_green,n=8,k=1)
    tube('衣襟 · 横扣',[(-.158,-1.481,2.139),(0,-1.552,2.163),(.158,-1.481,2.139)],.056,piping,n=12,k=6)

def belt(suit_profile):
    # Two burnished straps crossing at the buckle, with a softer bevel along
    # the long edges. Tail pieces lie over the embroidery at different angles.
    for j in (0,1):
        def pos(a,h,n):
            c=cos(a);s=sin(a)
            z=2.46+.129*s*(1-2*j)+(j-.5)*.17+h
            flare=sm((2.357-z)/.369)
            rx,ry,cy=slices(suit_profile,z)
            wrap=.037+n+j*(.035+.041*(1.-sm(abs(.17-.258*s)/.325)))
            return V(((rx+wrap+.156*flare)*s,cy-(ry+wrap+(.164+.204*sm(c))*flare)*c,z))
        rim=[(.025,-.124),(.055,-.102),(.056,.103),(.025,.124),(-.055,.113),(-.064,.091),(-.064,-.095),(-.052,-.113)]
        rows=[[pos(i*tau/108,h,v) for v,h in rim] for i in range(108)]
        mesh('腰带 · 绕圈',[p for row in rows for p in row],grid(108,len(rim),False,True,True),belt_hide)
        for h in [-.101,.097]:
            loopline('腰带 · 擦色收边',[pos(i*tau/108,h,.047) for i in range(108)],.017,belt_rim,n=8)
    tube('腰带 · 活扣',[(.313,-1.117,2.669),(.319,-1.303,2.679),(.335,-1.412,2.541),(.354,-1.425,2.335),(.349,-1.379,2.257)],
        [.127,.149,.161,.151,.126],belt_hide,k=5,n=16,d=[.048,.068,.067,.066,.042])
    for s in (-1,1):
        p=[(.341,-1.385,2.437),(.366+.082*s,-1.523,2.367),(.397+.123*s,-1.791,2.156),
           (.404+.179*s,-2.108,1.959),(.416+.251*s,-2.291,1.808),(.421+.263*s,-2.368,1.688-.062*s),(.421+.27*s,-2.37,1.618-.079*s)]
        a=cv(p,5);w=[.118*(1-.2*sm((i/30.-.915)*12)) for i in range(len(a))]
        rows=[]
        for i,(u,v,t) in enumerate(frames(a,X)):
            rows.append([a[i]+u*w[i]*x+v*.047*y for x,y in [(.853,-1.),(1.,-.72),(1.,.72),(.853,1.),(-.853,1.),(-1.,.72),(-1.,-.72),(-.853,-1.)]])
        bevel(rings('腰带 · 垂带',rows,belt_hide),.009,2,39,False)
        for k in (3,4):
            tube('垂带 · 镶边',[row[k] for row in rows],.012,belt_rim,k=1,n=7)
    for j,m in enumerate([red,gold,jade]):
        size=[(.156,.153,.167),(.117,.121,.153),(.146,.136,.152)][j]
        ball('腰珠 · 朱砂、琥珀、青桑石',(.098+j*.258,-1.585+.033*j,2.417-j*.026),size,m,N=30)

def pendant():
    side=[(.001,-1.473,3.942),(.163,-1.411,3.973),(.319,-1.323,4.066),(.467,-1.227,4.23),(.559,-1.102,4.426),
          (.676,-.847,4.587),(.705,-.525,4.665),(.647,-.169,4.671),(.429,.104,4.687),(.001,.191,4.704)]
    full=[(-x,y,z) for x,y,z in side[::-1]]+side[1:]
    loopline('颈绳 · 琥珀色',full,.046,belt_rim,k=4,n=11)
    for s in (-1,1):
        for j in [1,2,3,5,7]:
            x,y,z=side[j]
            r=[0,.084,.063,.072,0,.061,0,.058][j]
            ball('绳结 · 木珠',(s*x,y,z),r,brass if j in [1,3,7] else belt_rim,N=16)
    A=tr((0,-1.537,3.627))@rot(-9.,-4.,1.5)
    ball('木牌 · 吊环',(0,.009,.313),(.086,.094,.092),brass,A,N=20)
    cuboid('木牌 · 金框',(0,0,0),(.402,.126,.483),brass,A,b=.058,n=5)
    cuboid('木牌 · 琥珀芯',(0,-.056,.004),(.329,.058,.409),honey,A,b=.028,n=5)
    scroll=[(.059,.066),(.073,.089),(.04,.109),(-.029,.112),(-.071,.087),(-.071,.049),(-.048,.028),(.046,-.001),(.064,-.041),(.043,-.085),(-.003,-.111),(-.066,-.097),(-.07,-.072),(-.055,-.062)]
    tube('S · 烙印',[(x,-.086,z) for x,z in scroll],.0169,stamp,A,n=9,k=4)
    ball('S · 端点',(scroll[-1][0],-.086,scroll[-1][1]),.021,stamp,A,N=12)

def suit():
    bodypart('04 · Clothes | 松针与秋叶')
    o=lathe('针织内衫',[(.37,1.1,.79,0),(.91,1.4,.96,0),(1.49,1.29,.95,-.07),(2.6,1.03,.759,-.28),(3.71,1.22,.86,-.412),(4.169,1.288,.79,-.40),(4.46,.93,.692,-.471),(4.71,.63,.54,-.5),(5.42,.59,.47,-.612)],knit,N=64,k=4)
    dress_uv(o,64,96)
    o=lathe('高领',[(4.28,.69,.64,-.425),(4.57,.632,.607,-.46),(4.802,.721,.66,-.514),(4.993,.696,.62,-.543),(5.16,.58,.52,-.6)],knit,N=64,k=4)
    dress_uv(o,64,62)
    for j in range(38):
        a=tau*j/38
        tube('细罗纹',[(x*cos(a),q+y*sin(a),z) for z,x,y,q in [(4.48,.627,.60,-.47),(4.69,.685,.633,-.484),(4.828,.707,.652,-.525),(4.956,.691,.609,-.543)]],.025,fir,n=7,k=2)
    suit_profile=[(1.53,1.47,1.08,-.104),(1.83,1.374,1.00,-.173),(2.09,1.224,.923,-.233),(2.37,1.125,.852,-.284),(2.67,1.181,.899,-.327),(3.19,1.254,.942,-.365),(3.734,1.303,.919,-.392),(4.089,1.371,.873,-.425),(4.327,1.268,.738,-.442),(4.44,.976,.633,-.446),(4.49,.695,.581,-.484)]
    lathe('绿袍 · 收腰',suit_profile,warp_green,N=64,k=4)
    rows=[]
    for z in np.linspace(3.21,4.485,32):
        rx,ry,cy=slices(suit_profile,z)
        w=min(.94*rx,(z-3.116)*.943)
        rows.append([(x,cy-ry*sqrt(1.-(x/rx)**2)-.031-.041*sm((3.573-z)/.343),z) for x in np.linspace(-w,w,41)])
    dress_uv(cut_panel('针织里襟',rows,knit,.023),41,26,False)
    for s in (-1,1):lapel(s)
    skirt();belt(suit_profile);pendant()

def shoulder_tassels(s,arm,elbow):
    axis=unit(elbow-arm)
    e=unit(X*s-axis*axis.dot(X*s));f=axis.cross(e)*s
    def centre(t):
        return arm.lerp(elbow,t)+(.182*e+.106*Z)*sin(min(1.,t/.55)*pi)
    def band(t,a,r):
        return centre(t)+r*(cos(a)*e+sin(a)*f)
    for layer in (1,0):
        t0=.123+.232*layer
        spread=1.599-.418*layer
        def root(a):return t0+.055*sin(a)+.046*(1.-cos(a))+.017*layer
        def radius(a):return .542+.067*cos(a)+.016*(1-layer)
        pts=[band(root(a),a,radius(a)) for a in np.linspace(-spread,spread,56)]
        tube('肩饰 · 穗绳',pts,.061,fir,n=12,k=1,ridge=lambda a,t:1+.055*cos(a*3+104*t))
        count=5 if layer else 7
        for j in range(count):
            a=(j/(count-1)-.5)*2.*(spread-.107)+.032*(1-layer)
            t=root(a)
            end=band(t,a,radius(a))
            ball('肩饰 · 穗结',end,(.111,.104,.107),tassel_yarn,N=14)
            for k in (-1,1):
                tilt=.019*sin(a*4+s+j*.477)
                edge=a+.079*k
                out=cos(edge)*e+sin(edge)*f
                tangent=cos(edge)*f-sin(edge)*e
                u=end+.046*k*tangent
                fall=unit(axis+.534*out-.794*Z+.462*e)
                d=(.405+.052*layer+tilt)*fall+.026*k*tangent
                pt=u+d
                tuft=[u,u+.109*d+.013*out,u+.57*d+.029*out,pt+.006*out,pt+.024*fall,pt+.027*fall]
                tube('肩饰 · 双层短流苏',tuft,[.041,.048,.066,.076,.068,.043],tassel_yarn,k=3,n=19,up=tangent,
                     d=[.046,.049,.067,.082,.069,.038],ridge=lambda a,t:1+.057*cos(a*6+.441*t)+.021*sin(a*3+t))
                ball('肩饰 · 折丝',pt+.021*fall,(.041,.046,.041),fir,N=10)

def bracer(wrist,axis):
    # Tapered wrist guard, small enough to leave the wool forearm visible.
    A=tr(wrist)@axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    lathe('护腕 · 植鞣革',[(-.737,.382),(-.716,.459),(-.666,.473),(-.61,.46),(-.24,.422),(-.138,.409),(-.092,.414),(-.035,.411),(.079,.329),(.201,.283)],belt_hide,A,N=56,k=3)
    for f,r in [(-.666,.471),(-.077,.412)]:
        oval('护腕 · 擦色滚边',(0,0,f),r,r,.026,belt_rim,A,N=56,n=10)
    for j in range(18):
        a=j*tau/18
        tube('护腕 · 皮革压线',[(.456*cos(u),.456*sin(u),-.578) for u in (a,a+.061,a+.132)],.012,warm_thread,A,n=7,k=1)
    front=A.to_3x3().transposed()@(-Y)
    for j in range(3):
        a0=atan2(front.y,front.x)+tau*j/3
        path=[];width=[]
        for k in range(49):
            t=k/48;phi=2.514*pi*t;d=(1.-.879*t)
            z=-.355+.224*d*cos(phi);a=a0+.598*d*sin(phi);r=.405-.093*z
            path.append((cos(a)*r,sin(a)*r,z))
            width.append(.026*(.211+.789*sm(t*11.4))*(1-.25*t))
        tube('护腕 · 古藤压纹',path,width,belt_rim,A,n=10,k=1)

def arms():
    for s in [-1,1]:
        bodypart('04 · Clothes | 松针与秋叶')
        wrist=wrist_targets[s]
        arm=V((1.274*s,-.367,4.011))
        elbow=V((s*(2.129 if s<0 else 2.038),-1.871 if s<0 else -2.042,2.691 if s<0 else 2.769))
        # Solve the two elbows on the circle defined by the shoulder and wrist.
        # Both sides keep the same upper- and lower-arm lengths.
        length=(wrist-arm).length;u=unit(wrist-arm)
        v=unit(elbow-arm-u*(elbow-arm).dot(u))
        q=(2.2**2-2.23**2+length**2)/(2*length)
        elbow=arm+u*q+v*sqrt(2.2**2-q**2)
        print('Arm',s,'wrist',wrist,'elbow',elbow,'lengths',round((elbow-arm).length,4),round((wrist-elbow).length,4))
        axis=unit(wrist-elbow);down=unit(elbow-arm)
        # Use an arc rather than a sharp tube corner at the elbow. The sleeve
        # pleats grow towards the inside bend and ease away on the upper arm.
        turn=acos(max(-1.,min(1.,down.dot(axis))))
        radius=.665
        inset=radius*math.tan(turn/2.)
        q=elbow-inset*down
        normal=unit(down.cross(axis));side=normal.cross(down)
        def bent(t):return q+radius*(sin(turn*t)*down+(1.-cos(turn*t))*side)
        def centre(t):return arm.lerp(elbow,t)+V((s*.129,0,.109))*sin(t*pi/.55)
        line=[arm+V((-s*.317,.08,.079)),arm,centre(.137),centre(.26),centre(.423),q]
        rr=[.27,.546,.566,.568,.531,.504]
        # Keep knot spacing even at the bend, especially on the longer sleeve.
        if (q-line[-2]).length>.453:
            line.insert(-1,q-.251*down+V((.024*s,0.,.02)))
            rr.insert(-1,.517)
        for j in range(1,8):
            line.append(bent(j/7));rr.append(.506+.023*sin(pi*j/7))
        forearm=line[-1]
        steps=max(4,round((forearm-wrist).length/.244))
        for j in range(1,steps+1):
            p=forearm.lerp(wrist,j/steps);d=(p-wrist).length
            line.append(p);rr.append(.319+.115*min(1.,d/.819)+.038*sm((d-.741)/.357))
        def cloth(a,t):
            return 1.+.0082*sin(a*21+t*1.2)+.023*cos(83*t+sin(a)*1.85)*exp(-((t-.561)/.203)**2)
        o=tube('罗纹袖身',line,rr,knit,n=76,k=4,up=X,ridge=cloth)
        dress_uv(o,76,51)
        bracer(wrist,axis)
        shoulder_tassels(s,arm,elbow)
if mode!='head':suit();arms()

def knee(s,kp,pose):
    # Constant-radius centre bend. The front contour swells a little at the
    # kneecap. The back stays open even for the leg that kicks forward.
    hip=V((.742*s,-.41,.856));forward=unit(kp-hip)
    shin=pose.to_3x3()@(-Z)
    side=unit(forward.cross(shin));down=side.cross(forward)
    turn=acos(max(-1.,min(1.,forward.dot(shin))))
    radius=.718
    reach=radius*math.tan(turn/2.)
    start=kp-forward*reach
    centre=start+down*radius
    rows=[];colors=[]
    base=col('ffc593');warm=col('f7886b')
    def append(p,out,rx,ry,f):
        row=[]
        for a in np.arange(64)*(tau/64):
            k=gauss((f-.676)/.429,cos(a)*1.87)*sat(sin(a))
            colors.append(interp(base,warm,.174*k))
            row.append(p+side*(rx*cos(a))+out*(ry*sin(a)))
        rows.append(row)
    for t in np.arange(16)/16:
        w=lerp(.663,.601,sm(t))
        append(hip.lerp(start,t),-down,w,w+.014*(1-sm(t)),t-1.)
    for f in np.arange(29)/28:
        a=f*turn;out=sin(a)*forward-cos(a)*down
        w=lerp(.601,.528,sm(f));bulge=sin(pi*f)**2
        append(centre+out*(radius+.069*bulge),out,w+.025*bulge,w+.061*bulge,f)
    for t in np.linspace(reach,2.383,22)[1:]:
        w=.528-.149*sm((t-.867)/1.427)
        append(kp+shin*t,side.cross(-shin),w,w+.009*sm((t-.866)/.67),1+t-reach)
    rings('膝盖与小腿',rows,blush,paint=colors)

def breeches(s):
    turn=tr((s*.736,-.31,.849))@rot(90,0,1.25*s)
    o=lathe('灯笼短裤',[(-1.33,.158,.154),(-1.024,.668,.65),(-.529,.864,.83),(.162,.865,.864),(1.13,.82,.797),(1.699,.776,.746),(1.897,.709,.692),(1.934,.658,.654)],knit,turn,k=4,N=68)
    dress_uv(o,68,79)
    rows=[]
    for z,rx,ry in cv([(1.68,.708,.705),(1.715,.783,.761),(1.763,.804,.787),(1.921,.796,.778),(1.979,.756,.736),(1.99,.651,.634)],4):
        row=[]
        for a in np.arange(184)*(tau/184):
            edge=1.+.0136*cos(46*a+.177*z)+.004*cos(9*a)
            row.append((rx*edge*sin(a),-ry*edge*cos(a),z+.009*cos(a*3)))
        rows.append(row)
    rings('裤边 · 宽罗纹',rows,fir,turn)
    oval('裤脚线',(0,0,1.714),.775,.757,.023,fir,turn)

def boot(A):
    # One last defines every line on the boot. The toe, quarters and shaft
    # meet on one continuous surface, with the seam following the instep.
    last=[(.201,.751,1.211,-.548),(.241,.758,1.211,-.545),(.342,.756,1.203,-.54),(.559,.727,1.153,-.513),
          (.732,.673,1.053,-.451),(.892,.612,.929,-.345),(1.017,.568,.775,-.209),(1.159,.546,.628,-.102),
          (1.356,.538,.551,-.013),(1.572,.543,.536,.013),(1.812,.566,.569,.009),(2.05,.595,.601,-.001),
          (2.191,.615,.619,-.005),(2.391,.626,.635,-.006)]
    def p(a,z,dh=0):
        rx,ry,dy=slices(last,z)
        k=.831+.169*sm((z-.423)/.931)
        return V(((rx+dh)*sp(sin(a),k),dy-(ry+dh)*sp(cos(a),k),z))
    def seam(a):
        return .217+.846*sat(1.-(abs(a)/1.501)**2.37)**.743
    # Revolve in two bands. The first reaches the seam and the second
    # continues up the leg. Fix the toe colour by region directly in the mesh.
    rows=[];idx=[];N=96
    for j in range(57):
        row=[]
        for i in range(N):
            a=tau*i/N;cut=max(.239,seam(min(a,tau-a)))
            z=lerp(.217,cut,j/17) if j<=17 else lerp(cut,2.391,(j-17)/39)
            row.append(p(a,z))
            if j<56:
                idx.append(int(j<17 and min(i+.5,N-i-.5)*tau/N<1.502))
        rows.append(row)
    rings('靴筒与栗色皮鞋头',rows,[boot_felt,russet],A,idx=idx+[0,0])
    shape=[(-.047,.642,1.091,-.491),(-.009,.739,1.194,-.524),(.057,.761,1.221,-.545),(.157,.762,1.222,-.545),(.212,.753,1.216,-.545),(.234,.74,1.197,-.544)]
    lathe('靴底',shape,chestnut,A,N=72,k=3,power=.827)
    loopline('靴底 · 沿条',[p(a,.221,.003) for a in np.arange(96)*(tau/96)],.021,russet,A,n=9)
    for j in range(27):
        a=j*tau/27
        pts=[p(a+t,.287,.005) for t in np.linspace(-.072,.072,7)]
        tube('鞋头 · 蜡线缝迹',pts,[.012,.027,.028,.028,.028,.027,.012],warm_thread,A,n=9,k=1)
    for j in range(6):
        cuboid('防滑纹',(0,-1.321+j*.326,-.055),(1.011 if j not in (0,5) else .858,.118,.057),chestnut,A,b=.025)
    angle=np.linspace(-1.495,1.495,83)
    tube('鞋面 · 叶缘',[p(a,seam(a),.019)+Z*.014 for a in angle],[.061*(.48+.52*sm((1.521-abs(a))/.39)) for a in angle],piping,A,n=12,k=1)
    for s in (-1,1):
        tube('靴筒 · 叶脉',[p(.604*s,z,.012) for z in np.linspace(seam(.604)+.014,2.163,30)],.035,piping,A,n=10,k=1)
    # Two folded leaf pairs and a small bud between the upright seams.
    tube('靴筒 · 茎',[p(0,z,.014) for z in np.linspace(1.067,1.949,22)],.014,floss,A,n=8,k=1)
    for j,z in enumerate((1.086,1.266,1.512)):
        for s in (-1,1):
            h=.082 if j==0 else .166
            pts=[p(s*.277*t,z+h*t+.021*sin(pi*t),.021) for t in np.linspace(0,1,13)]
            tube('靴筒 · 嫩芽刺绣',pts,[.003+.049*sin(pi*t)**.78 for t in np.linspace(0,1,13)],floss,A,n=10,k=1,up=X,d=[.004+.019*sin(pi*t) for t in np.linspace(0,1,13)])
    # A folded upper edge with a true V-shaped notch, lined in dark wool.
    def collar(a,t):
        r=.59+.123*sm(t)+.018*t
        v=exp(-abs(sin(a*.5))*5.74)
        return V((r*sin(a),-r*cos(a),2.092+t*.563-(.117+.297*t)*v))
    rows=[[collar(a,t) for a in np.arange(96)*(tau/96)] for t in (0,.143,.343,.648,.829,1.)]
    solid(rings('靴口 · 翻折',rows,boot_felt,A,False),.063)
    loopline('靴口 · 暖金滚边',[collar(i*tau/96,1.) for i in range(96)],.069,piping,A,n=13)
    roll=[]
    for t in [0,.161,.861,1]:
        row=[]
        for a in np.arange(96)*(tau/96):
            r=.634-.136*t
            row.append((r*sin(a),-r*cos(a),2.398-.164*exp(-abs(sin(a*.5))*7.21)-.053*t))
        roll.append(row)
    rings('靴筒 · 内衬',roll,fir,A,cap=False)
    # The lacing wraps around the heel before crossing the tongue.
    pts=[];spans=[]
    for a in np.linspace(-.625,tau+.625,124):
        q=min(a,tau-a)
        z=1.99+.221*math.tanh(1.72*q)
        dh=.047+.088*sm((a-pi)/2.88)*exp(-(q/.445)**2)
        pts.append(p(a,z,dh))
        spans.append(.056)
    tube('鞋带 · 交叉鞍皮',pts,spans,russet,A,n=12,k=1,up=Z,d=.042)
    tube('鞋带 · 擦色边',[v+.039*Z for v in pts],.016,belt_rim,A,n=8,k=1)

def legs():
    for s in (-1,1):
        bodypart('05 · Legs | 自然垂落的双腿')
        kp=V((s*.824,-3.353 if s==1 else -3.163,.74 if s<0 else .685))
        bootpose=tr(kp)@rot(3 if s<0 else -21,4 if s<0 else -5,10*s)
        knee(s,kp,bootpose)
        breeches(s)
        bodypart('06 · Boots | 系带短靴')
        boot(bootpose@tr((0,0,-3.853)))
if mode!='head':legs()
