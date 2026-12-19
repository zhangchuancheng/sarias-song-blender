"""A single leaf shader, evaluated in the coordinate frame of each bent blade.
x is -1..1 across the blade, y is 0..1 from petiole to tip, z identifies leaves.
"""
def blade_pattern():
    t=bpy.data.node_groups.new('叶面 · 叶脉与渐变','ShaderNodeTree')
    t.interface.new_socket(name='Leaf',in_out='INPUT',socket_type='NodeSocketColor')
    t.interface.new_socket(name='Color',in_out='OUTPUT',socket_type='NodeSocketColor')
    t.interface.new_socket(name='Normal',in_out='OUTPUT',socket_type='NodeSocketVector')
    original=node(t,'NodeGroupInput',1660,710)
    output=node(t,'NodeGroupOutput',2280,617)
    src=node(t,'ShaderNodeAttribute',-1240,117)
    src.attribute_name='LeafPlane'
    dec=node(t,'ShaderNodeSeparateXYZ',-1010,87)
    t.links.new(src.outputs['Vector'],dec.inputs[0])
    def op(mode,a,b,x,y):
        n=node(t,'ShaderNodeMath',x,y)
        n.operation=mode
        for i,c in enumerate([a,b]):
            if isinstance(c,(int,float)):n.inputs[i].default_value=c
            elif c is not None:t.links.new(c,n.inputs[i])
        return n.outputs[0]
    u=op('ABSOLUTE',dec.outputs[0],None,-797,171)
    v=dec.outputs[1];valid=dec.outputs[2]
    # Four curving secondary veins emerge either side of a broad midrib.
    base=op('MULTIPLY',v,.332,-517,936)
    rim=op('MULTIPLY',u,.086,-516,733)
    lut=op('ADD',base,rim,-268,833)
    tint=op('SUBTRACT',lut,.246,-46,850)
    center=op('MULTIPLY',u,18.65,-544,488)
    center=op('SUBTRACT',1.,center,-332,561)
    center=op('MAXIMUM',0.,center,-111,553)
    k=op('MULTIPLY',center,.245,123,614)
    sway=op('POWER',u,.753,-563,127)
    trace=op('MULTIPLY',sway,.187,-341,124)
    ang=op('SUBTRACT',v,trace,-112,127)
    ang=op('MULTIPLY',ang,27.3,113,127)
    wave=op('SINE',ang,None,321,174)
    width=op('MAXIMUM',0.,wave,517,122)
    vein=op('POWER',width,18.,714,126)
    tinting=op('MULTIPLY',vein,.13,919,130)
    mixed=op('ADD',tinting,k,1117,520)
    delta=op('ADD',tint,mixed,1329,646)
    quality=op('MULTIPLY',delta,valid,1512,492)
    factor=op('ADD',1.,quality,1715,482)
    blend=node(t,'ShaderNodeVectorMath',1963,716);blend.operation='SCALE'
    t.links.new(original.outputs['Leaf'],blend.inputs[0]);t.links.new(factor,blend.inputs['Scale'])
    t.links.new(blend.outputs[0],output.inputs['Color'])
    relief=op('MULTIPLY',valid,mixed,1552,57)
    bump=node(t,'ShaderNodeBump',1958,137)
    P(bump,'Strength',.28);P(bump,'Distance',.012)
    t.links.new(relief,bump.inputs['Height']);t.links.new(bump.outputs['Normal'],output.inputs['Normal'])
    return t
blade_graph=blade_pattern()
def blade_pigment(m):
    t=m.node_tree
    if not any(n.bl_idname=='ShaderNodeGroup' and n.node_tree==blade_graph for n in t.nodes):
        g=node(t,'ShaderNodeGroup',-253,298);g.node_tree=blade_graph
        g.inputs['Leaf'].default_value=m.diffuse_color
        bs=t.nodes.get('Principled BSDF')
        t.links.new(g.outputs['Color'],bs.inputs['Base Color'])
        t.links.new(g.outputs['Normal'],bs.inputs['Normal'])
        for n in t.nodes:
            if n.bl_idname=='ShaderNodeBsdfTranslucent':t.links.new(g.outputs['Color'],n.inputs['Color'])
    return m
def leafm(prefix,palette,k=.21):
    return [blade_pigment(mat(prefix+' · '+a,a,.57,leaf=k,spec=.27)) for a in palette.split()]
blade_arrays={}
def blade_data(d,layout):
    plane=d.attributes.new(name='LeafPlane',type='FLOAT_VECTOR',domain='POINT')
    vals=np.zeros((len(d.vertices),3),np.float32)
    for start,steps,fine in layout:
        key=(steps,fine)
        if key not in blade_arrays:
            line=[-1.,-.37,0,.37,1.] if fine else [-1.,0,1.]
            blade_arrays[key]=np.asarray([(x,j/steps,1.) for j in range(steps+1) for x in line],np.float32)
        ux=blade_arrays[key]
        vals[start:start+len(ux)]=ux
    plane.data.foreach_set('vector',vals.ravel())
def leaf(b,p,q,r,m,up=Z,bow=.18,fold=.29,roll=0,steps=5,vein=None,shape=.83):
    if hasattr(b,'masonry'):start=(len(b.v),len(b.f),len(b.blades))
    d=q-p;t=unit(d);norm=V(up)
    if abs(t.dot(unit(norm)))>.995:norm=X if abs(t.x)<.89 else Y
    u=unit(norm.cross(t));v=unit(t.cross(u))
    if roll:u,v=u*cos(roll)+v*sin(roll),v*cos(roll)-u*sin(roll)
    if 'rock_idx' in globals() and m.name.startswith(('山蕨','溪边草')):
        # Bend a leaf away from the nearest solid surface. Lateral clearance
        # is greatest at the wide part of a blade, tapering towards the tip.
        for j in range(1,10):
            f=j/9;mid=p+d*f+v*(bow*4*f*(1-f))
            hit=rock_idx.find_nearest(mid,.638*r*sin(pi*f)+.021)
            if hit[0] is None:continue
            if f<.206:return
            d*=max(.21,f-.112);r*=min(.96,f+.16);bow*=f;break
    fine=m.name.startswith(('山蕨','溪边草','藤间','落叶','树梢')) and r>.064 and (not m.name.startswith('树梢') or steps>=8)
    if fine:steps=max(steps,7)
    if m.name.startswith('树梢'):steps=max(steps,5)
    vs=[];fs=[];spine=[];n=5 if fine else 3
    if m.name.startswith(('山蕨','溪边草','藤间','落叶','树梢','脉')):
        b.blades.append((len(b.v),steps,fine))
    for j in range(steps+1):
        f=j/steps;a=sin(pi*f)
        x=p+d*f+v*(bow*4*f*(1-f))
        w=r*(.009+.991*max(0,a)**shape)*(1.158-.35*f)
        if fine:
            # Slight lean at the margin. A shallow shoulder either side
            # of the midrib gives the two lobes their own highlights.
            curl=.058*sin(4.78*f+roll*3.6)*w
            vs.extend([x-u*w-v*(fold*w+curl),x-u*(.37*w)-v*(.231*fold*w+.27*curl),x,
                x+u*(.37*w)-v*(.221*fold*w-.23*curl),x+u*w-v*(.942*fold*w-curl)])
        else:vs.extend([x-u*w-v*(fold*w),x,x+u*w-v*(fold*w*.925)])
        spine.append(x+v*.0006)
        if j:
            i=j*n
            for k in range(n-1):fs.append((i-n+k,i+k,i+k+1,i-n+k+1))
    b.add(vs,fs,m)
    if vein:
        rr=min(.017,.084*r)
        b.pipe(spine,[rr*(1-j/(steps+.12)) for j in range(steps+1)],vein,n=5)
    if hasattr(b,'masonry'):clear_stone(b,p,t,start)

def clear_stone(b,p,t,start):
    # Keep the petiole on the stem while turning the blade away from the wall.
    i,k,l=start
    faces=[tuple(j-i for j in f) for f in b.f[k:]]
    patch=b.v[i:]
    def clear(vv):return not b.masonry.overlap(BVHTree.FromPolygons(vv,faces))
    if clear(patch):return
    point,normal,_,_=b.masonry.find_nearest(p)
    if (p-point).dot(normal)>=-.009:
        for lift,scale in ((.27,1.),(.63,.98),(1.163,.84),(1.71,.679)):
            turn=t.rotation_difference(unit(t+lift*normal))
            corrected=[p+(turn@(v-p))*scale for v in patch]
            if clear(corrected):
                b.v[i:]=corrected
                return
    del b.v[i:];del b.f[k:];del b.idx[k:];del b.blades[l:]
