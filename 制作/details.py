R.seed(6851)
group(accents+'/01 · Wings | 林间三蝶')
indigo=mat('蝶翅 · 靛青','202337',.43,coat=.23)
wingwhite=mat('蝶翅 · 珍珠','fff8cf',.38,emit=.18,coat=.31)
azurewing=mat('蝶翅 · 蓝闪','25a7ed',.321,emit=.156,coat=.454,leaf=.126)
bluewing=mat('蝶翅 · 钴蓝','394dcc',.366,emit=.095,coat=.384)
lightblue=mat('蝶翅 · 粉蓝','81e4ff',.384,emit=.18)
orange=mat('蝶翅 · 朱橙','ea6310',.38,emit=.139)
yellowwing=mat('蝶翅 · 栀子黄','ffc239',.41,emit=.11)
stump_index=tree_skin([o for o in scene.objects if o.name.startswith(('树桩 · 切面','锯面 · 深浅年轮','树桩 · 叠片皮'))])
def lay_down(batch,supports,*args,**kwargs):
    # Find the lowest contact on the entire folded leaf, including the vein.
    # A leaf should rest on one surface without running through its neighbour.
    a=len(batch.v);b=len(batch.f);j=len(batch.blades)
    leaf(batch,*args,**kwargs)
    verts=batch.v[a:]
    faces=[tuple(i-a for i in f) for f in batch.f[b:]]
    offsets=[]
    for pt in verts:
        for idx in supports:
            surface=idx.ray_cast(pt+Z*.758,-Z,1.51)[0]
            if surface is not None:offsets.append(surface.z-pt.z)
    if offsets and max(offsets)<.436:
        shift=max(offsets)
        for skin in (.003,.012,.025):
            vv=[v+Z*(shift-skin) for v in verts]
            patch=BVHTree.FromPolygons(vv,faces)
            if any(patch.overlap(index) for index in supports):
                batch.v[a:]=vv
                return True
    del batch.v[a:];del batch.f[b:];del batch.idx[b:];del batch.blades[j:]
    return False
def resting_leaf(batch):
    assert lay_down(batch,[stump_index],V((-3.449,-2.674,5.244)),V((-2.056,-3.744,5.212)),.437,leafcan[5],bow=.147,vein=leafhi[3],steps=10)
perch=Batch();resting_leaf(perch)
blade_bvh=BVHTree.FromPolygons(perch.v,perch.f)
def butterfly(A,palette,label):
    base=anchor(label,A,.13)
    group(accents+'/01 · Wings | 林间三蝶',base)
    tube('身段',[(0,0,-.37),(0,0,-.18),(0,0,.134),(0,0,.264)],[.022,.047,.06,.032],indigo,n=14)
    ball('蝶首',(0,0,.232),.067,indigo,N=18)
    for s in [-1,1]:
        tube('触须',[(0,0,.221),(.026*s,-.011,.377),(.115*s,-.03,.489),(.201*s,-.04,.548)],[.013,.011,.01,.006],indigo,n=6)
        ball('触须 · 端',(.201*s,-.04,.548),.019,indigo,N=10)
        for j in [0,1]:
            A1=rot(0,0,-s*(35+7*j))
            border=[(.02,.086),(.186,.346),(.501,.61),(.823,.761),(.919,.67),(.863,.472),(.817,.335),(.738,.198),(.596,.086),(.367,.012),(.11,-.022)] if not j else [(.038,.041),(.369,.131),(.639,.105),(.718,-.044),(.63,-.219),(.521,-.318),(.42,-.453),(.348,-.424),(.231,-.451),(.13,-.295)]
            outline=cv(border,3,True);cen=V((.148,.115 if not j else .028))
            def face(t,p):return cen+(p-cen)*t
            rs=[];mi=[]
            for i,t in enumerate([.013,.217,.511,.751,.808,.939,1.]):
                rr=[]
                for k,p in enumerate(outline):
                    x,z=face(t,p)
                    y=-.08*sin(t*2.93)+.069*sin(2*x)*z+j*.034
                    rr.append((x*s,y,z))
                    if i:
                        mi.append([0,1,2,3,0,0][i-1] if k%6!=4 else (0 if i>=3 else 1))
                rs.append(rr)
            mi.extend([0,0])
            o=rings('蝶 · 前翅' if not j else '蝶 · 后翅',rs,[indigo]+palette,A1,cap=False,rev=s>0,idx=mi[:-2]);solid(o,.014)
            for k in range(6,len(outline)-5,4):
                x,z=face(.892,outline[k])
                y=-.08*sin(.892*2.93)+.069*sin(2*x)*z+j*.034
                ball('翅斑',(s*x,y-.008,z),(.021,.016,.03),wingwhite,A1,N=10)
        for j in range(3):
            foot=V((.112*s,.117,-.036-.102*j))
            if label.startswith('落在'):
                # The feet touch the curved blade, not the flat plane of the cut.
                point=A@foot
                hit=blade_bvh.ray_cast(point+Z,-Z,2.)[0]
                assert hit is not None
                foot=A.inverted()@(hit-Z*.003)
            tube('细足',[(0,0,.092-.079*j),(.129*s,.03,.039-.081*j),foot],.009,indigo,n=6,k=3)
    group(accents+'/01 · Wings | 林间三蝶')
butterfly(tr((-2.958,-3.197,5.554))@rot(-51,-8,25)@scale(.854,.854,.854),[bluewing,azurewing,lightblue],'落在树桩上的蓝闪蝶')
butterfly(tr((5.852,-5.122,5.418))@rot(-17,22,8)@scale(.695,.695,.695),[orange,yellowwing,cup],'飞过石阶的黄粉蝶')
butterfly(tr((8.636,1.968,8.972))@rot(-29,28,-43)@scale(.578,.578,.578),[yellowwing,white,wingwhite],'石阶边的白蝶')
group(accents+'/02 · Keepsakes | 落叶与露珠')
leafs=leafm('落叶','c38b26 e8ad27 cd6441 967231 b67117 d3c343',.13)
dew=mat('露珠','c6fcf6',.077,coat=.45)
db=dew.node_tree.nodes.get('Principled BSDF');P(db,'IOR',1.334);P(db,'Transmission Weight',.919)
def litter():
    b=Batch()
    for i in range(122):
        p=in_disk(16.66)
        if p.length<6.61 or p.y>8.5:continue
        p.z=ground(p.x,p.y)+U(.021,.13);d=rndcir();r=U(.24,.717)
        q=p+d*r;q.z=ground(q.x,q.y)+.067
        lay_down(b,[earth_idx,rock_idx],p,q,r*.28,R.choice(leafs),bow=.06,roll=U(-.45,.423),vein=woodrings[-1])
    for A,w,h,z in shards[::3]:
        q=A@V((-.264,.003,z+.012))
        t=A@V((.283,.144,z+.013))
        lay_down(b,[earth_idx,rock_idx],q,t,.123,R.choice(leafs),bow=.059,vein=woodrings[-1])
    print('Resting leaves on paths and soil',len(b.blades),flush=True)
    assert lay_down(b,[stump_index],V((1.946,-3.773,5.225)),V((3.163,-2.906,5.231)),.417,leafcan[6],bow=.176,vein=leafhi[3],steps=11)
    b.pipe([(1.749,-3.824,5.204),(1.962,-3.758,5.233),(2.184,-3.634,5.326)],[.022,.027,.014],linegreen,n=8)
    resting_leaf(b)
    # Sweeping fresh blades, each droplet seated on the midrib
    for x,y,s,a in [(4.015,-9.15,1.9,.363),(-4.681,-10.712,1.384,2.257),(3.441,-13.427,1.118,-2.36),(-8.296,-9.679,2.33,-.94)]:
        blade=V((cos(a),sin(a),.517))*s
        v=unit(blade);up=unit(Z-v*v.dot(Z))
        shelf=[(Z*.069,.079)]
        for j in range(1,10):
            f=j/9
            shelf.append((blade*f+up*(s*.332*4*f*(1-f)),s*.147*sin(pi*f)+.033))
        p=nudge(flatpoint(x,y),'dewdrop',shelf,embed=.071)
        q=p+blade
        leaf(b,p,q,s*.211,tuft[4],bow=.332*s,vein=leafhi[0],steps=12)
        for f,w in [(.601,.048),(.77,.031)]:
            c=p.lerp(q,f)+up*(s*.332*4*f*(1-f)+s*w*.794)
            ball('晨露',c,(s*w,s*w,s*w*.926),dew,N=16)
    b.finish('森地 · 落叶')
    for x,y in [(-4.274,-9.041),(2.546,-12.448),(-7.79,-7.229),(4.21,-9.371),(-2.746,-13.066)]:
        p=nudge(flatpoint(x,y),'twig',[(Z*.041,.124)],embed=-.034)
        def rest_on_earth(q):
            w=rooted(q.x,q.y,.018)
            hit=rock_idx.ray_cast(w+1.2*Z,-Z,1.2)[0]
            return w if hit is None else hit+.01*Z
        twig=[rest_on_earth(p-in_disk(.52)),p,rest_on_earth(p+in_disk(.534)),rest_on_earth(p+X*.71)]
        tube('小枯枝',twig,[.031,.043,.042,.016],barks[2],k=2,n=7)
        tube('小枯枝',[p,rest_on_earth(p+Y*.307),rest_on_earth(p+Y*.464+X*.121)],[.032,.027,.006],barks[2],k=2,n=7)
litter()

def lightbug():
    g=accents+'/03 · Spirit | 听歌的妖精'
    group(g)
    # A pearlescent orb and two pairs of transparent wings, tilted toward the player.
    A=tr((-4.961,-3.741,10.371))@rot(-18,-16,5)
    spirit=anchor('听歌的妖精',A,.32)
    group(g,spirit)
    core=mat('薄荷 · 光核','aaffd8',.187,emit=9.316)
    filament=mat('闪光 · 银叶脉','dafff2',.295,emit=1.31)
    inside=mat('羽翼 · 月白','baffeb',.216,emit=.71,coat=.31)
    t=inside.node_tree;out=t.nodes.get('Material Output')
    glass=node(t,'ShaderNodeBsdfTransparent',0,558)
    mix=node(t,'ShaderNodeMixShader',367,287);mix.inputs[0].default_value=.481
    t.links.new(glass.outputs[0],mix.inputs[1]);t.links.new(t.nodes.get('Principled BSDF').outputs[0],mix.inputs[2]);out.location=(608,327)
    t.links.new(mix.outputs[0],out.inputs[0])
    iris0=node(t,'ShaderNodeLayerWeight',-654,617)
    wash=node(t,'ShaderNodeValToRGB',-431,623)
    wash.color_ramp.elements[0].color=col('dffff0')
    wash.color_ramp.elements[1].color=col('76f4dd')
    t.links.new(iris0.outputs['Facing'],wash.inputs[0])
    t.links.new(wash.outputs[0],t.nodes.get('Principled BSDF').inputs['Base Color'])
    t.links.new(wash.outputs[0],t.nodes.get('Principled BSDF').inputs['Emission Color'])
    ball('萤玉',(0,0,0),.362,core,N=36)
    for j in [0,1]:
        for sign0 in (-1,1):
            q=sign0
            ps=[(.137,.055),(.286,.454),(.684,.974),(1.042,1.151),(1.155,.966),(1.006,.667),(.683,.378),(.304,.166)] if not j else [(.126,.131),(.529,.106),(.93,-.097),(1.009,-.322),(.796,-.421),(.492,-.288),(.195,-.014)]
            border=cv(ps,6,True);f=V((.516,.519 if not j else -.104))
            def at(pt):x,z=pt;return (q*x,.143+.487*x-.08*cos(5*z),z)
            rs=[[at(f+(p-f)*d) for p in border] for d in (.009,.272,.517,.773,1)]
            rings('妖精翅 · 前' if not j else '妖精翅 · 后',rs,inside,cap=False,rev=q>0)
            loopline('羽缘',rs[-1],.012,filament,n=7,up=Y)
            end=V(ps[3]);origin=V(ps[0])
            spine=cv([origin,f,end],8)
            tube('羽翼 · 脉心',[at(p) for p in spine],[.013-.012*j0/16 for j0 in range(17)],filament,n=7,k=1)
            for j0,(k,ix) in enumerate([(4,6),(7,10),(10,14),(6,len(border)-11),(10,len(border)-17)]):
                mid=spine[k+2].lerp(border[ix],.393)
                tube('羽翼 · 细丝',[at(p) for p in (spine[k],mid,border[ix])],[.0058,.0042,.0017],filament,n=5,k=3)
            for ix in (7,11,16,20):
                p=f.lerp(border[ix],.849);ball('羽翼 · 星斑',at(p),.014 if j==1 else .018,filament,N=9)
    lamp('萤火 · 碧光',(-4.961,-3.741,10.371),(-3.4,-3.33,10.21),18.2,'82ffd8',.516,'POINT')
lightbug()
group('10 · Air | 光与薄雾/01 · Pollen | 光尘')
def mote():
    R.seed(427)
    lights=[mat('浮光 · '+s,s,.29,emit=k) for s,k in [('fece56',2.132),('fff0ad',3.08),('c3ef99',1.471),('ffe7a1',1.81),('ffffbb',5.131)]]
    for m in lights:m.cycles.emission_sampling='NONE'
    b=Batch()
    for j in range(162):
        x=U(-10.77,10.14);y=U(-6.97,6.544);z=U(2.644,22.491)
        if abs(x)<3.589 and z <16.173 and y<-1.26:continue
        r=U(.009,.039)
        if j%11==0:r*=1.847
        if j==66:x,y,z=-5.35,-5.298,12.168
        # Separate glints from the outline of the ears and crown in the low shot.
        if abs(x-2.789)<.001 and abs(y-4.071)<.001:x+=2.17;z+=.72
        if abs(x-1.031)<.001 and abs(z-17.749)<.001:x-=1.31;z+=1.49
        if abs(x+1.354)<.001 and abs(z-17.576)<.001:x-=.626;z+=.418
        if abs(x-7.416)<.001 and abs(z-15.372)<.001:x+=1.163;z-=.546
        b.dot(V((x,y,z)),r,R.choice(lights),7)
    for j in range(20):
        f=j/20;a=2*pi*f
        p=V((-5.08+1.66*cos(a),-3.891+1.066*sin(a),10.432-f*3.583+U(-.43,.366)))
        b.dot(p,U(.012,.036),R.choice(lights),6)
    b.finish('林间微尘 · 随风而至')
mote()
