"""Narrow clearings in the canopy and illuminated pollen.
The light field is computed in 3D around the path of each beam, in centimetres."""
def volume_band(t,pos,a,b,radius,energy,x,y):
    # Transform the ray to a local space where a unit sphere covers its falloff.
    direction=unit(V(b)-V(a))
    mid=(V(a)+V(b))*.5
    extent=(V(b)-V(a)).length*.5
    center=node(t,'ShaderNodeVectorMath',x,y);center.operation='SUBTRACT'
    t.links.new(pos,center.inputs[0]);center.inputs[1].default_value=mid
    orient=node(t,'ShaderNodeVectorRotate',x+181,y)
    orient.rotation_type='EULER_XYZ';orient.invert=True
    orient.inputs['Rotation'].default_value=direction.to_track_quat('Z','Y').to_euler()
    t.links.new(center.outputs[0],orient.inputs[0])
    shape=node(t,'ShaderNodeVectorMath',x+370,y);shape.operation='MULTIPLY'
    t.links.new(orient.outputs[0],shape.inputs[0]);shape.inputs[1].default_value=(1/radius,1/radius,1/extent)
    d=node(t,'ShaderNodeVectorMath',x+572,y);d.operation='DOT_PRODUCT'
    t.links.new(shape.outputs[0],d.inputs[0]);t.links.new(shape.outputs[0],d.inputs[1])
    r=node(t,'ShaderNodeMapRange',x+761,y);r.interpolation_type='SMOOTHSTEP'
    t.links.new(d.outputs[1],r.inputs[0])
    P(r,'From Min',-.1);P(r,'From Max',.992);P(r,'To Min',energy);P(r,'To Max',0.)
    return r.outputs[0]
def glimmers(t,scat,out):
    pos=node(t,'ShaderNodeNewGeometry',-1961,-106)
    paths=[
        ((-8.611,2.415,23.31),(2.89,-5.58,3.67),2.012,.0515),
        ((-8.231,2.274,23.43),(2.283,-4.854,5.18),.664,.152),
        ((-8.921,1.839,23.14),(2.467,-6.24,3.291),.244,.145),
        ((-5.935,3.26,22.895),(3.572,-3.91,6.964),.428,.087),
        ((-4.99,4.43,21.733),(6.451,-3.944,2.348),1.573,.057),
        ((-5.32,4.94,21.851),(5.359,-2.66,3.815),.22,.201),
        ((-4.982,3.222,21.697),(6.994,-5.096,1.297),.601,.127),
        ((-10.7,3.223,20.034),(-1.876,-3.012,4.42),.921,.083),
        ((-1.8,4.847,21.6),(10.993,-3.17,2.321),1.147,.064),
        ((-1.604,3.554,22.33),(10.88,-4.035,1.8),.407,.111)]
    glow=None
    for k,line in enumerate(paths):
        f=volume_band(t,pos.outputs['Position'],*line,-1714,1149-378*k)
        if glow is not None:
            n=node(t,'ShaderNodeMath',-617,1149-378*k);n.operation='ADD'
            t.links.new(glow,n.inputs[0]);t.links.new(f,n.inputs[1])
            glow=n.outputs[0]
        else:glow=f
    e=node(t,'ShaderNodeEmission',-341,-558);P(e,'Color',col('ffdc8c'))
    t.links.new(glow,e.inputs['Strength'])
    combine=node(t,'ShaderNodeAddShader',167,-299)
    t.links.new(e.outputs[0],combine.inputs[1]);t.links.new(scat.outputs[0],combine.inputs[0])
    out.location=(427,-266);t.links.new(combine.outputs[0],out.inputs[1])
def leaf_light():
    lamp('发梢 · 金色闪光',(-5.467,1.689,20.751),(-1.422,-4.969,13.653),2329,'ffe493',.469,'SPOT',27,.871)
    lamp('叶缝 · 斜照',(-7.133,1.54,21.444),(-2.82,-10.641,1.566),1767,'ffe5a3',.356,'SPOT',33,.748)
    lamp('薄荷 · 轮廓',(4.89,-1.239,15.825),(1.6,-4.23,12.613),496,'a5f7e5',.551,'SPOT',53,.81)
    lamp('门廊 · 青苔',(-3.72,6.81,17.641),(3.34,8.92,13.429),387,'a0d9ff',1.285,'SPOT',66,.922)
