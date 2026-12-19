"""A stand of trees beyond the physical plinth for the two immersive views.
Every element is volumetric geometry or an individually bent leaf."""
def far_material(label,rgb):
    m=mat(label+' · '+rgb,rgb)
    t=m.node_tree;t.nodes.clear()
    op=node(t,'ShaderNodeOutputMaterial',185,76)
    e=node(t,'ShaderNodeEmission',-94,76);P(e,'Color',col(rgb));P(e,'Strength',1.0)
    t.links.new(e.outputs[0],op.inputs[0])
    if label in ('林中树影','林间树梢'):
        coord=node(t,'ShaderNodeNewGeometry',-1195,217)
        wave=node(t,'ShaderNodeTexNoise',-971,179)
        P(wave,'Scale',.277 if label=='林中树影' else .876);P(wave,'Detail',2.75);P(wave,'Distortion',.42)
        t.links.new(coord.outputs['Position'],wave.inputs['Vector'])
        tone=node(t,'ShaderNodeValToRGB',-732,202)
        tone.color_ramp.elements[0].position=.242;tone.color_ramp.elements[0].color=tinted(rgb,.407)
        tone.color_ramp.elements[1].position=.777;tone.color_ramp.elements[1].color=tinted(rgb,1.845)
        t.links.new(wave.outputs['Fac'],tone.inputs[0])
        layer=node(t,'ShaderNodeLayerWeight',-418,519)
        edge=node(t,'ShaderNodeMixRGB',-362,192);edge.blend_type='SCREEN'
        edge.inputs[2].default_value=col('2f544e')
        t.links.new(layer.outputs['Facing'],edge.inputs[0])
        t.links.new(tone.outputs[0],edge.inputs[1]);t.links.new(edge.outputs[0],e.inputs[0])
    m.cycles.emission_sampling='NONE'
    return m
def cinema_grove():
    R.seed(1892)
    global distant_grove, foreground
    distant_grove=group('13 · Distant glade | 林深处（特写布景）')
    b=Batch()
    def finish(name):
        o=b.finish(name)
        o.visible_shadow=o.visible_diffuse=o.visible_glossy=o.visible_volume_scatter=o.visible_transmission=False
        return o
    # A semicircle that stops short of the studio sweep. Each layer is lighter
    # and cooler than the layer before it, simulating progressively more haze.
    mist=[col(c) for c in ['102e32','225259','41847e','81bbaa','a7cda1']]
    sky=mat('远景 · 林中天光','427b77',.93,paint=True)
    t=sky.node_tree
    p=t.nodes.get('Principled BSDF')
    t.links.new(t.nodes.get('Color Attribute').outputs[0] if t.nodes.get('Color Attribute') else next(n for n in t.nodes if n.bl_idname=='ShaderNodeVertexColor').outputs[0],p.inputs['Emission Color'])
    P(p,'Emission Strength',.98);sky.cycles.emission_sampling='NONE'
    path=[];colors=[]
    for i in range(22):
        z=-7+i*2.5;loop=[]
        for j in range(50):
            a=tau*j/50
            loop.append((51*sin(a),51*cos(a),z))
            f=sat(.498+.476*sin(a*6.1+.38)+.142*cos(a*11.2+.29))
            k=sat((z-1.203+3*f)/34)*3.999
            colors.append(tinted(interp(mist[int(k)],mist[int(k)+1],k-int(k)),.579+.422*f))
        path.append(loop)
    o=rings('远山 · 冷色渐变',path,sky,cap=False,rev=False,paint=colors)
    o.visible_shadow=o.visible_diffuse=o.visible_glossy=o.visible_transmission=o.visible_volume_scatter=False
    o.display_type='WIRE';o.hide_select=True
    for j,(r,count,trunkc,leafc) in enumerate([
        (43.,26,'326964 48847a 4a877b 41817a','549978 609f7c 579f7e 629f7c 79bf88 a1d787'),
        (34.,20,'274e4e 1e5656 355959 255854','366960 49936f 51966f 629765 7cac60 699558'),
        (24.,15,'204747 184441 284946 214949','274748 174c47 214d44 36523f 376b4d 507f53')
    ]):
        barks0=[far_material('林中树影',c) for c in trunkc.split()]
        leaves0=[far_material('林间树梢',c) for c in leafc.split()]
        lo=U(-.212,.211)
        for i in range(count):
            a=lerp(-1.28,1.532,(i+U(.122,.893)+lo)/count)
            d=V((sin(a),cos(a),0));ss=V((cos(a),-sin(a),0))
            p=d*(r+U(-1.8,1.7))-Z*4;w=U(.722,2.431);inc=U(-5.,4.)
            path=[]
            for k in range(11):
                path.append(p+Z*(k*4.166)+ss*(k*inc/10+1.82*sin(.775*k+i*.47)+.474*sin(1.61*k-i)))
            bark=R.choice(barks0)
            b.pipe(path,[w*lerp(1.08,.33,t/10) for t in range(11)],bark,n=10,k=2,up=X)
            for k in range(4):
                m=R.randint(2,8)
                org=path[m]
                tip=org+ss*((-1)**k*U(3.5,8))+Z*U(3.5,8.)+d*.62
                b.pipe([org,org.lerp(tip,.433)-Z*U(1.34,2.62),tip],[.522*w,.306*w,.042*w],bark,n=7,k=3)
                center=tip if k>0 else p+Z*U(2.8,10.54)
                for f in range(3):
                    q=center+ss*U(-2.,2.)+Z*U(-1.21,1.3)+d*U(-2.4,2.)
                    b.dot(q,U(1.89,3.673),R.choice(leaves0[:4]),10,(1,1,.673))
                    for l in range(11):
                        v=q+ss*U(-3.412,3.255)+Z*U(-1.6,2.)-d*1.898
                        w0=U(.629,1.649)
                        leaf(b,v,v+(Z*U(-.775,.781)+ss*U(-1.05,1.13)+d*.244)*w0,w0*.348,R.choice(leaves0),-d,.26,.35,U(-.644,.724),steps=3)
        finish(['远景树影 · 翡翠','远景树影 · 苍青','远景树影 · 松烟'][j])
    lights=[far_material('暖光 · 林间','fffdb3'),far_material('薄荷 · 林间','ceffbf'),far_material('暖日 · 林间','ffbe61')]
    for m in lights:next(n for n in m.node_tree.nodes if n.bl_idname=='ShaderNodeEmission').inputs['Strength'].default_value=2.79
    for j in range(109):
        a=U(-1.31,1.633);p=V((sin(a),cos(a),0))*U(16.823,31.094)+Z*U(2.451,23.657)
        b.dot(p,U(.043,.138),R.choice(lights))
    finish('林间 · 散景亮点')
    # Separate foreground accents only for the low camera
    foreground=group('14 · Foreground | 近景蕨叶（林间镜头）')
    for x,y,scale0,theta in [(-10.41,-12.282,5.431,.48),(6.062,-13.03,5.759,2.32),(4.9,-15.064,4.524,2.98)]:
        p=flatpoint(x,y,-.24)
        for k in range(6):
            fernleaf(b,p+in_disk(.264),scale0*U(.655,1.174),1 if k%2 else -1,theta+U(-1.715,1.67))
        for k in range(5):
            q=p+in_disk(.56);q.z+=U(1.982,3.483)
            mid=p.lerp(q,.61)+in_disk(.328)
            b.pipe([p,mid,q],[.027,.019,.013],linegreen,5,k=4)
            petals(b,q,U(.193,.31),R.choice([cup,azure,white]),unit(-Y+Z*.6),n=5)
            leaf(b,mid,mid+in_disk(.713)+Z*.557,.167,R.choice(leafmid),Y,bow=.13)
            b.dot(q-Z*.791+in_disk(.295),U(.018,.059),R.choice(lights),9)
    b.finish('蕨叶 · 前景的花簇')
def atmosphere_on(i):
    distant_grove.hide_render=i not in (1,3)
    foreground.hide_render=i!=3
cinema_grove()
atmosphere_on(0)
