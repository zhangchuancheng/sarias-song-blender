"""The geometry here is authored in centimetres. The front of the scene is -Y."""
import bpy, bmesh, sys, os, random, math, time, gc
from mathutils import Vector as V, Matrix as M, Euler, Quaternion
from math import sin,cos,pi,tau,sqrt,exp,radians as rad,atan2,acos,floor
from pathlib import Path
import numpy as np
R=random.Random(187)
U=R.uniform
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=.01
scene.unit_settings.length_unit='CENTIMETERS'
BU=Path(__file__).resolve().parent
OUT=BU.parent
TMP=Path(os.environ.get('SARIA_TEMP',str(BU)))
BASENAME="森林圣域-萨莉亚之歌"
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
zero=V((0,0,0))
I=M.Identity(4)
def rot(x=0,y=0,z=0):return Euler(tuple(map(rad,(x,y,z)))).to_matrix().to_4x4()
def tr(p):return M.Translation(V(p))
def scale(x,y,z):return M.Diagonal(V((x,y,z,1)))
def lerp(a,b,t):return a+(b-a)*t
def sat(x):return max(0,min(1,x))
def sm(x):x=sat(x);return x*x*(3-2*x)
def unit(a):return V(a).normalized()
def sign(x):return -1 if x<0 else 1
def sp(x,p):return sign(x)*abs(x)**p
def linear(a):return ((a+.055)/1.055)**2.4 if a>.04045 else a/12.92
def col(h):
    if type(h)!=str:return tuple(h)
    h=h.lstrip('#')
    return tuple(linear(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
def tinted(color,k):return tuple(c*k for c in col(color)[:3])+(1,)
def interp(a,b,t):return tuple(lerp(x,y,t) for x,y in zip(a,b))
MATS={};collections={};current=None;RIG=None
def group(path,rig=None):
    global current,RIG
    c=scene.collection;name=''
    for label in path.split('/'):
        name+='/'+label
        if name not in collections:
            collections[name]=bpy.data.collections.new(label)
            c.children.link(collections[name])
        c=collections[name]
    current=c;RIG=rig
    return c
def link(o,A=None):
    current.objects.link(o)
    if RIG is not None:o.parent=RIG
    if A is not None:o.matrix_basis=A
    return o
def anchor(name,A,size=.25):
    e=link(bpy.data.objects.new(name,None),A)
    e.empty_display_type='PLAIN_AXES';e.empty_display_size=size;e.hide_render=True
    return e
def P(n,name,v):
    if name in n.inputs:n.inputs[name].default_value=v
def node(tree,id,x,y):
    n=tree.nodes.new(id);n.location=(x,y);return n
def mat(name,c,rough=.53,metal=0,**kw):
    if name in MATS:return MATS[name]
    m=bpy.data.materials.new(name);m.use_nodes=True
    MATS[name]=m;m.diffuse_color=col(c);m.roughness=rough;m.metallic=metal
    t=m.node_tree;b=t.nodes.get('Principled BSDF');b.location=(60,300)
    t.nodes.get('Material Output').location=(400,300)
    P(b,'Base Color',col(c));P(b,'Roughness',rough);P(b,'Metallic',metal)
    P(b,'Specular IOR Level',kw.get('spec',.32))
    if 'coat' in kw:P(b,'Coat Weight',kw['coat']);P(b,'Coat Roughness',.29)
    if 'sheen' in kw:P(b,'Sheen Weight',kw['sheen'])
    if 'sss' in kw:P(b,'Subsurface Weight',kw['sss']);P(b,'Subsurface Scale',.046);P(b,'Subsurface Radius',(1.,.46,.22))
    if 'emit' in kw:P(b,'Emission Color',col(c));P(b,'Emission Strength',kw['emit'])
    if kw.get('paint'):
        a=node(t,'ShaderNodeVertexColor',-640,390);a.layer_name='Paint'
        t.links.new(a.outputs[0],b.inputs['Base Color'])
    if 'noise' in kw or 'bump' in kw:
        tc=node(t,'ShaderNodeTexCoord',-1140,0)
        v=tc.outputs[kw.get('space','Object')]
        if 'stretch' in kw:
            sc=node(t,'ShaderNodeVectorMath',-939,0);sc.operation='MULTIPLY';sc.inputs[1].default_value=kw['stretch'];t.links.new(v,sc.inputs[0]);v=sc.outputs[0]
        if 'noise' in kw:
            c0,c1,f=kw['noise']
            n=node(t,'ShaderNodeTexNoise',-710,270);P(n,'Scale',f);P(n,'Detail',4.0);P(n,'Roughness',.65);P(n,'Distortion',kw.get('distort',.18))
            t.links.new(v,n.inputs[0]);r=node(t,'ShaderNodeValToRGB',-440,290);t.links.new(n.outputs[0],r.inputs[0])
            for e,a,cx in zip(r.color_ramp.elements,[.22,.78],[c0,c1]):e.position=a;e.color=col(cx)
            t.links.new(r.outputs[0],b.inputs['Base Color'])
        if 'bump' in kw:
            f,h,k=kw['bump']
            n=node(t,'ShaderNodeTexNoise',-680,-145);P(n,'Scale',f);P(n,'Detail',2.);P(n,'Roughness',.61)
            t.links.new(v,n.inputs[0]);bump=node(t,'ShaderNodeBump',-350,-125)
            t.links.new(n.outputs[0],bump.inputs['Height']);P(bump,'Distance',h);P(bump,'Strength',k)
            t.links.new(bump.outputs[0],b.inputs['Normal'])
    if kw.get('leaf'):
        o=t.nodes.get('Material Output');o.location=(640,270)
        n=node(t,'ShaderNodeBsdfTranslucent',86,570);n.inputs[0].default_value=tinted(c,1.3)
        mix=node(t,'ShaderNodeMixShader',390,300);mix.inputs[0].default_value=kw.get('leaf')
        t.links.new(b.outputs[0],mix.inputs[1]);t.links.new(n.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],o.inputs[0])
    return m
def mesh(name,vs,fs,ma,A=None,smooth=True,paint=None,idx=None):
    d=bpy.data.meshes.new(name)
    d.from_pydata(vs,[],fs,shade_flat=not smooth);d.update()
    if ma:
        for m in (ma if isinstance(ma,(list,tuple)) else [ma]):d.materials.append(m)
    if idx is not None:d.polygons.foreach_set('material_index',np.array(idx,dtype=np.int32))
    if paint is not None:
        c=d.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
        c.data.foreach_set('color',np.array(paint,dtype=np.float32).reshape(-1))
    return link(bpy.data.objects.new(name,d),A)
def sub(o,n=1):
    m=o.modifiers.new('曲面细分','SUBSURF');m.levels=min(n,1);m.render_levels=n
    return o
def bevel(o,w,segs=3,ang=30,weighted=True):
    if w>0:
        m=o.modifiers.new('柔边','BEVEL');m.width=w;m.segments=segs;m.limit_method='ANGLE';m.angle_limit=rad(ang);m.harden_normals=True
        if weighted:
            n=o.modifiers.new('保留平面法线','WEIGHTED_NORMAL');n.keep_sharp=True
    return o
def solid(o,w):
    m=o.modifiers.new('厚度','SOLIDIFY');m.thickness=w;m.offset=0
    return o
def grid(m,n,caps=True,closed=False,rev=False):
    f=[]
    for k in range(m if closed else m-1):
        a=k*n;b=(k+1)%m*n
        f.extend((a+i,a+(i+1)%n,b+(i+1)%n,b+i) for i in range(n))
    if caps and not closed:
        f.append(tuple(range(n-1,-1,-1)));f.append(tuple(range((m-1)*n,m*n)))
    return [tuple(reversed(p)) for p in f] if rev else f
def rings(name,rs,ma,A=None,cap=True,smooth=True,rev=False,**kw):
    return mesh(name,[v for l in rs for v in l],grid(len(rs),len(rs[0]),cap,rev=rev),ma,A,smooth,**kw)
def cv(pts,N=5,loop=False):
    # interpolating cardinal spline with one-sided end tangents
    p=[V(q) for q in pts];q=[]
    if N==1:return p
    for i in range(len(p) if loop else len(p)-1):
        a,b=p[i],p[(i+1)%len(p)]
        u=(b-p[i-1])*.5 if i or loop else b-a
        v=(p[(i+2)%len(p)]-a)*.5 if loop or i+2<len(p) else b-a
        for j in range(N):
            t=j/N
            q.append(a+t*(u+t*((b-a)*3-u*2-v+t*((a-b)*2+u+v))))
    if not loop:q.append(p[-1])
    return q
def scalars(s,n,k,loop):
    if type(s) in [int,float]:return [s]*n
    return [q.x for q in cv([(a,0,0) for a in s],k,loop)]
def frames(ps,up,loop=False):
    count=len(ps);last=None
    for i,p in enumerate(ps):
        a=ps[i-1] if loop or i else ps[0];b=ps[(i+1)%count] if loop or i<count-1 else ps[i]
        t=unit(b-a)
        if last is None:
            w=V(up)
            if abs(t.dot(w.normalized()))>.997:w=Y if abs(t.y)<.9 else X
            u=unit(w-t*t.dot(w))
        else:u=unit(prev.rotation_difference(t)@last)
        last=u;prev=t;v=t.cross(u)
        yield u,v,t
def tube(name,pts,r,ma,A=None,n=12,k=4,up=X,d=None,loop=False,cap=True,twist=0,ridge=None):
    ps=cv(pts,k,loop);rs=scalars(r,len(ps),k,loop);ds=rs if d is None else scalars(d,len(ps),k,loop)
    ray=[(cos(i*tau/n),sin(i*tau/n)) for i in range(n)];vs=[]
    for j,(u,v,t) in enumerate(frames(ps,up,loop)):
        f=j/(len(ps)-1)
        if twist:
            u,v=u*cos(twist*f)+v*sin(twist*f),v*cos(twist*f)-u*sin(twist*f)
        u*=max(rs[j],.0006);v*=max(ds[j],.0006)
        vs.extend(ps[j]+(u*x+v*y)*(1 if ridge is None else ridge(i*tau/n,f)) for i,(x,y) in enumerate(ray))
    return mesh(name,vs,grid(len(ps),n,cap,loop),ma,A)
def loopline(name,pts,r,ma,A=None,n=8,k=1,up=Z):return tube(name,pts,r,ma,A,n,k,up,loop=True)
def lathe(name,profile,ma,A=None,N=48,k=1,cap=True,power=1,**kwargs):
    # z radius-x radius-y offset-y offset-x
    vals=[list(row)+[0.]*(5-len(row)) for row in profile]
    for a in vals:
        if a[2]==0:a[2]=a[1]
    ps=list(zip(cv([x[:3] for x in vals],k),cv([x[3:] for x in vals],k)))
    ray=[(sp(sin(tau*i/N),power),-sp(cos(tau*i/N),power)) for i in range(N)]
    rs=[[(sx+rx*x,sy+ry*y,z) for x,y in ray] for (z,rx,ry),(sy,sx) in ps]
    return rings(name,rs,ma,A,cap,**kwargs)
def ball(name,pos,size,ma,A=I,N=24,L=None):
    s=(size,)*3 if type(size) in [int,float] else size
    L=L or max(8,N//2)
    prof=[(s[2]*sin(a),s[0]*cos(a),s[1]*cos(a)) for a in np.linspace(-pi/2+.002,pi/2-.002,L+1)]
    return lathe(name,prof,ma,A@tr(pos),N)
def cuboid(name,pos,size,ma,A=I,b=.02,n=3):
    x,y,z=[s*.5 for s in size]
    v=[(i*x,j*y,k*z) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    return bevel(mesh(name,v,grid(2,4),ma,A@tr(pos),False),b,n)
def oval(name,pos,rx,ry,w,ma,A=I,N=48,n=8):
    return loopline(name,[(rx*cos(a*tau/N),ry*sin(a*tau/N),0) for a in range(N)],w,ma,A@tr(pos),n)
def pathplate(name,border,thick,ma,A=I,b=.01):
    # counter-clockwise viewed from front, extrusion in Y
    if sum(v[0]*w[1]-w[0]*v[1] for v,w in zip(border,border[1:]+border[:1]))<0:border=border[::-1]
    return bevel(rings(name,[[(x,y,z) for x,z in border] for y in (thick/2,-thick/2)],ma,A,smooth=False),b)
def seedgold():
    return mat('鎏金 · 蜂蜜','e7b356',.28,.64,coat=.18)
gold=seedgold()
