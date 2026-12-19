"""One continuous loft for the ceramic chamber, shoulder and flattened windway.
Coordinates of the tone holes are also the targets for the two hands."""
group('02 · Ocarina | 妖精陶笛',figure)
a_stream=rad(144)
wind=V((0,-cos(a_stream),sin(a_stream)))
crosswind=wind.cross(X)
windroot=V((.242,0,.014))
tip=windroot+wind*1.299-X*.048
flute=tr(lip_contact)@rot(1.5,-9.4,-5.2)@scale(.97,.97,.97)@tr(-tip)
instrument=anchor('陶笛 · 唇间风道与音室',flute)
group('02 · Ocarina | 妖精陶笛',instrument)
clay=mat('陶土 · 蜜杏釉色','d99950',.313,noise=('cf904d','edb765',64),bump=(77,.006,.298),coat=.243)
cavity=mat('陶笛 · 孔内','4c2511',.826)
ochre=mat('陶笛 · 釉下色','ac652a',.38,coat=.17)
# span, width, height, sweep
chamber=[(-1.871,.009,.009,-.051),(-1.863,.053,.057,-.051),(-1.806,.112,.117,-.051),(-1.624,.186,.194,-.049),(-1.377,.263,.29,-.049),(-1.116,.336,.37,-.046),(-.764,.41,.451,-.032),(-.379,.47,.507,-.009),(.01,.522,.558,.007),(.339,.542,.57,.024),(.653,.523,.547,.042),(.903,.48,.491,.066),(1.134,.391,.387,.086),(1.323,.262,.261,.111),(1.405,.15,.141,.118),(1.437,.067,.068,.12),(1.444,.007,.007,.119)]
def skin_at(x,a,f=1):
    # Slightly flattened upper playing surface and a thumb cradle below it.
    ry,rz,m=slices(chamber,x)
    if x< -1.624:ry,rz=round_tail(x)
    if x>1.323:ry,rz=round_bowl(x)
    y=-ry*cos(a);z=rz*sin(a)
    h=.128*gauss((x-.658)/.224,(cos(a)-.367)/.423)*sm((sin(a)-.228)/.68)
    return V((x,y*f,m+f*(z+h)))
def oca_normal(x,a):
    return unit((skin_at(x+.0004,a)-skin_at(x-.0004,a)).cross(skin_at(x,a+.0004)-skin_at(x,a-.0004)))
def padposition(x,angle,offset):
    a=rad(angle);normal=oca_normal(x,a)
    return skin_at(x,a)+normal*offset
# The two hands approach from opposite sides. Positive angles go from the front to the crown.
# x coordinate, angle, bore radius, height off the rim in a sustained playing pose
r_keys=[(-.212,55,.084,0),(-.504,54.2,.086,.069),(-.776,50.1,.077,0),(-1.039,46.8,.063,0)]
l_keys=[(.91,18,.079,0),(.659,6.7,.089,0),(.449,-7.1,.084,.038),(.243,-22.8,.067,0)]
thumbs=[(-.816,-133,.096,0),(.799,-139.3,.096,0)]
eyelets=[(-1.532,12.8,.036,0),(-1.294,22.1,.047,0)]
subholes=[(-.277,1.82,.063,0),(.027,10.49,.068,0)]
extend('windway')
extend('porcelain')
round_tail=rounded_end(-1.871,-1.624)
round_bowl=rounded_end(1.444,1.323)
tune_honey_glaze(clay)
def fipple():
    N=144
    u=np.linspace(.006,1.,35)
    xs=list(-1.871+.247*u**2)+[x for x in np.linspace(-1.83,-.218,67)[:-1] if x> -1.615]
    lo=len(xs);xs.extend(np.linspace(-.218,.702,41));hi=len(xs)-1
    xs+=[x for x in np.linspace(.702,1.417,37)[1:] if x<1.315]+list(1.444-.121*u[::-1]**2)
    a0=64
    def aof(j):return a_stream+tau*(j-a0)/N
    l=a0-17;h=a0+17
    vectors=[];idx={};fs=[]
    for i,x in enumerate(xs):
        for j in range(N):
            if lo<i<hi and l<j<h:continue
            idx[i,j]=len(vectors)
            vectors.append(skin_at(x,aof(j)))
    for i in range(len(xs)-1):
        for j in range(N):
            if lo<=i<hi and l<=j<h:continue
            n=(j+1)%N
            fs.append((idx[i,j],idx[i+1,j],idx[i+1,n],idx[i,n]))
    fs.append(tuple(idx[0,j] for j in range(N)));fs.append(tuple(idx[len(xs)-1,j] for j in range(N-1,-1,-1)))
    rectangle=[(i,l) for i in range(lo,hi)]+[(hi,j) for j in range(l,h)]+[(i,h) for i in range(hi,lo,-1)]+[(lo,j) for j in range(h,l,-1)]
    arc=[atan2((j-a0)/17,(i-(lo+hi)*.5)/((hi-lo)*.5)) for i,j in rectangle]
    last=[idx[i,j] for i,j in rectangle]
    def stitch(vs):
        nonlocal last
        new=list(range(len(vectors),len(vectors)+len(vs)))
        for i in range(len(vs)):fs.append((last[i-1],last[i],new[i],new[i-1]))
        vectors.extend(vs)
        last=new
    # Follow the chamber surface to the elliptical root of the smooth neck.
    for blend in (.17,.36,.55,.73,.88):
        stitch([skin_at(lerp(xs[i],windroot.x+.413*cos(a),blend),lerp(aof(j),a_stream+.662*sin(a),blend)) for (i,j),a in zip(rectangle,arc)])
    inlet,throat=glazed_neck(arc,skin_at,stitch)
    # Bend the exit of the slot toward the split edge on the underside.
    # The last section is entirely inside the voicing tool.
    for dist,offset,width,height in [(1.142,.013,.092,.024),(1.044,.035,.091,.023),(.92,.071,.091,.022),(.816,.105,.091,.021),(.725,.133,.092,.020),(.638,.155,.093,.019),(.576,.177,.094,.0175),(.516,.203,.095,.017),(.471,.226,.095,.016)]:
        p=windroot+wind*dist+crosswind*offset-X*.048
        stitch([p+X*width*sp(cos(a),.695)+crosswind*height*sp(sin(a),.705) for a in arc])
    fs.append(tuple(last))
    body=mesh('妖精陶笛 · 一体成形的吹嘴与陶腔',vectors,fs,clay)
    open_soundbox(body)
    body['风道入口']=list(inlet)
    body['风道前段']=list(throat)
    # A tiny triangular inlay is set on the raised shoulder, above the left fingers.
    crest=tr((.673,-.35,.517))@rot(-40,0,0)
    pathplate('陶土 · 三角纹外座',[(-.213,-.115),(.213,-.115),(0,.207)],.129,clay,crest,.037)
    pathplate('陶笛 · 鎏金压边',[(-.16,-.098),(.16,-.098),(0,.168)],.043,gold,crest@tr((0,-.069,0)),.016)
    pathplate('陶笛 · 朱红嵌釉',[(-.134,-.082),(.134,-.082),(0,.143)],.052,red,crest@tr((0,-.083,0)),.017)
    body['结构']='八个正面音孔、两个拇指孔、两个副孔。笛尾另有穿绳孔，背面为发音窗。'
    print("Ceramic",len(body.data.polygons),"polys. Mouthpiece endpoint",flute@inlet)
    return body
if mode!='head':ceramic=fipple()
