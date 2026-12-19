"""Continuous ceramic surface from the sound chamber to the windway.
The air slot and contact plane are defined in the head frame. Distances are cm.
"""
def rounded_end(x_end,join):
    """Radius is odd in sqrt(distance) so the pole is round, with a
    shared tangent and curvature where it meets the chamber profile."""
    dx=join-x_end
    step=.0002 if dx>0 else -.0002
    r,r1,r2,r3=[np.array(slices(chamber,join+j*step)[:2]) for j in range(4)]
    tangent=(-11*r+18*r1-9*r2+2*r3)/(6*step)
    curvature=(2*r-5*r1+4*r2-r3)/(step*step)
    d=2*dx*tangent
    e=d+4*dx*dx*curvature
    c=(e-3*(d-r))/8
    b=(d-r)/2-2*c
    a=r-b-c
    def at(x):
        u=sqrt(sat((x-x_end)/dx))
        return u*(a+u*u*(b+c*u*u))
    return at

def glazed_neck(arc,surface,add_loop):
    # As the pipe is inclined, a circular ring placed at a fixed height
    # would cut into one side of the chamber. Match the chamber's position,
    # first derivative and second derivative at every angle instead.
    def row_spline(p):
        return np.asarray(p,dtype=np.float64)
    def sample(rows,i,t):
        a,b,c,d=rows[i-1:i+3]
        return ((1.-t)**3*a+(4.-6.*t*t+3.*t**3)*b+(1.+3.*t+3.*t*t-3.*t**3)*c+t**3*d)/6.
    def ring(c,x,y,w,h,p):
        return windroot+wind*y+X*(x+w*sp(cos(c),p))+crosswind*h*sp(sin(c),p)
    # Keep the terminal bevel and channel exactly in the space of the lips.
    body_from_face=(F.inverted()@flute).inverted()
    def headpoint(x,z,back,down,tilt,bow=0.):
        return body_from_face@V((x+back*.12,-1.8219-back+tilt*z-bow*x*x,-1.764-down+z+.007*x))
    def port(c,w,h,back,down,tilt,bow,p):
        return headpoint(w*sp(cos(c),p),-h*sp(sin(c),p),back,down,tilt,bow)
    stations=[]
    for theta in arc:
        def skin(s):
            return surface(.242+(.413-.080*s)*cos(theta),a_stream+(.662-.128*s)*sin(theta))
        start=skin(0.)
        step=.08
        lo,hi=skin(-step),skin(step)
        speed=(hi-lo)/(.16)
        acceleration=(hi+lo-2*start)/(step*step)
        p=start-acceleration/6
        rows=[p-speed+acceleration*.5,p,p+speed+acceleration*.5,
              surface(.238+.278*cos(theta),a_stream+.449*sin(theta))+wind*.040]
        for k in [(-.014,.677,.248,.212,.990),(-.025,.775,.220,.185,.961),
                  (-.034,.873,.199,.163,.939),(-.039,.966,.181,.141,.917),
                  (-.042,1.055,.167,.119,.883)]:
            rows.append(ring(theta,*k))
        for k in [(.154,.086,.154,.077,-.50,.054,.794),
                  (.145,.055,.069,.032,-.421,.115,.725),
                  (.136,.038,.016,.007,-.359,.166,.695),
                  (.131,.030,.001,.0005,-.335,.205,.664),
                  (.124,.029,0.,0.,-.335,.21,.638)]:
            rows.append(port(theta,*k))
        rows.append(2.*rows[-1]-rows[-2])
        stations.append(rows)
    controls=row_spline(stations).transpose(1,0,2)
    rows=[]
    for i in range(1,len(controls)-2):
        count=16 if i<5 else (9 if i<10 else 17)
        rows.extend(sample(controls,i,j/count) for j in range(count))
    rows.append(controls[-2])
    for r in rows:add_loop(r.tolist())
    # Measure the turns on the external surface independently of shading.
    path=np.asarray(rows)
    normal=np.cross(np.roll(path,-1,axis=1)-path,np.roll(path,-1,axis=0)-path)[:-1]
    length=np.linalg.norm(normal,axis=2)
    assert length.min()>1.e-9
    normal/=length[:,:,None]
    turn=np.rad2deg(np.arccos(np.clip((normal[1:]*normal[:-1]).sum(axis=2),-1.,1.)))
    print('Neck loft',len(rows),'by',len(arc),'outer ring normal step in degrees',
          np.percentile(turn,[50,90,99,100]),'peak at',np.unravel_index(turn.argmax(),turn.shape),flush=True)
    add_loop([port(c,.079,.0112,0.,0.,-.335,.21,.693) for c in arc])
    add_loop([port(c,.084,.017,.103,.046,-.47,0.,.698) for c in arc])
    return headpoint(0.,0.,0.,0.,-.335),headpoint(0.,0.,.103,.046,-.47)

def tune_honey_glaze(material):
    # A translucent-looking honey glaze, with a soft secondary reflection.
    from math import pow
    def rgb(h):return tuple(pow((int(h[j:j+2],16)/255+.055)/1.055,2.4) for j in (0,2,4))+(1.,)
    nodes=material.node_tree.nodes
    b=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value=.267
    b.inputs['Coat Weight'].default_value=.309
    b.inputs['Coat Roughness'].default_value=.225
    material.roughness=.267
    ramp=next(n for n in nodes if n.type=='VALTORGB')
    ramp.color_ramp.elements[0].color=rgb('dba052')
    ramp.color_ramp.elements[1].color=rgb('e4ac5f')
    texture=ramp.inputs[0].links[0].from_node
    texture.inputs['Scale'].default_value=30.
    texture.inputs['Detail'].default_value=2.
    texture.inputs['Roughness'].default_value=.49
    bump=next(n for n in nodes if n.type=='BUMP')
    bump.inputs['Strength'].default_value=.105
    bump.inputs['Distance'].default_value=.0016

def export_form(ob,directory,tag):
    """Transfer the boolean result to the linked sculpture without rebuilding the forest."""
    import numpy as np
    mesh=ob.data
    assert tag.isalnum() and len(mesh.materials)==3
    assert not any(e.use_edge_sharp for e in mesh.edges)
    def read(items,name,size,dtype):
        a=np.empty(len(items)*size,dtype=dtype)
        items.foreach_get(name,a)
        return a
    directory.mkdir(parents=True,exist_ok=True)
    path=directory/(tag+'.npz')
    assert not path.exists(),path
    np.savez(path,verts=read(mesh.vertices,'co',3,np.float32).reshape(-1,3),
        size=read(mesh.polygons,'loop_total',1,np.int32),
        indices=read(mesh.loops,'vertex_index',1,np.int32),
        mat=read(mesh.polygons,'material_index',1,np.int32),
        smooth=read(mesh.polygons,'use_smooth',1,np.bool_),
        inlet=ob['风道入口'][:],bore=ob['风道前段'][:])
    print('Shell transfer ready',path,flush=True)

def import_form(ob,directory,tag):
    import numpy as np,bpy
    data=np.load(directory/(tag+'.npz'))
    old=ob.data
    assert old.users==1 and not old.shape_keys and not ob.vertex_groups
    assert np.max(abs(data['inlet']-ob['风道入口'][:]))<.00001
    assert np.max(abs(data['bore']-ob['风道前段'][:]))<.00001
    for key,field in [('风道入口','inlet'),('风道前段','bore')]:ob[key]=data[field].tolist()
    mesh=bpy.data.meshes.new('陶瓷 · 连续肩线')
    size=data['size'];idx=data['indices'].tolist()
    end=np.cumsum(size)
    polys=[idx[j-k:j] for j,k in zip(end,size)]
    mesh.from_pydata(data['verts'].tolist(),[],polys,shade_flat=False)
    mesh.update()
    for mat in old.materials:mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index',data['mat'])
    mesh.polygons.foreach_set('use_smooth',data['smooth'])
    assert not mesh.validate(verbose=True)
    preview=mesh.color_attributes.new(name='预览色',type='BYTE_COLOR',domain='CORNER')
    colors=np.asarray([tuple(q.diffuse_color) for q in mesh.materials],dtype=np.float32)
    preview.data.foreach_set('color',np.repeat(colors[data['mat']],size,axis=0).ravel())
    mesh.color_attributes.active_color=preview
    mesh.update()
    oldname=old.name
    ob.data=mesh
    if not old.users:bpy.data.meshes.remove(old)
    mesh.name=oldname
    print('Linked ceramic',len(mesh.vertices),'verts',len(mesh.polygons),'faces',flush=True)
