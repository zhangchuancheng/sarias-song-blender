"""Sacred Forest Meadow. Parts are built in a stable order with independent random seeds."""
R.seed(3943)
# Batches retain semantic groups. Fine features in a cluster share a single mesh.
class Batch:
    def __init__(self):
        self.v=[];self.f=[];self.idx=[];self.palette=[];self.map={};self.blades=[]
    def add(self,v,f,m):
        if m not in self.map:
            self.map[m]=len(self.palette);self.palette.append(m)
        base=len(self.v);self.v.extend(v)
        self.f.extend(tuple(a+base for a in face) for face in f)
        self.idx.extend([self.map[m]]*len(f))
    def pipe(self,pts,r,m,n=7,k=1,up=Z):
        ps=cv(pts,k);verts=[];ws=scalars(r,len(ps),k,False)
        for j,(u,v,t) in enumerate(frames(ps,up)):
            w=max(ws[j],.00025);u*=w;v*=w
            for x,y in polar(n):verts.append(ps[j]+u*x+v*y)
        self.add(verts,grid(len(ps),n),m)
    def dot(self,pos,r,m,N=8,stretch=(1,1,1)):
        p=V(pos);rx,ry,rz=[r*x for x in stretch];v=[]
        for ang in [-1.418,-.65,0,.65,1.418]:
            for a,b in polar(N):
                v.append((p.x+rx*cos(ang)*a,p.y+ry*cos(ang)*b,p.z+rz*sin(ang)))
        self.add(v,grid(5,N),m)
    def finish(self,name,smooth=True,A=None):
        if not self.v:return None
        obj=mesh(name,self.v,self.f,self.palette,A,smooth,idx=self.idx)
        if self.blades:blade_data(obj.data,self.blades)
        self.__init__()
        return obj
poles={}
def polar(n):
    if n not in poles:poles[n]=[(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
    return poles[n]
def rndcir():return V((cos(t:=U(0,tau)),sin(t),0))
def in_disk(r):return rndcir()*sqrt(R.random())*r
def woodcolor(name,dark,light,stretch):
    return mat(name,dark,.71,noise=(dark,light,1.98),stretch=stretch,distort=.74,bump=(5.45,.09,.4))
barks=[woodcolor('树皮 · 赤松','442821','93603d',(2.45,2.45,.48)),woodcolor('树皮 · 烟叶','361f22','795034',(2.54,2.54,.44)),woodcolor('树皮 · 肉桂','5a3428','9e7047',(2.13,2.13,.52)),woodcolor('树皮 · 阴面','292022','58392c',(2.04,2.04,.42))]
barksplit=mat('树皮 · 沟纹','341f1b',.86)
barkhi=mat('树皮 · 突起','935837',.79)
timber=mat('年轮 · 蜜棕','b78049',.69,noise=('925835','d49c5b',3.),distort=.48,bump=(12,.026,.34))
woodrings=[mat('年轮 · '+c,c,.67,bump=(7,.031,.3)) for c in ['93613b','784731','d39959']]
mosses=[mat('藓地 · '+d,d,.83,noise=(d,b,3.88),bump=(14,.075,.57),sheen=.13) for d,b in [('455224','95a736'),('37481c','6d932c'),('65751e','b7be47'),('2f411c','788329'),('536a1c','929d2c')]]
soil=mat('林床 · 草木腐殖层','4e4023',.93,noise=('32271b','766131',1.98),bump=(6.6,.093,.64))
peat=mat('苔原 · 地被','6f8026',.88,noise=('394624','899732',.98),bump=(9.2,.063,.61),sheen=.08)
# Ground rolls upward beneath the temple and around the roots.
def ground(x,y):
    r=sqrt(x*x+y*y)
    edge=sm((r-15.9)/1.8)
    h=.29+.104*sin(.93*x+.18*y)+.086*sin(.61*y-.24*x)+.038*cos(x*1.91-y*1.11)
    h+=.47*gauss((x+9)/4,(y+9)/4)+.83*gauss((x-10)/4.7,(y+7)/3.7)
    h+=1.69*gauss((x+11)/4.66,(y-.5)/5.3)+1.97*gauss((x-11)/4.6,(y-2)/5.9)
    h+=sm((y-2.2)/11.77)*(4.66+1.196*sin((x+.76*y)*.467)+.35*cos(x))
    return h-.5*edge
def flatpoint(x,y,d=.0):return V((x,y,ground(x,y)+d))
def terrain():
    group('06 · Terrain | 林地与石路')
    surface=[]
    for j in range(107):
        r=17.22-(17.215*j/106)
        line=[]
        for x,y in polar(208):
            t=r+(.159*sin(23*x+11*y)+.108*cos(9*x-7*y))*(r/17.22)**6
            a=x*t;b=y*t;v=ground(a,b)
            line.append((a,b,v))
        surface.append(line)
    rings('林间草甸 · 起伏',surface,peat,cap=False)
    border=surface[0]
    rings('林下土层',[[ (a*(.982+f*.018),b*(.982+f*.018),lerp(-1.168,c,f)) for a,b,c in border] for f in (0,.95,1.)],soil,cap=False)
    pots=Batch()
    for i,(x,y) in enumerate(polar(163)):
        r=U(16.93,17.23);size=U(.198,.526);tone=R.choice(mosses);h=U(.54,.845)
        t=i*len(border)/163;a=int(t)
        p=V(border[a]).lerp(V(border[(a+1)%len(border)]),t-a)
        p+=V((x,y,0))*max(-.45*size,min(.26*size,r-p.xy.length))
        p.z-=min(.17,size*h*.628)
        pots.dot(p,size,tone,9,(1,1,h))
    pots.finish('草甸边缘 · 小丘')
def barkrid(a,t):return 1+.055*sin(a*5+2*t)+.030*cos(a*8-t*3)+.028*sin(a*15+t*4)+.018*cos(a*22+t*1.8)
def growth(name,ps,ws,m=0,count=10,detail=1.,up=X):
    # flared trunk with spiralling, tapered bark ribs and shadow seams
    centers=cv(ps,6);rads=scalars(ws,len(centers),6,False)
    side=list(frames(centers,up))
    rows=[];N=56 if max(ws)>1.35 else 32
    for j,(u,v,t) in enumerate(side):
        rows.append([centers[j]+(u*a+v*b)*barkrid(tau*i/N,j/(len(side)-1))*max(.004,rads[j]) for i,(a,b) in enumerate(polar(N))])
    o=rings(name,rows,barks[m])
    if count==0:return o
    details=Batch()
    rng=R.random()
    for i in range(count):
        angle=tau*i/count+U(-.165,.165)
        a0=0 if rng<.017 else int(U(0,.32)*len(centers))
        a1=min(len(centers),int(U(.56,1.23)*len(centers)))
        cols=[];carve=[];ws=[]
        for j in range(a0,a1):
            q=j/len(centers);u,v,t=side[j];w=max(.001,rads[j])
            a=angle+.22*sin(5*q+i*.63)+.18*q+sin(24*q+i)*.016
            h=max(.0005,sin(pi*(j-a0+.001)/(a1-a0-.998)))**.64
            def at(da,Rd):return centers[j]+(u*cos(a+da)+v*sin(a+da))*(barkrid(a+da,q)+Rd)*w
            z=h*min(.26,tau*.48/count)
            cols.append([at(z*x,y*h*detail) for x,y in [(-1,-.046),(-.732,.019),(-.227,.059),(.36,.038),(.86,.012),(1,-.048)]])
            carve.append(at(z*.93,.0035));ws.append(z*w*.067)
        vs=[v for row in cols for v in row];fs=[]
        for j in range(len(cols)-1):
            for k in range(5):
                b=j*6+k;fs.append((b,b+1,b+7,b+6))
        details.add(vs,fs,R.choice(barks[:3]));details.pipe(carve,ws,barksplit,5)
    details.finish(name+' · 隆起纹与沟槽')
    return o
def cutgrain(center,r,A=I):
    b=Batch()
    for j in range(22):
        f=.054+.911*(j/22)**.941;rad0=r*f
        w=U(.009,.028);points=[]
        for t in range(143):
            a=tau*t/142;d=rad0*(1+.04*sin(3*a+1.4*f)+.024*cos(6*a+f*2)+.014*sin(15*a+5*f)+.007*sin(32*a))
            points.append((cos(a)*d*(1.05-f*.068)-.27*(1-f),sin(a)*d*(1.012-.041*f)+.18*(1-f),.003))
        b.pipe(points,w,R.choice(woodrings),6)
    for j in range(10):
        a=j*.629+U(-.23,.16);len0=U(.18,.75);p=[]
        for i in range(8):
            t=i/7;rr=r*(.968-t*len0);ax=a+U(-.026,.026)
            p.append(V((cos(ax)*rr,sin(ax)*rr,.009)))
        b.pipe(p,[.039,.037,.027,.027,.017,.018,.008,.001],barksplit,6)
        b.pipe([p[2],p[3]+V((.09,.11,0)),p[4]+V((.28,.15,.0))],[.024,.012,.001],barksplit,5)
    b.finish('锯面 · 深浅年轮与放射裂纹',A=A@tr(center))
def stump():
    R.seed(54);group('03 · Stump | 年轮与老树桩')
    c=V((.0,-.92,0))
    rs=[]
    def barkpt(a,t,off=0):
        h=5.151+.036*sin(9*a)+.076*cos(7*a+.49)+.043*sin(18*a)
        r=4.214+.75*(1-t)**4+.144*sin(a*5+1.1*t)+.113*sin(a*7-.71*t)+.086*cos(12*a+1.3*t)+.061*sin(a*25+.5*t)+off
        return c+V((r*cos(a),r*sin(a),lerp(.022,h,t)))
    for j in range(21):
        t=j/20;rs.append([barkpt(tau*i/192,t) for i in range(192)])
    rings('树桩 · 连续内皮',rs,barks[1],cap=False)
    # inset top with bark lip
    lathe('树桩 · 切面',[(4.79,4.161),(5.04,4.072),(5.133,3.997),(5.184,3.934),(5.189,3.71),(5.19,.012)],timber,tr(c),N=160)
    cutgrain((0,0,5.19),3.93,tr(c))
    details=Batch()
    angles=[tau*(i+U(-.149,.149))/33 for i in range(33)]
    for j,t0 in enumerate(angles):
        t1=angles[(j+1)%33]+(tau if j==32 else 0)
        phase=U(0,6);h=U(-.074,.063);rs=[]
        for i in range(17):
            t=i/16;row=[]
            for f,dr in [(.00,-.18),(.034,.0),(.109,.104),(.41,.153),(.78,.108),(.95,.052),(1,-.215)]:
                a=lerp(t0,t1,f)+.07*sin(3*t+.15)+.017*sin(11*t+.1*j)+.009*cos(19*t+f*3)
                p=barkpt(a,t,dr+.031*sin(12*t+phase+f));p.z+=h*t+.026*cos(f*3)*t
                row.append(p)
            rs.append(row)
        vs=[p for row in rs for p in row]
        fs=[(k,k+1,k+8,k+7) for k in range(7*16) if k%7!=6]
        for i in range(7):
            p=rs[-1][i];vs.append(c+unit(p.xy.to_3d()-c)*3.894+Z*5.113)
        fs.extend((112+i,113+i,120+i,119+i) for i in range(6))
        details.add(vs,fs,R.choice(barks[:3]))
        for k in range(3):
            f=U(.176,.815);lo=R.randrange(0,8);hi=R.randrange(lo+5,18)
            path=[]
            for i in range(lo,hi):
                q=f+.069*sin(i+phase);path.append(rs[i][2].lerp(rs[i][4],q)+(rs[i][3]-rs[i][2].lerp(rs[i][4],.48))*.903)
            details.pipe(path,[.001]+[U(.009,.028)]*(len(path)-2)+[.001],barksplit if k else barkhi,6)
    details.finish('树桩 · 叠片皮与裂隙')
    for i in range(10):
        a=i*.628+.27
        if abs(cos(a))<.38 and sin(a)<0:continue
        v=V((cos(a),sin(a),0));w=Z.cross(v)
        p=c+v*U(5.68,7.38)+w*.9
        ps=[c+v*3.432+Z*U(3.028,4.41),c+v*4.09+Z*2.14,c+v*4.93+w*.38+Z*.83,p+Z*ground(p.x,p.y),p+v*.7+Z*.13]
        growth('腕根',ps,[.53,.71,.548,.30,.012],1,6)
    # a knotted branch scar
    A=tr((3.32,-3.855,2.65))@rot(55,0,49)
    lathe('树瘤',[(-.55,.43,.49),(0,.53,.663),(.39,.43,.506),(.529,.363,.443),(.544,.239,.313)],barks[2],A,N=28,k=4)
    oval('树结',(.0,.0,.52),.315,.382,.046,barks[1],A)
    ball('树洞',(0,0,.547),(.277,.32,.063),barksplit,A)
terrain()
stump()

def plinth():
    g='09 · Display | 收藏底座'
    group(g+'/01 · Walnut | 胡桃木')
    walnut=mat('胡桃木 · 蜡油','502717',.38,noise=('241318','713524',1.6),stretch=(.28,.28,7),distort=1.35,bump=(4,.012,.19),coat=.19)
    bronze=mat('古铜 · 托环','a66b32',.36,.70,noise=('77462b','dcb668',3.),bump=(46,.002,.19))
    brass=mat('黄铜 · 磨砂拉丝','cc954a',.34,.66,noise=('ac713a','e6b965',9),stretch=(.46,.46,1.7),bump=(38,.005,.21))
    ebony=mat('乌木 · 嵌字','1e1210',.54,.09)
    forest_green=mat('深绿 · 掐丝釉','14362b',.29,.26,coat=.56)
    ringgold=mat('金丝 · 叶脉','eac37b',.247,.67)
    lathe('胡桃木 · 回转车制',[(-3.94,17.76),(-3.937,18.151),(-3.885,18.307),(-3.766,18.392),(-3.584,18.399),(-3.472,18.326),(-3.426,18.173),(-3.389,18.117),(-3.296,18.102),(-3.208,17.989),(-3.083,17.853),(-2.86,17.761),(-2.603,17.716),(-1.821,17.716),(-1.468,17.761),(-1.31,17.934),(-1.281,18.007),(-1.145,18.014),(-1.093,18.082),(-1.036,18.16),(-.946,18.194),(-.774,18.182),(-.687,18.049),(-.666,17.764),(-.788,17.614),(-.803,.001)],walnut,N=216)
    lathe('绒面防滑底',[(-3.996,17.493),(-3.987,17.611),(-3.944,17.631),(-3.9,17.688)],ebony,N=164)
    for z,r,w,m in [(-3.371,18.13,.074,bronze),(-3.175,17.991,.029,gold),(-1.379,17.908,.045,gold),(-1.111,18.053,.074,bronze),(-.681,17.737,.042,gold)]:
        oval('金属包边',(0,0,z),r,r,w,m,N=216,n=10)
    group(g+'/02 · Brass | 编织黄铜')
    zr=-2.231
    def pp(x,z,r=18.405):
        return V((sin(x/18.4)*r,-cos(x/18.4)*r,zr+z))
    # curved casting with very small rounding at four corners
    def wplate(name,w,h,r0,r1,m):
        V0=[];rows=91
        for j in range(rows):
            x=w*sin(pi*(j/(rows-1)-.5));d=max(0,abs(x)-(w-.35));z=(h-.35+sqrt(max(0,.35**2-d*d)))
            V0.append([pp(x,s,t) for s,t in [(-z,r0),(-z,r1),(z,r1),(z,r0)]])
        bevel(rings(name,V0,m,rev=True),.027,3,33)
    wplate('镶片 · 栗色衬边',8.091,1.37,17.51,18.244,walnut)
    wplate('正面金属座',7.995,1.288,18.209,18.329,bronze)
    wplate('凹槽 · 深釉内缘',7.859,1.193,18.308,18.356,forest_green)
    wplate('题名 · 古黄铜',7.777,1.11,18.341,18.388,brass)
    for side in [-1,1]:
        a=7.226*side
        B=tr(pp(a,0))@rot(0,0,math.degrees(a/18.4))
        ball('半圆铆钉',(0,0,0),(.157,.102,.157),bronze,B,N=24)
        oval('铆钉圈',(0,-.018,0),.19,.19,.023,ringgold,B@rot(90,0,0),26)
        tube('铆钉 · 一字槽',[(-.085,-.097,.047),(.085,-.097,-.047)],.016,walnut,B,n=7,k=1)
        for j in [-1,1]:
            def leafp(x,z):return pp(side*(x+3.128),j*z-.049,18.404)
            tube('双枝', [leafp(.0,-.003),leafp(.754,.038),leafp(1.793,.066),leafp(2.777,.195),leafp(3.544,.568)],[.005,.022,.022,.018,.005],forest_green,n=7,k=5)
            for i in range(6):
                x=.69+i*.44;z=.022+.341*(x/3.45)**3.6
                tube('桂叶镶嵌',[leafp(x,z),leafp(x+.151,z+.091),leafp(x+.287,z+.188)],[.001,.056,.002],forest_green,n=10,k=4,up=Z,d=[.002,.029,.002])
            ball('珐琅圆点',leafp(3.512,.573),.072,forest_green,N=16)
        for j in range(39):
            x=side*(.116+j*.193)
            ball('珠边',pp(x,.994,18.394),.022,bronze,N=8)
    group(g+'/03 · Engraving | 铭文')
    def letter(txt,fname,size,maxw,z,space,m):
        f=bpy.data.curves.new(txt,'FONT');f.body=txt;f.size=size;f.space_character=space
        f.align_x='CENTER';f.align_y='CENTER';f.resolution_u=8;f.extrude=.013;f.bevel_depth=.004;f.bevel_resolution=2
        path=Path('C:/Windows/Fonts')/fname;ft=None
        if path.exists():
            ft=bpy.data.fonts.load(str(path));f.font=ft
        o=link(bpy.data.objects.new(txt,f));bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get()
        d=bpy.data.meshes.new_from_object(o.evaluated_get(deps));d.name=txt
        x0,x1=min(v.co.x for v in d.vertices), max(v.co.x for v in d.vertices)
        y0,y1=min(v.co.y for v in d.vertices), max(v.co.y for v in d.vertices)
        k=min(maxw/(x1-x0),1.);ox=(x0+x1)/2;oy=(y0+y1)/2
        for v in d.vertices:
            x,y,h=v.co;v.co=pp((x-ox)*k,z+(y-oy)*k,18.403+h)
        d.update();d.materials.append(m)
        bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(f)
        if ft:bpy.data.fonts.remove(ft,do_unlink=True)
        link(bpy.data.objects.new(txt,d))
        print(txt,round(y1-y0,2),'x',round(x1-x0,2),'scale',round(k,3))
    letter("SACRED FOREST MEADOW","GARABD.TTF",.983,12.016,.625,1.11,ebony)
    letter("Saria’s Song","GARAIT.TTF",.843,5.689,-.061,1.083,forest_green)
    letter("THE LEGEND OF ZELDA","GARABD.TTF",.381,6.75,-.538,1.44,ebony)
    letter("OCARINA OF TIME","GARABD.TTF",.373,6.01,-.871,1.501,ebony)
plinth()

extend('ruins')
extend('grove')
extend('leaves')
extend('habitat')
extend('planting')
extend('meadow')
extend('garden')
extend('details')
