"""A shallow, horizontal embouchure sculpted into the original portrait.
Local units are cm. Only the last part of the windway follows the lips.
"""
def fit_mouth(face,flute_body):
    import bpy,math
    import numpy as np
    from mathutils import Vector
    from math import exp,cos,sin
    bpy.context.view_layer.update()
    source=face.data
    stride=256
    assert len(source.vertices)==184*stride and len(source.materials)==1
    assert not face.vertex_groups and not source.shape_keys
    rel=face.matrix_world.inverted()@flute_body.matrix_world
    a=math.radians(144)
    ax=Vector((0,-cos(a),sin(a)))
    up=Vector((1,0,0)).cross(ax)
    origin=Vector((.194,0,.014))
    tip=rel@(origin+ax*1.299)
    assert max(abs(tip[0]),abs(tip[2]+1.749),abs(tip[1]+1.8751))<.0002
    def index(i,j):return j*stride+i%stride
    def read(array,k,attr):
        r=np.empty((len(array),k),dtype=np.float32)
        array.foreach_get(attr,r.ravel())
        return r.astype(np.float64)
    def smooth(t):
        t=min(1.,max(0.,t))
        return t*t*(3.-2.*t)
    original=read(source.color_attributes['Paint'].data,4,'color')
    initial=np.concatenate((read(source.vertices,3,'co'),original,read(source.vertices,3,'normal')),axis=1)
    # Soften the two narrow columns built by portrait.sculpt, leaving a
    # shallow broad transition up to the nose. Sample the original grid so
    # that normal interpolation at the boundary follows the rest of the face.
    for row in range(46,54):
        for column in range(-7,8):
            vertex=source.vertices[index(column,row)]
            x,y,z=vertex.co
            peak=.021*exp(-((abs(x)-.106)/.061)**2)
            shoulder=.0062*sum(exp(-((x-p)/.086)**2) for p in (-.106,.106))
            shoulder+=.0064*exp(-(x/.206)**2)
            weight=smooth((z+1.71)/.064)*smooth((-1.456-z)/.083)
            weight*=1.-smooth((abs(x)-.212)/.084)
            vertex.co.y+=(peak-shoulder)*exp(-((z+1.614)/.092)**2)*weight
    source.update()
    old=read(source.vertices,3,'co')
    skin_normal=read(source.vertices,3,'normal')
    grid=np.concatenate((old,original,skin_normal),axis=1)
    # Only re-tessellate the patch between the nose and chin. The surrounding
    # skin, cheek paint and original topology stay exactly as they were.
    lo,hi,m=37,50,13
    interior={index(i,j) for j in range(lo+1,hi) for i in range(-m+1,m)}
    keep=[i for i in range(len(old)) if i not in interior]
    lut=dict(zip(keep,range(len(keep))))
    pts=old[keep].tolist()
    normals=[(0.,0.,0.)]*len(keep)
    paint=original[keep].tolist()
    polys=[]
    for poly in source.polygons:
        indices=poly.vertices[:]
        if interior.isdisjoint(indices):polys.append(tuple(lut[j] for j in indices))
    def cubic(a,b,c,d,t):
        return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
    def base(u,v,values=grid):
        i=math.floor(u);j=math.floor(v)
        a,b,c,d=[values[(j-1)*stride+k%stride:(j+3)*stride:stride] for k in range(i-1,i+3)]
        return cubic(*cubic(a,b,c,d,u-i),v-j)
    def rgb(h):
        a=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
        return np.append(((a+.055)/1.055)**2.4,1.)
    def mix(a,b,t):return a+(b-a)*t
    peach,rose,line,shadow=[rgb(h) for h in ('fa9274','e8856f','9e432f','703128')]
    zc=-1.764
    width=.321
    # A single shallow line, its ends and the two soft lobes come from the
    # first portrait. No annular surface is fitted around the mouthpiece.
    def lip(x,z):
        t=abs(x)/width
        middle=zc+.027*t*t+.004*x+.0016*exp(-((abs(x)-.212)/.049)**2)
        # The lips part by a fraction of a millimetre either side of
        # the flute, with the lower lip moving a little further down.
        part=1.-smooth((t-.382)/.533)
        opening=.0096*part*smooth((abs(x)-.060)/.056)
        d=z-middle+.22*opening
        outside=max(0.,abs(d)-opening)
        crest=(x/.109)**2*exp(1.-(x/.109)**2)
        upper=(.060+.030*crest)*max(.0,1.-t**1.84)**1.08
        lower=.073*max(.0,1.-t*t)**1.315
        h=upper if d>=0 else lower
        r=outside/max(.017,h)
        # Round the ends of the crease into the skin, keeping both the
        # vertical lip profiles and the air opening unchanged.
        corner=1.-smooth((t-.772)/.226)
        end=smooth((abs(x)-.223)/.046)
        envelope=max(0.,1.-t**1.95)**1.27
        # Two low ridges, the shallow crease between them and a tiny central
        # air space. All displacements are relative to the original cheek.
        top=smooth((d+.014)/.028)
        relief=mix(.0198,.024,top)*exp(-((r-.37)/.485)**2)*envelope*(1.+.18*crest)
        relief*=1.-smooth((t-.685)/.26)
        relief+=.0033*top*exp(-((r-.65)/.25)**2)*envelope
        # Ease pressure at the centre only, preserving a full upper contour.
        relief-=.0021*top*exp(-((d-.023)/.020)**2-(x/.070)**4)
        foot=.0040*exp(-(x/.20)**2-(d/.064)**2)
        crease=exp(-(outside/(.0059+.0031*(1.-min(t,1.))))**2)*corner
        cap=exp(-((max(0.,abs(x)-.251)/.026)**2.5+(outside/.0104)**2))
        crease=mix(crease,.61*cap,end)
        throat=exp(-(d/(opening+.0035))**4)*part*smooth((abs(x)-.055)/.049)
        pocket=exp(-((x/.071)**6+(d/.0135)**6))
        depth=foot+relief-.0056*crease-.0115*throat-.065*pocket
        if end:
            # Let the furrow end in a very small round depression, with no
            # sharp highlight above it. The lip opening itself is untouched.
            dimple=exp(-((abs(x)-.258)/.028)**2-(d/.017)**2)
            depth=mix(depth,foot-.00195*dimple,end)
        dye=(1.-smooth((r-.60)/.55))*corner*(1.-.24*t*t)
        if end:
            radius=((max(0.,abs(x)-.262)/.034)**2+(outside/.0215)**2)**.5
            dye=mix(dye,.53*(1.-smooth((radius-.41)/.8)),end)
        return depth,top,dye,crease,pocket,d,h,throat,opening
    groups=[[],[],[]]
    heights=[[],[]]
    def mask(x,z):
        return (1.-smooth((abs(x)-.322)/.038))*(1.-smooth((abs(z-zc)-.094)/.045))
    def displacement(x,z):
        return lip(x,z)[0]*mask(x,z)
    def sculpt(u,v):
        x,y,z,r,g,b,a,dx,dy,dz=base(u,v)
        if abs(x)>.305 and v>=44.:
            # Drop any interpolation tail outside the philtrum.
            before=base(u,v,initial)
            k=1.-smooth((abs(x)-.305)/.035)
            y=mix(before[1],y,k)
            dx,dy,dz=mix(before[7:],np.array((dx,dy,dz)),k)
        if z< -1.607 and abs(x)<.36 and v>=44.:
            # Protect all three lip groups, including the painted upper rim.
            if z<=-1.685:k=0.
            else:
                d,h,_,opening=lip(x,z)[5:]
                k=smooth(min(z+1.685,d-1.18*h-opening-.001)/.058)
            if k<1.:
                before=base(u,v,initial)
                y=mix(before[1],y,k)
                blend=max(k,smooth((z+1.708)/.062))
                dx,dy,dz=mix(before[7:],np.array((dx,dy,dz)),blend)
        skin=np.array((r,g,b,a))
        n=len(pts)
        if abs(x)<.36 and abs(z-zc)<.145:
            depth,top,dye,crease,pocket,d,h,throat,opening=lip(x,z)
            fade=mask(x,z)
            y-=depth*fade
            tint=mix(peach,rose,top)
            col=mix(skin,tint,.97*dye*fade)
            col=mix(col,line,.76*crease)
            col=mix(col,shadow,.48*throat)
            col=mix(col,shadow,pocket*.87)
            if abs(x)<width and abs(d)<h*1.18+opening:
                groups[1+int(d<0)].append(n)
                heights[int(d<0)].append(depth*fade)
            if abs(x)<width and abs(d)<.009+opening:groups[0].append(n)
        else:col=skin
        # Derive shading from the smooth portrait and the same sculpt
        # displacement. This removes normal fans at density transitions.
        e=.00064
        if abs(x)<.361 and abs(z-zc)<.145:
            dx+=dy*(displacement(x+e,z)-displacement(x-e,z))/(2*e)
            dz+=dy*(displacement(x,z+e)-displacement(x,z-e))/(2*e)
        normals.append(tuple(Vector((dx,dy,dz)).normalized()))
        pts.append((x,y,z))
        paint.append(col)
        return n
    # Rectangular edge flow preserves the fine horizontal crease. Ease the
    # sampling density back down over three rows approaching the old cheek.
    def band(k,nx,nz):
        w=m-k
        bottom=lo+k;top=hi-k
        nu=2*w*nx;nv=(top-bottom)*nz
        ids={}
        for j in range(nv+1):
            for i in range(nu+1):
                if k<3 and i not in (0,nu) and j not in (0,nv):continue
                if k:ids[i,j]=sculpt(-w+i/nx,bottom+j/nz)
                else:
                    original_id=index(i-w,j+bottom)
                    ids[i,j]=lut[original_id]
                    normals[ids[i,j]]=tuple(skin_normal[original_id])
        if k==3:
            for j in range(nv):
                for i in range(nu):polys.append((ids[i,j],ids[i+1,j],ids[i+1,j+1],ids[i,j+1]))
        return ([ids[nu,j] for j in range(nv+1)],[ids[i,nv] for i in range(nu,-1,-1)],
                [ids[0,j] for j in range(nv,-1,-1)],[ids[i,0] for i in range(nu+1)])
    def connect(inner,outer):
        i=j=0
        m1,m2=len(inner)-1,len(outer)-1
        while i<m1 or j<m2:
            a=(i+1)/m1
            b=(j+1)/m2
            if i<m1 and j<m2 and abs(a-b)<.40/max(m1,m2):
                polys.append((inner[i],outer[j],outer[j+1],inner[i+1]))
                i+=1;j+=1
            elif i<m1 and (a<b or j==m2):
                polys.append((inner[i],outer[j],inner[i+1]))
                i+=1
            else:
                polys.append((inner[i],outer[j],outer[j+1]))
                j+=1
    previous=band(0,1,1)
    for k,nx,nz in ((1,2,3),(2,4,7),(3,8,18)):
        current=band(k,nx,nz)
        for inner,outer in zip(current,previous):connect(inner,outer)
        previous=current
    mesh=bpy.data.meshes.new('脸部 · 横向薄唇')
    mesh.from_pydata(pts,[],polys,shade_flat=False)
    mesh.update()
    assert not mesh.validate(verbose=True)
    mesh.normals_split_custom_set_from_vertices(normals)
    mesh.materials.append(source.materials[0])
    attr=mesh.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.asarray(paint,dtype=np.float32).ravel())
    mesh.color_attributes.active_color=attr
    source_name=source.name
    face.data=mesh
    if not source.users:bpy.data.meshes.remove(source)
    mesh.name=source_name
    for name,group in zip(('自然唇线','薄唇 · 上唇','薄唇 · 下唇'),groups):
        face.vertex_groups.new(name=name).add(group,1.,'REPLACE')
    face['口型']='唇中轻触扁平的吹嘴，两侧稍开，接近嘴角时自然合拢。唇色在面部 Paint 层。'
    print('Peak height above unmodified skin, mm',*[round(10*max(q),5) for q in heights])
    if flute_body.type!='MESH' or '风道入口' in flute_body:return
    # Model a short, flat, gently bevelled windway tip in the plane of the
    # relaxed lips. The chamber, finger holes, instrument transform and both
    # hands retain their original geometry and positions.
    yi=-1.8219
    slope=-.335
    to_body=rel.inverted()
    def point(x,z,back,down,tilt,bow=0.):
        return to_body@Vector((x+back*.12,yi-back+tilt*z-bow*x*x,zc-down+z+.007*x))
    def shape(p):
        q=p-origin
        s=round(q.dot(ax),4)
        if s not in (1.169,1.223,1.254,1.29,1.299):return None
        x=q.x;z=q.dot(up)
        if s==1.299 and abs(x)<.095 and abs(z)<.026:
            return point(.079*x/.093,.0112*z/.024,0.,0.,slope,.21)
        a,b,c,d,back,drop,tilt,bow={
            1.299:(.133,.066,.124,.029,0.,0.,slope,.21),
            1.29:(.149,.076,.134,.036,.011,.005,-.35,.17),
            1.254:(.154,.083,.143,.052,.055,.024,-.41,.12),
            1.169:(.158,.100,.152,.084,.147,.072,-.50,.055),
            1.223:(.093,.024,.084,.017,.103,.046,-.47,0.)}[s]
        return point(c*(x-(.002 if s==1.169 else 0.))/a,d*z/b,back,drop,tilt,bow)
    N=0
    for vt in flute_body.data.vertices:
        if (vt.co-origin).dot(ax)<1.145:continue
        target=shape(vt.co)
        if target is not None:
            vt.co=target
            N+=1
    assert N==6*148,N
    flute_body.data.update()
    flute_body['风道入口']=list(point(0.,0.,0.,0.,slope))
    flute_body['风道前段']=list(point(0.,0.,.103,.046,-.47))
    print('Sculpted terminal vertices',N,'windway entry',flute_body['风道入口'][:],flush=True)
