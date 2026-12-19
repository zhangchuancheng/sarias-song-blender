# Fungi, flowers and tiny scale references scattered in the miniature.
ivory=mat('象牙白 · 菌柄','f0d9ad',.69,sss=.062,bump=(18,.019,.242))
ginger=mat('浅栗 · 伞盖','c67529',.414,noise=('985020','eeaa50',5),coat=.173)
gill=mat('浅褐 · 菌褶','bd8852',.79)
capred=mat('红鹅膏 · 樱桃釉','d33513',.33,noise=('af2410','ee4915',3),coat=.221)
clayred=mat('灵芝 · 栗','a3411c',.48,noise=('923418','e17837',3.84))
spots=mat('奶油白 · 菌斑','ffeac1',.635)
def mushroom(p,h,r,redspot=False,theta=0,phi=0):
    A=plant_fungus(p,rot(phi,theta,U(-21,21)),h,r)
    lathe('菌柄 · 雨后',[(-.091*h,.214*r),(.062*h,.312*r),(.298*h,.261*r),(.601*h,.191*r,.184*r,.036*r),(.688*h,.187*r),(.777*h,.26*r)],ivory,A,N=18,k=2)
    if redspot:
        lathe('伞裙',[(.494*h,.385*r),(.508*h,.399*r),(.561*h,.236*r),(.609*h,.173*r)],spots,A,N=22,k=3)
    g=A@tr((0,0,.698*h))
    cap=lathe('朱红斑伞' if redspot else '焦糖色伞盖',[(-.064*r,.829*r),(-.05*r,.993*r),(.019*r,r),(.337*r,.883*r),(.572*r,.682*r),(.739*r,.431*r),(.819*r,.13*r),(.821*r,.002*r)],capred if redspot else ginger,g,N=32,k=3)
    b=Batch()
    lathe('菌盖内壁',[(-.057*r,.941*r),(.027*r,.983*r),(.062*r,.607*r),(.017*r,.229*r)],ivory,g,N=28)
    for i,(x,y) in enumerate(polar(24)):
        b.pipe([(r*f*x,r*f*y,z*r) for f,z in [(.157,-.055),(.497,-.096),(.799,-.09),(.981,-.049)]],[r*.012,r*.026,r*.022,r*.007],gill,5)
    if redspot:
        for j in range(19):
            z=(j+.73)/20;z=.165+.83*z
            a=2.4*j;w=sqrt(1-z*z);x=cos(a)*w;y=sin(a)*w
            # Approximate a rounded patch on the actual curved cap profile.
            dist=np.interp(z,[.0,.337/.82,.572/.82,.739/.82,1.],[.999,.881,.678,.431,.032])
            q=V((cos(a)*dist,sin(a)*dist,z*.82))*r
            b.dot(q,U(.058,.125)*r,spots,9,(1,1,.731))
    b.finish('菌褶与斑点',A=g)
def shrooms():
    R.seed(3424)
    group(meadow+'/05 · Fungi | 林中菇群')
    for x,y,h,w,c,angle in [
        (-5.96,-7.6,1.987,.912,1,-11),(-5.244,-8.076,1.073,.537,1,12),(-6.592,-8.316,.811,.386,0,-14),
        (-3.481,-6.043,.858,.496,0,-12),(-2.94,-5.933,1.295,.517,0,8),(-2.549,-6.292,.676,.304,0,15),
        (3.456,-5.18,1.03,.536,0,10),(3.231,-5.698,.766,.367,0,-17),
        (8.72,-9.731,1.923,.738,1,8),(9.091,-9.709,1.201,.566,0,24),(8.144,-10.724,1.152,.505,1,-19),
        (12.774,-5.214,.931,.45,0,29),(13.376,-5.444,1.551,.512,0,13),
        (-10.283,-10.117,1.081,.64,0,11),(-10.795,-10.331,.743,.39,0,-12),
        (-3.734,14.773,1.619,.74,1,12),(-2.903,14.691,1.041,.459,1,8),(1.894,14.165,1.172,.63,0,-12),
        (2.764,14.849,.87,.313,0,16),(-13.437,4.754,1.564,.682,0,-20),
        (3.91,-13.953,.774,.413,0,-13),(4.181,-13.491,1.234,.481,0,11)]:
        mushroom(flatpoint(x,y,-.016),h,w,c,angle,U(-12,12))
    group(meadow+'/05 · Fungi | 林中菇群/扇形木耳')
    for x,y,z,w in [(-3.299,-3.816,2.614,.716),(-3.739,-3.167,2.146,.585),(-3.078,-4.103,2.061,.384),(3.367,-3.406,3.568,.532),(3.776,-3.007,3.981,.34),(-10.811,-2.139,5.264,.88),(-10.238,-2.001,4.66,.627),(-10.691,-2.136,4.313,.553),(11.44,-.138,4.791,.753),(11.897,-.138,5.13,.866)]:
        if abs(x)>9:
            # Brackets protrude from the outside of the trunk flare.
            surface=rock_idx.ray_cast(V((x,-6,z)),Y,11)[0]
            assert surface is not None,(x,z)
            y=surface.y-w*.173
        A=tr((x,y,z))@rot(U(-12,6),U(-6,11),U(-15,15))
        ball('菌托',(0,0,-.021),(w,w*.924,w*.134),ivory,A,24)
        ball('蜜色层孔菌',(0,0,w*.079),(w*.976,w*.899,w*.172),clayred,A,24)
        oval('菌纹',(0,0,w*.187),w*.753,w*.69,w*.024,ginger,A,28,n=6)
white=mat('雏菊 · 象牙白','fff4d4',.43,leaf=.195,emit=.107)
white2=mat('木香 · 月牙白','f9fbfb',.455,leaf=.235,emit=.09)
azure=mat('勿忘我 · 浅蓝','6fc4f6',.446,leaf=.146,emit=.155)
azure2=mat('勿忘我 · 湖蓝','438dff',.446,leaf=.13,emit=.2)
bluebell=mat('风铃 · 紫菀','ac8eff',.53,leaf=.194,emit=.105)
cup=mat('春菊 · 明黄','ffbf14',.54,leaf=.19,emit=.069)
pollen=mat('花蕊 · 杏黄','eb7614',.468)
def petals(b,p,r,m,dir,n=5):
    v=unit(dir);x0=unit(v.cross(X if abs(v.dot(X))<.75 else Y));y0=v.cross(x0)
    u=U(0,tau)
    # Slightly overlapping spoon-shaped petals. Roll each lip outwards.
    for j in range(n):
        a=u+tau*j/n
        x=x0*cos(a)+y0*sin(a);y=v.cross(x)
        tilt=U(.01,.112)
        vs=[];fs=[]
        for k in range(8):
            f=k/7
            w=(.03+.97*max(0,sin(pi*f))**.417)*(.74+.46*f)*(.48 if n==5 else .285)
            for l in range(5):
                b0=l*.5-1
                crown=.159*(1.-cos(pi*f))-.103*sin(pi*f)+tilt*f+.071*b0*b0*sin(pi*f)-.037*f**8
                vein=.027*(1.-abs(b0))*sin(pi*f)
                reach=.075+f*.992-(.043 if n==5 else .013)*exp(-6*b0*b0)*f**5
                vs.append(p+r*(x*reach+y*b0*w+v*(crown-vein)))
                if l and k:
                    i=5*k+l;fs.append((i-6,i-1,i,i-5))
        b.add(vs,fs,m)
    center_r=r*(.327 if n==5 else .264)
    heart=p+v*(.037*r)
    b.dot(heart,center_r,pollen if m==cup else cup,11,(1,1,.855))
    b.dot(p+v*r*.214,r*.116,white if m in [azure,azure2] else pollen,8)
    if r>.142:
        for k in range(7):
            a=tau*k/7+u
            stamen=heart+center_r*(x0*.711*cos(a)+y0*.711*sin(a)+v*.601)
            b.dot(stamen,.223*center_r,pollen if n>6 else white,5)
    b.dot(p-r*v*.128,r*.194,linegreen,7)
bellblue=mat('风铃 · 鸢尾边缘','bfa6ff',.54,leaf=.183,emit=.088)
def wildflowers():
    group(meadow+'/06 · Wildflowers | 风铃与勿忘我')
    R.seed(2677)
    b=Batch()
    flowers=[(-4.748,-8.96,1.59,10,white),(-6.124,-11.817,1.352,15,azure),(-8.62,-10.669,1.23,9,white),(-4.631,-4.294,1.962,17,azure),(-10.837,-6.83,1.542,9,cup),(-12.381,-8.287,1.862,16,white2),(-3.32,-6.874,.83,8,white2),(-2.75,-9.947,.77,8,cup),(-4.318,-12.824,.793,9,white2),(-6.164,-14.493,.836,6,cup),(2.57,-8.235,.98,9,white),(4.672,-6.588,1.641,14,azure),(3.033,-5.063,1.242,12,white2),(6.951,-7.472,1.946,12,cup),(9.16,-8,1.974,11,white2),(4.826,-10.729,1.358,15,white),(6.617,-11.994,1.182,16,azure2),(10.504,-10.495,1.252,11,white),(2.539,-13.466,.996,5,cup),(1.627,-14.961,.926,7,white),(-2.374,-14.862,.88,11,azure2),(12.425,-6.275,1.866,12,azure2),(-1.39,14.186,1.452,13,white2),(-4.0,13.97,1.43,12,azure2),(3.63,14.45,1.287,10,cup),(6.723,12.276,1.755,17,white)]
    for x,y,h,n,m in flowers:
        for i in range(n):
            org=V((x,y,0))+in_disk(.92)
            q=flatpoint(org.x,org.y,-.067);ht=U(.59,1.123)*h
            e=q+rndcir()*U(.06,.672)+Z*ht
            nml=unit(rndcir()+V((0,-.61 if y<0 else .5,1.4)))
            t=q.lerp(e,.501)+in_disk(.174)
            q,t,e=plant_blossom(q,t,e,.189*min(1.167,.68+.346*h))
            stem0=cv([q,t,e],2)
            b.pipe(stem0,[.023,.021,.018,.016,.014],linegreen,5)
            for j,pt in enumerate([stem0[1].lerp(stem0[2],.56),stem0[2].lerp(stem0[3],.548)]):
                leaf(b,pt,pt+rndcir()*ht*.203+Z*ht*.222,.104,R.choice(fern),Z,.045,steps=4)
            r=U(.117,.239)*min(1.167,.68+.346*h)
            c=R.choice([azure,azure2]) if m in [azure2,azure] else m
            petals(b,e,r,c,nml,5 if c in [azure,azure2,white2] else 8)
            if len(b.v)>45000:b.finish('林花 · 丛生')
    # Arched stalks of campanula. Each bell has its own cup and pollen.
    for x,y,size in [(-8.445,-7.92,.922),(5.488,-4.376,1.061),(10.232,-6.374,1.24),(-11.083,10.858,1.004),(-8.55,-12.327,.828),(5.224,-12.344,.721)]:
        for _ in range(4):
            q=V((x,y,0))+in_disk(.67);p=flatpoint(q.x,q.y,-.088)
            h=U(1.64,2.799)*size;off=rndcir()
            h=max(h,1.71)
            p=plant_bell(p,off,h)
            e=p+off*h*.251+Z*h
            path=[p,p+Z*h*.536,e,e+off*.465-Z*.156];stem=cv(path,3)
            b.pipe(path,[.038,.033,.019,.013],linegreen,6,k=3)
            for j in range(4):
                root0=e-Z*(.276*j)+off*(.088*(3-j))
                tip=root0+off*.338+V((.134*(-1)**j,0,-.111))
                insert=min(stem,key=lambda v:(v-root0).length_squared)
                b.pipe([insert,root0,tip],[.017,.015,.012],linegreen,5,k=2)
                b.pipe([tip,tip-Z*.342],.008,ivory,5)
                rows=[];N=25
                for r,d in [(.014,-.007),(.079,.016),(.114,.046),(.138,.107),(.127,.221),(.152,.281),(.184,.319),(.194,.351)]:
                    row=[]
                    for k,(a1,b1) in enumerate(polar(N)):
                        angle=tau*k/N
                        wave=.54+.46*cos(angle*5)
                        f0=sm((d-.08)/.27)
                        w=r*(1+wave*.111*f0)
                        row.append(tip+V((a1*w,b1*w,-d-wave**2*.071*f0)))
                    rows.append(row)
                b.add([v for row in rows[:-1] for v in row],grid(len(rows)-1,N,False,rev=True),bluebell)
                b.add(rows[-2]+rows[-1],grid(2,N,False,rev=True),bellblue)
                b.dot(tip,.049,linegreen,8,(1.,1.,.837))
                b.dot(tip-Z*.353,.048,white,9)
                for a1,b1 in polar(3):
                    b.pipe([tip-Z*.196,tip+V((a1*.054,b1*.054,-.364))],[.007,.006],ivory,5)
                    b.dot(tip+V((a1*.054,b1*.054,-.364)),.017,cup,6)
    b.finish('风铃花穗')
shrooms()
extend('ivy')
earth_idx,rock_idx=terrain_index()
grassland()
ferns()
hostas()
wildflowers()
print("Garden count, adjusted roots, max offset in cm",seating_stats)
