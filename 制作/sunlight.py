# Photographic lighting and six views. The environment has its own switchable collection.
camSpec=[
    ('01-收藏品全景',(2.271,-104.39,34.7),(.531,0,12.378),68.44,0,(0,-4,12),3200,4000),
    ('02-萨莉亚特写',(-7.356,-31.548,12.746),(-.967,-5.3,12.152),62.015,.1696,(0,-5.883,11.78),3840,2160),
    ('03-森林侧景',(-63.71,-67.76,34.84),(-1.611,.834,12.16),61.88,0,(-1,-4,11),3200,4000),
    ('04-林间的陶笛声',(-6.136,-25.758,5.309),(-.352,-3.614,8.45),25.27,.0517,(-.1,-5.938,11.505),3840,2160),
    ('05-俯视全景',(8.484,-75.839,93.558),(.408,-1.139,11.374),68.642,0,(0,-5,8.8),3200,3200),
    ('06-背面展示',(23.58,102.85,29.46),(-.627,0,11.974),65.923,0,(0,7,12),3200,4000)
]
cams=[camera(*spec[:-2]) for spec in camSpec]
scene.camera=cams[0]
def seamless():
    group('10 · Air | 光与薄雾/03 · Cyclorama | 环形摄影棚')
    m=mat('幕布 · 深蓝杉','192f34',.734,spec=.254)
    t=m.node_tree;bs=t.nodes.get('Principled BSDF')
    vec=node(t,'ShaderNodeNewGeometry',-993,178)
    d=node(t,'ShaderNodeVectorMath',-759,166);d.operation='LENGTH';t.links.new(vec.outputs['Position'],d.inputs[0])
    s=node(t,'ShaderNodeMath',-526,176);s.operation='DIVIDE';s.inputs[1].default_value=71;t.links.new(d.outputs[1],s.inputs[0])
    ramp=node(t,'ShaderNodeValToRGB',-257,187);rc=ramp.color_ramp
    rc.elements[0].position=.268;rc.elements[0].color=col('060f15');rc.elements[1].position=.998;rc.elements[1].color=col('132832')
    for f,c in [(.394,'122733'),(.637,'23424a'),(.827,'2d534e')]:rc.elements.new(f).color=col(c)
    t.links.new(s.outputs[0],ramp.inputs[0]);t.links.new(ramp.outputs[0],bs.inputs['Emission Color']);P(bs,'Emission Strength',.71)
    o=lathe('摄影棚 · 无缝深青背景',[(-4.016,.015),(-4.016,20),(-4.017,34),(-4.016,40),(-3.68,44),(-2.6,47),(-.2,50),(3.12,52.34),(8,54.04),(13,54.74),(20,55),(46,55.2),(85,55.22)],m,N=100,cap=False,rev=True)
    o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;o.visible_transmission=False;o.visible_volume_scatter=False
    o.display_type='WIRE';o.hide_select=True
    # Only rays looking away from the origin should see the cyclorama.
    out=t.nodes.get('Material Output');out.location=(824,438)
    v=node(t,'ShaderNodeNewGeometry',63,581)
    trans=node(t,'ShaderNodeBsdfTransparent',349,739);mix=node(t,'ShaderNodeMixShader',578,522)
    t.links.new(v.outputs['Backfacing'],mix.inputs[0])
    t.links.new(bs.outputs[0],mix.inputs[1]);t.links.new(trans.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs[0])
    return o
def lumiere():
    sky('cef3ff',.199,'122730')
    def area(n,p,q,e,c,w):return lamp(n,p,q,e,c,w)
    lamp('日光 · 午后三时',(-20,6.7,36),(0,-4,6),2.26,'ffecbf',4.61,'SUN')
    area('叶缝暖光',(-13.39,-19.65,22.867),(.0,-3.24,8.86),4520,'ffe3bd',8.21)
    area('柔光箱 · 脸与手指',(-3.34,-21.186,13.66),(0,-5.,11),1413,'fff0e7',7.83)
    area('水色反射',(14.238,-16.13,15.561),(-1.26,-4.77,9.757),2871,'97cfff',12.95)
    ribbon=area('发丝上的一道暖光',(-5.6,-10.644,19.795),(-.734,-4.923,13.927),163,'fff3d5',2.458)
    ribbon.data.shape='RECTANGLE';ribbon.data.size_y=.69
    ribbon.data.spread=rad(88)
    area('树梢天光',(-.82,-4.583,44.441),(-.86,1.4,23.26),5610,'b2e9ff',21)
    area('浅金逆光',(-10.63,18.46,34.13),(0,3.432,14),11432,'ffdd8f',12.041)
    area('月影 · 轮廓',(7.65,21.44,17.31),(-1.014,2.18,11.418),6790,'86cbea',11.645)
    area('镶片反射',(.92,-32.2,1.863),(.0,-17.994,-2.24),1531,'ffe7c2',9.511)
    lamp('叶隙 · 顶光',(-4.702,1.589,19.78),(0.46,-3.98,10.45),1790,'ffe7a2',.621,'SPOT',54,.63)
    lamp('南侧一束光',(-6.113,.538,19.4),(2.27,-9.512,2.827),3789,'fff3c0',.742,'SPOT',25,.719)
    lamp('林深 · 苍翠',(-4.279,5.144,10.644),(0,0,0),196,'5ecac0',2.71,'POINT')
    lamp('小径 · 碧影',(7.821,-.961,10.566),(0,0,0),152,'7acecf',2.119,'POINT')
    lamp('树影间的天光',(1.34,1.872,19.82),(4.61,10.14,13.715),1059,'70aed2',1.491,'SPOT',67,.924)
extend('shafts')
def woodland_air():
    group('10 · Air | 光与薄雾/02 · Haze | 林间散射')
    m=bpy.data.materials.new('薄雾 · 冷杉');m.use_nodes=True
    t=m.node_tree;t.nodes.clear();o=node(t,'ShaderNodeOutputMaterial',239,0)
    v=node(t,'ShaderNodeVolumeScatter',-24,0)
    P(v,'Density',.00612);P(v,'Anisotropy',.46);P(v,'Color',col('b4e8e4'));t.links.new(v.outputs[0],o.inputs[1])
    glimmers(t,v,o)
    air=ball('透过空气的阳光',(0,3.82,12.54),(14.43,10.161,13.37),m,N=48)
    air.display_type='WIRE';air.hide_select=True
    scene.cycles.volume_bounces=1
def sparkle():
    t=bpy.data.node_groups.new('林间光晕 · 局部柔光','CompositorNodeTree')
    scene.compositing_node_group=t
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    out=node(t,'NodeGroupOutput',417,120)
    img=node(t,'CompositorNodeRLayers',-380,120)
    g=node(t,'CompositorNodeGlare',-54,120)
    P(g,'Type','Bloom');P(g,'Quality','High');P(g,'Threshold',1.309);P(g,'Smoothness',.226)
    P(g,'Size',.469);P(g,'Strength',.42);P(g,'Saturation',1.056)
    t.links.new(img.outputs[0],g.inputs[0]);t.links.new(g.outputs[0],out.inputs[0])
studio_back=seamless()
lumiere()
leaf_light()
woodland_air()
sparkle()
