# An ashlar facade with an arched vault, paired piers and emblems.
R.seed(49448)
ruin='05 · Temple | 森林神殿'
gate=tr((3.63,10.49,0))@rot(0,0,10)
stone=[mat('石灰岩 · '+a,a,.791,noise=(a,b,1.43),distort=.36,bump=(6.15,.062,.52)) for a,b in [('586258','a5a58d'),('464f4c','93947d'),('727467','b3ae89'),('535857','797e72'),('384449','636d62'),('807359','b1aa87')]]
pale=mat('石雕 · 蜂蜜灰','aa9878',.697,bump=(4,.042,.46))
darkm=mat('墨石 · 阴刻','243738',.75)
doorwood=woodcolor('古门 · 孔雀绿','122928','37554b',(1.84,2.66,.53))
metalwork=mat('门环 · 绿锈古铜','968355',.386,.57,noise=('3a5b45','d1a557',2.42),distort=.53,bump=(14,.021,.31))
emgreen=mat('苔玉 · 林之徽','7bbc52',.25,.23,emit=.25,coat=.41)
shards=[];ledges=[]
def brick(name,pos,size,A=I,ma=None,b=.075,skew=.063,bead=False):
    x,y,z=[w*.5 for w in size];F0=A@tr(pos)
    corner=min(x,y)*U(.105,.252)
    # chipped rectangular footprint and subtle drift in the cap
    e=[U(.195,1.4)*corner for _ in range(8)]
    q=[(-x+e[0],-y),(x-e[1],-y),(x,-y+e[2]),(x,y-e[3]),(x-e[4],y),(-x+e[5],y),(-x,y-e[6]),(-x,-y+e[7])]
    rs=[]
    for h in (-z,z):
        rs.append([(u+U(-skew,skew)*.65,v+U(-skew,skew),h) for u,v in q])
    o=rings(name,rs,ma or R.choice(stone[:4]),F0,smooth=False)
    bevel(o,min(b,corner*.82,z*.35),3)
    if bead:ledges.append((F0,x,y,z))
    return o
def curl(name,A,w,ma,r=.05,start=0,end=2.71*pi):
    p=[];ws=[]
    for j in range(55):
        t=j/54;a=lerp(start,end,t);d=w*(1-.889*t)
        p.append((d*cos(a),0,d*sin(a)));ws.append(r*(1-.38*t))
    return tube(name,p,ws,ma,A,n=10,k=1)
def sigil(A,r,ma,center,bright):
    # Embossed curling leaf and the three golden seeds of the grove.
    disk=lathe('浮雕 · 玉盘',[(-.191,.936*r),(-.006,r),(.017,.96*r),(.053,.891*r)],ma,A@rot(90,0,0),N=60)
    for d,k in [(.89,.047),(.803,.021)]:
        oval('双圆环',(0,0,.053+k*r*.37),r*d,r*d,k*r,metalwork,A@rot(90,0,0),N=56)
    curl('森之涡',A@tr((-.119*r,-.053-r*.031,.064*r)),r*.515,center,r*.081,-1.828,1.97*pi)
    tube('林徽 · 叶柄',[(r*x,-.055-r*.034,z*r) for x,z in [(-.23,-.421),(.04,-.541),(.32,-.445),(.556,-.166),(.627,.143)]],[r*x for x in [.068,.092,.096,.081,.001]],center,A,n=10)
    for i in range(3):
        a=pi*.5-.52*i
        ball('三粒芽',(cos(a)*r*.673,-.053-r*.019,r*.674*sin(a)),(.052*r,.033*r,.075*r),bright,A,N=14)
def causeway():
    group('06 · Terrain | 林地与石路')
    # Each slab is bedded into the path, with the high edges worn away.
    for j in range(8):
        y=-15.71+j*1.18;x=-1.62+1.64*cos(.69*j+.54)
        for s in [-1,1]:
            px=x+s*U(.65,.946);py=y+U(-.23,.26)
            if px**2+py**2>253 or j==7 and s==-1:continue
            w=U(1.341,1.951);h=U(.741,1.20)
            F1=tr(flatpoint(px,py,-.059))@rot(U(-6,6),U(-5,5),U(-14,14))
            brick('先民石板',(0,0,0),(w,h,.398),F1,R.choice([stone[1],stone[0],stone[2],stone[5]]),.081,.115)
            shards.append((F1,w*.47,h*.45,.197))
    group(ruin+'/01 · Stair | 断阶')
    for j in range(12):
        z=1.194+j*.676
        y=-11.948+j*.988
        cx=.024*j+.313*sin(j*1.97)
        F1=gate@tr((cx,y,0))@rot(0,0,U(-3,3))
        w=3.385 if j<4 else 3.259
        if j<3:w+=.325
        for s in (-1,1):
            # two failing blocks on the lower flights
            drop=.281 if j in (1,4) and s>0 else 0
            if j in [2,3] and s<0:continue
            top=z-drop
            dz=top-.427
            brick('石阶 · 心石',(s*w*.475,0,.427+dz*.5),(w*.968,1.016,dz+.02),F1,stone[3],.056)
            x=s*(w*.5+.042)
            A=F1@tr((x,.005,top+.081))@rot(U(-2,2),U(-8,8) if drop else U(-1.85,1.85),U(-2,2))
            brick('石阶 · 磨面',(0,0,0),(w,1.162,.35),A,R.choice(stone[:3]),b=.067,skew=.073,bead=(j%2==0))
            if j in [1,3,5,7,10]:
                crack(A,w,1.162,.35,.082)
        if j>2:
            for s in (-1,1):
                if s<0 and j in [3,4,5]:continue
                dx=s*(w+.561)
                brick('阶缘挡土石',(dx,0,z*.55),(1.04,1.041,z*.95),F1,R.choice(stone[:4]),.09)
                brick('阶缘 · 压顶石',(dx,0,z*1.025+.166),(1.113,1.17,.424),F1,bead=True)
    for s in (-1,1):
        for i in range(3):
            brick('石台基',(s*2.164,.53,3.89+1.662*i),(4.357,3.09,1.668),gate,stone[3],b=.112)
    brick('入口 · 月台',(0,.157,8.26),(9.792,4.169,.946),gate,stone[1],.12)
    brick('入口 · 门槛',(0,.051,8.81),(7.263,3.789,.33),gate,pale,.064,bead=True)
def crack(A,w,d,h,a=0):
    x=U(-.23,.279)*w
    tube('风蚀缝',[(x,-.506*d,-.21*h),(x+.12,-.509*d,.223*h),(x+.07,-.509*d,h*.46),(x+.07,-.403*d,.51*h),(x-.013,-.177*d,.51*h),(x+.132,.092*d,.51*h)],[.009,.016,.027,.021,.017,.001],darkm,A,n=6,k=1)
def arch():
    group(ruin+'/02 · Sanctuary | 石拱与封门')
    # Tall double leaf door suspended over weathered stairs
    spring=14.142;radius=3.18
    for j in range(15):
        x=(j-7)*.426;z1=spring+sqrt(max(.01,radius**2-x*x))
        cuboid('橡木门扇',(x,.860,(z1+8.883)*.5),(.42,1.851,z1-8.883),doorwood,gate,b=.041)
    for s in (-1,1):
        for j in range(4):
            z=9.546+j*1.301
            add=.094 if j==3 else 0.
            brick('内拱 · 墙垛',(s*3.89,.11,z+add*.5),(1.584,2.711,1.306+add),gate)
        cuboid('门缝饰条',(.085*s,-.044,11.561),(.116,.181,5.696),metalwork,gate,b=.033)
        for j in range(2):
            for z in (9.56,12.513):
                zz=z+j*.217
                cuboid('嵌铜横木',(s*1.651,-.018,zz),(2.917,.156,.183),metalwork,gate,b=.04)
            for k in range(5):
                ball('门钉',(s*(.337+.61*k),-.146,(9.67,12.621)[j]),.102,bronze2,gate,N=12)
        oval('门环',(s*.566,11.44,.25),.294,.322,.073,metalwork,gate@rot(90,0,0),N=30)
        ball('门环底座',(s*.566,-.204,11.764),.177,metalwork,gate,N=14)
    for i in range(13):
        a0=pi*i/13+.003;a1=pi*(i+1)/13-.003
        do=4.74+U(-.098,.142);di=3.154
        if i==6:do+=.493;di-=.352
        XZ=[(r*cos(a),spring+r*sin(a)) for r,as_ in [(do,np.linspace(a0,a1,4)),(di,np.linspace(a1,a0,4))] for a in as_]
        pathplate('起拱石 · 拱心' if i==6 else '拱券石',XZ,2.754 if i!=6 else 3.122,R.choice(stone[:3]) if i!=6 else pale,gate@tr((0,.193,0)),.063)
        for rad0 in [di+.185,do-.24]:
            tube('拱环 · 细线脚',[(rad0*cos(t),-1.199 if i!=6 else -1.376,spring+rad0*sin(t)) for t in np.linspace(a0+.008,a1-.008,7)],.064,stone[5],gate,k=1)
        if i not in [0,6,12]:
            a=(a0+a1)*.5
            pathplate('方胜纹',[(-.191,0),(0,.372),(.191,0),(0,-.372)],.096,stone[4],gate@tr((3.979*cos(a),-1.181,spring+3.979*sin(a)))@rot(0,90-math.degrees(a)),.017)
    sigil(gate@tr((0,-.211,14.467)),1.61,darkm,metalwork,emgreen)
    sigil(gate@tr((0,-1.457,18.074)),.695,stone[4],emgreen,metalwork)
    for s in (-1,1):
        # Inlaid branches rise from the bronze crosspiece and curl around the seal.
        stem=[(.496,12.806),(1.076,12.995),(1.624,13.383),(1.967,14.073),(2.394,14.733),(2.794,15.02)]
        def inlay(x,z):return (s*x,-.071,z)
        tube('门扇 · 细枝',[inlay(*k) for k in stem],[.058,.045,.043,.035,.022,.004],metalwork,gate,n=9,k=5)
        for k,(x,z) in enumerate(stem[1:5]):
            g=1 if k<3 else .72
            tube('门扇 · 新叶',[inlay(x,z),inlay(x+.292*g,z+.051*g),inlay(x+.568*g,z+.216*g)],[.008,.099*g,.002],metalwork,gate,n=10,up=Z,d=[.012,.031,.012])
            if k>0:
                tube('门扇 · 新叶',[inlay(x,z),inlay(x+.021*g,z+.283*g),inlay(x-.064*g,z+.54*g)],[.004,.074*g,.006],metalwork,gate,n=10,up=X,d=[.011,.033,.01])
    # reverse face locks into the arch and piers
    for j in range(6):brick('背墙',(0,2.097,6.114+1.612*j),(7.21,1.169,1.622),gate,stone[3],.112)
    brick('拱背',(0,2.086,15.758),(6.972,1.122,.945),gate,stone[1])
bronze2=mat('门庭铜饰','bd8b49',.355,.66)
def piers():
    group(ruin+'/03 · Piers | 石柱与残墙')
    for x,y,z,w,A in [(-5.287,-.58,18.27,2.87,gate),(5.245,-.30,16.548,2.86,gate),(-11.44,-1.36,13.42,2.321,gate),(-10.84,-6.45,9.833,1.962,gate),(4.639,-7.552,8.671,1.649,gate)]:
        B=A@tr((x,y,0))@rot(0,U(-2.3,2.3),U(-4.42,4.42));n=int((z-1.6)/1.659);h=(z-1.258)/n
        for j in range(n):
            zz=1+h*(.5+j)
            foundation=.523 if j==0 else 0.
            brick('方柱 · 石鼓',(0,0,zz-.5*foundation),(w,w,h+.008+foundation),B,b=.072,bead=(j==n-1))
            if j==n-2 or j==n-4 and w>2.5:
                for s in (-1,1):
                    tube('龛柱 · 双竖线',[(w*s*.324,-w*.511,zz-h*.428),(w*s*.324,-w*.514,zz+h*.433)],.064,pale,B)
                curl('龛柱 · 回旋叶纹',B@tr((0,-w*.514,zz)),min(w*.196,h*.288),stone[4],.065,-1.53)
        for zz,e,hw,m in [(z-.216,1.08,.281,stone[4]),(z+.062,1.18,.451,stone[2]),(z+.34,1.023,.148,stone[0]),(z+.673,1.094,.549,stone[1])]:
            brick('层叠柱头',(0,0,zz),(w*e,w*e,hw),B,m,b=.088,bead=zz>z+.6)
        if w>2.5:
            for j in [0,1]:
                side=B@rot(0,0,180*j)
                for i in range(10):
                    xw=(i-4.5)*w*.089
                    cuboid('檐口齿饰',(xw,-w*.525,z+.304),(.14,.138,.207),pale,side,b=.018)
            sigil(B@tr((0,-w*.5-.08,z-1.008)),.628,stone[4],pale,metalwork)
    for j in range(7):
        w=U(2.813,4.323) if j>4 else 3.765
        brick('残墙 · 交叠砌块',(-8.34,0,3.45+j*1.493),(w,2.171,1.497),gate,b=.091,bead=(j>4))
    for i in range(4):
        brick('残墙 · 压顶石',(-8.881+.371*i,-.064,13.283+i*.564),(3.002-.291*i,2.601,.585),gate,b=.083,bead=True)
    brick('断墙 · 落石',(-8.208,-.209,15.821),(1.847,1.948,.573),gate@rot(1,2,0),b=.07,bead=True)
causeway()
arch()
piers()

def reverse():
    group(ruin+'/04 · Reverse | 树与月的背面浮雕')
    A=gate@tr((0,2.78,10.86))@rot(0,0,180)
    brick('石碑 · 绿片岩',(0,.164,0),(6.75,.688,9.66),A,stone[4],.146,skew=.011)
    for s in [-1,1]:
        for dx in [2.902,3.087]:
            cuboid('边框',(s*dx,-.211,0),(.081,.134,8.734),stone[0],A,.022)
        curl('新月纹',A@tr((s*2.182,-.194,3.31)),.454,stone[2],.062,.41*s,2.38*pi+.41*s)
    for z in [-4.276,-3.937,3.942,4.272]:
        cuboid('边框',(0,-.211,z),(5.953,.117,.103),stone[0],A,.023)
    for r,w in [(2.389,.066),(2.151,.026)]:
        oval('月环',(0,.632,.194),r,r,w,stone[2],A@rot(90),72)
    p=A@tr((0,-.213,-2.306))
    tube('树灵 · 茎',[(0,0,-.39),(-.37,0,.035),(-.086,0,.619),(.021,0,1.24),(-.156,0,2.05),(.083,0,2.71),(0,0,3.635)],[.07,.129,.297,.215,.14,.118,.006],pale,p,k=6,d=[.084,.139,.112,.114,.119,.115,.02])
    for s in (-1,1):
        for j in range(3):
            z=.84-.174*j
            tube('树灵 · 根',[(.0,0,z),(.591*s,0,.257-.246*j),(s*(1.278-.261*j),0,-.068-.2*j),(s*(2.507-.435*j),0,-.258-j*.421)],[.139,.126,.089,.009],pale,p)
        for j in range(3):
            w=1.977-.498*j
            z=2.55+j*.423
            tube('树灵 · 枝',[(0,0,1.257+.583*j),(.43*s,0,z-.56),(.72*s,0,z-.268),(w*s,0,z)],[.14,.119,.082,.017],stone[2],p)
            for k in range(3 if j<2 else 1):
                x=w-.416*k;u=z-.127*k
                tube('月桂',[(s*x,0,u),(s*(x+.206),0,u+.283),(s*(x+.285),0,u+.628)],[.009,.167,.006],stone[2] if k%2 else pale,p,up=X,d=[.01,.1,.01])
    for j in range(3):
        a=tau*j/3
        ball('露滴',(.184*cos(a),-.023,4.136+.212*sin(a)),(.156,.121,.182),metalwork,p)
    for i in range(2):
        brick('石龛 · 披檐',(0,.012,4.918+.322*i),(7.036-.314*i,1.004,.371),A,stone[i],bead=True)
reverse()
