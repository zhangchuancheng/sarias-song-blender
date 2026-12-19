"""Portrait study 2. Local Z zero crosses the brow; the mouth sets the flute pose."""
from bisect import bisect_left
# Front and side silhouettes interpolate width, front surface, back surface.
profile_z=[(-2.48,.016,-.795,-.768),(-2.468,.239,-1.059,-.404),(-2.412,.489,-1.242,-.187),(-2.277,.834,-1.414,.276),(-2.085,1.205,-1.539,.656),(-1.871,1.501,-1.648,1.048),(-1.628,1.716,-1.718,1.341),(-1.298,1.888,-1.781,1.524),(-.941,1.979,-1.815,1.698),(-.614,2.059,-1.847,1.839),(-.146,2.151,-1.938,2.024),(.392,2.206,-1.973,2.191),(1.032,2.171,-1.829,2.221),(1.601,2.006,-1.618,2.133),(2.137,1.661,-1.221,1.869),(2.58,1.138,-.746,1.372),(2.779,.504,-.206,.831),(2.84,.026,.328,.381)]
def slices(tab,z):
    a=bisect_left(tab,(z,))
    i=max(0,min(len(tab)-2,a-1))
    p0=tab[max(0,i-1)];p1=tab[i];p2=tab[i+1];p3=tab[min(i+2,len(tab)-1)]
    h=p2[0]-p1[0];u=sat((z-p1[0])/h)
    return [v1+(v2-v1)*(3-2*u)*u**2+(1-u)*u*h*((1-u)*(v2-v0)/(p2[0]-p0[0])-u*(v3-v1)/(p3[0]-p1[0])) for v0,v1,v2,v3 in list(zip(p0,p1,p2,p3))[1:]]
def faceprofile(z):return slices(profile_z,z)
def nose(x,z):
    return (.251*gauss(x/.215,(z+1.302)/.16)+.083*gauss(x/.158,(z+1.103)/.374)
        +.069*gauss((x-.157)/.101,(z+1.365)/.098)+.069*gauss((x+.157)/.101,(z+1.365)/.098)
        +.046*gauss(x/.091,(z+1.420)/.084)-.023*gauss((abs(x)-.122)/.044,(z+1.423)/.038))
def sculpt(x,z):
    a=abs(x)
    return (nose(x,z)+.083*gauss((a-1.115)/.516,(z+1.265)/.351)
        +.049*gauss(x/.614,(z+1.58)/.537)+.065*gauss(x/.474,(z+1.775)/.151)
        +.055*gauss(x/.52,(z+2.102)/.219)
        -.064*gauss((a-.986)/.587,(z+.678)/.358)+.046*gauss((a-1.041)/.549,(z+.127)/.194)
        +.021*gauss((a-.106)/.061,(z+1.614)/.092))
def facelayer(x,z,section):
    w,f,b=section;u=sqrt(max(0,1-(x/w)**2));q=.5*(b+f);t=.5*(b-f)
    return q-t*u**(.825-.042*sm(-z))-sculpt(x,z)*sm(u*1.8)
def fy(x,z):return facelayer(x,z,faceprofile(z))
def flesh():
    portrait('01 · Portrait | 面容')
    colors=[];vs=[];N=256
    L=184
    c0=col('ffca98');c1=col('f2826a');c2=col('bf573a');c3=col('d76540')
    for j in range(L):
        z=.18+2.66*sin(pi*(j/(L-1)-.5))
        w,f,b=sec=faceprofile(z)
        for i in range(N):
            a=i*tau/N;x=w*sin(a);u=cos(a)
            y=facelayer(x,z,sec) if u>0 else (b+f)/2-u*(b-f)*.5
            vs.append((x,y,z));sw=abs(x)
            k=sm(u*1.77)
            c=interp(c0,c1,k*( .548*gauss((sw-1.265)/.571,(z+1.27)/.315)+.414*gauss(x/.288,(z+1.324)/.184)+.434*gauss(x/.385,(z+1.777)/.167)))
            c=interp(c,c2,k*(.333*gauss((sw-1.083)/.669,(z+.478)/.329)+.187*gauss((sw-.887)/.562,(z+.915)/.286)))
            c=interp(c,c3,k*(.415*gauss((sw-.124)/.059,(z+1.429)/.054)+.191*gauss(x/.219,(z+1.484)/.097)))
            colors.append(c)
    mesh('萨莉亚 · 面型与手绘肤色',vs,grid(L,N),blush,paint=colors)
    for s in (-1,1):
        strip(s,'鼻翼',[ (.074,-1.446),(.107,-1.427),(.138,-1.426),(.169,-1.439)],[.002,.009,.008,.001],mat('暖褐 · 鼻翼','c36740',.59),.004)
        strip(s,'叶眉',[(.417,-.119),(.579,-.038),(.856,.016),(1.066,.011-.017*(s>0)),(1.244,-.009-.036*(s>0)),(1.398,-.078-.03*(s>0))],[.016,.073,.088,.078,.047,.002],brow,.022)
    # The lips are fitted to the instrument after the head is positioned.
def strip(s,name,xz,r,ma,dep,k=5,bulge=.475):
    p=cv(xz,k);radia=[max(.0005,v.x) for v in cv([(t,0.) for t in r],k)]
    path=[V((s*x,fy(x,z)-dep,z)) for x,z in p]
    return tube(name,path,radia,ma,k=1,n=14,up=Z,d=[r*bulge+.003 for r in radia])
def pinna(s):
    outline=[(1.578,-1.238),(2.061,-1.377),(2.452,-1.242),(2.916,-.831),(3.312,-.141),(3.303,.045),(3.124,.081),(2.666,-.032),(2.257,-.198),(1.847,-.419),(1.647,-.766)]
    rows=[];paint=[];path=cv(outline,7,True)
    cen=V((2.009,-.851))
    for f,offset,color in [(.011,.26,'ea905d'),(.447,.226,'f99463'),(.816,.122,'ffa870'),(.964,.016,'ffb579'),(1,-.073,'ffba81'),(.963,-.168,'ffc18d'),(.878,-.196,'ffc687'),(.814,-.211,'ffbd83'),(.712,-.163,'ffaf73'),(.602,-.041,'eb9865'),(.49,.019,'e58c56'),(.352,.022,'e68e59'),(.245,-.017,'eb9866'),(.087,-.029,'f8aa72'),(.011,-.033,'faaf76')]:
        row=[]
        for p in path:
            x,z=cen+(p-cen)*f
            y=-.697+.486*(x-1.997)+.202*(z+.552)+offset+.551*sm((2.13-x)/.46)+.178*sm((-z-.846)/.6)
            row.append((s*x,y,z));paint.append(col(color))
        rows.append(row)
    sub(rings('挺翘的尖耳朵',rows,blush,rev=s<0,paint=paint))
def eyeprofile(t):
    x=.467+1.069*t
    z=-.752+.042*(t-.5)
    f=max(.0,sin(pi*t))**.498
    top=z+f*( .302+.041*t)+.031*t**5
    bot=z-f*(.321+.013*(1-t))+.031*t**5
    return x,top,bot
def eyesurface(s,u,v):
    x,zt,zb=eyeprofile(u)
    z=lerp(zb,zt,v)
    y=fy(x,z)-.012-.151*sin(pi*u)**.818*(sin(pi*v))**.868
    return V((x*s,y,z))
def iriscoat(s):
    # Sclera and iris are painted in the curved eye's local coordinates.
    eyemat=mat('眼睛 · 水蓝釉下彩','3074aa',.282,paint=True,coat=.13,spec=.18)
    cols=[];vs=[];fs=[];nx=155;nz=116
    white0=col('fff5ec');shwhite=col('b8998b')
    pupil=col('202127');rim=col('16263b');night=col('172237')
    lapis=col('294575');ice=col('80bded');dark=col('10263c')
    for j in range(nx+1):
        u=.0001+.9998*j/nx
        for i in range(nz+1):
            v=i/nz
            p=eyesurface(s,u,v);vs.append(p)
            a=(s*p.x-.965+.036*s)/.363;b=(p.z+.714)/.379
            r=sqrt(a*a+b*b);angle=atan2(b,a)
            glint=gauss((a+.254*s)/.172,(b-.319)/.173)
            if r<1.06:
                factor=sm(.67-b*.681)
                c=interp(night,lapis,factor)
                c=interp(c,ice,.35*gauss((a-.163*s)/.94,(b+.6)/.401))
                fiber=(.084*sin(43*angle+.22)+.086*sin(91*angle+.75*r)+.111*sin(64*angle-2.11*r)+.13*sin(119*angle+5*r))
                c=tinted(c,.966+fiber*sat((r-.341)*2.6))
                c=interp(c,rim,sm((r-.763)/.21))
                c=interp(c,pupil,sm((.498-sqrt(a*a+(b-.061)**2))/.071))
                c=interp(c,night,sm((b-.38)/.74)*.646)
            else:c=rim
            c=interp(c,interp(white0,shwhite,.911*sm((v-.65)/.39)+.268*sm(abs(u-.5)*2)),sm((r-.98)/.041))
            c=tinted(c,1-.243*sm((v-.771)/.189))
            cols.append(c)
            if i and j:
                k=j*(nz+1)+i
                face=(k-nz-2,k-1,k,k-nz-1)
                fs.append(face if s>0 else face[::-1])
    mesh('蓝宝石虹膜 · '+('左' if s>0 else '右'),vs,fs,eyemat,paint=cols)
    glaze=mat('眼波 · 柔光','fffbef',.205,emit=.614)
    for dx,dz,size in [(-.099,.138,.06),(.139,-.218,.0085)]:
        x=.965-.036*s+dx*s;z=-.714+dz;u=(x-.467)/1.069
        xx,zt,zb=eyeprofile(u);p=eyesurface(s,u,(z-zb)/(zt-zb));p.y-=.004
        ball('眼眸 · 亮斑',p,(size,size*.469,size*1.056),glaze,N=18)
    xz=[];rz=[];yz=[];w=[];up=[]
    for j in range(53):
        f=j/52;x,t,b=eyeprofile(f)
        xz.append((x,t));yz.append((x,b))
        rz.append(.011+.046*(sin(pi*f)**.63)+.039*f*f)
        w.append(.003+.004*sin(pi*f)+.012*f**4)
        up.append((x,t+.106*sin(pi*f)**.487))
    xz.extend([(1.591,-.691),(1.693,-.651),(1.752,-.583)])
    rz.extend([.054,.026,.001])
    strip(s,'下眼睑 · 琥珀边',yz,w,mat('眼睑 · 赭','cb825e',.56),.008,1)
    strip(s,'桃色的眼褶',up,[.014*max(0.,sin(pi*j/52))**.5 for j in range(53)],mat('眼褶 · 茶','d78e64',.62),.004,1)
    strip(s,'浓睫',xz,rz,ink,.019,1,bulge=.66)
    for i in range(2):
        x,t,b=eyeprofile(.815+.092*i)
        strip(s,'眼尾细睫',[(x,t),(x+.108,t+.008),(x+.169,t+.067)],[.041,.03,.001],ink,.025)
    for u in [.691,.788,.867]:
        x,t,b=eyeprofile(u)
        strip(s,'小下睫',[(x,b),(x+.021,b-.024),(x+.039,b-.038)],[.008,.007,.001],lash,.008)
def rest(s):
    strip(s,'合眼 · 松弛的上眼睑',[(.397,-.705),(.58,-.851),(.82,-.927),(1.152,-.936),(1.39,-.881),(1.566,-.762),(1.647,-.663)],[.002,.033,.063,.076,.063,.032,.001],ink,.018)
    strip(s,'睫梢',[(1.284,-.927),(1.447,-.921),(1.581,-.873),(1.656,-.791)],[.032,.047,.026,.001],ink,.013)
    strip(s,'睫梢',[(1.338,-.91),(1.488,-.872),(1.637,-.725)],[.029,.047,.001],ink,.023)
    strip(s,'上眼睑',[(.456,-.626),(.74,-.757),(1.038,-.79),(1.366,-.729),(1.489,-.661)],[.002,.014,.012,.009,.001],mat('眼褶 · 茶','d78e64',.62),.003)
flesh()
pinna(1);pinna(-1)
portrait('01 · Portrait | 面容/蓝眸 · 凝神')
open_grp=current
for side0 in (-1,1):iriscoat(side0)
portrait('01 · Portrait | 面容/合眼 · 听歌')
rest_grp=current
for side0 in (-1,1):rest(side0)
def expression(closed):
    rest_grp.hide_render=not closed;open_grp.hide_render=closed
    rest_grp.hide_viewport=not closed;open_grp.hide_viewport=closed
expression(label.endswith('c'))
portrait('02 · Hair | 发束与发箍')
extend('silk')
