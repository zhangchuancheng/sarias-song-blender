"""One shared ceramic, inspection in instrument space and assembled checks."""
from pathlib import Path
import bpy,os,sys,math,time,bmesh
import numpy as np
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
from math import radians,cos,sin
from collections import Counter
stage_dir=Path(os.environ.get('SARIA_TEMP',str(Path(__file__).parent)))/'glaze01'
stage_dir.mkdir(parents=True,exist_ok=True)
method,label=args[1:3]
assert label.isalnum()
views=sorted(bpy.data.scenes,key=lambda s:s.name)
scene=views[0]
bpy.context.window.scene=scene
bpy.context.view_layer.update()
ceramic=scene.objects['妖精陶笛 · 一体成形的吹嘴与陶腔']
face=scene.objects['萨莉亚 · 面型与手绘肤色']
clay=ceramic.data.materials[0]
cer_matrix=ceramic.matrix_world.copy()
angle=radians(144)
X=V((1,0,0))
ax=V((0,-cos(angle),sin(angle)))
up=X.cross(ax)
root=V((.242,0,.014))
if method=='inspect':
    print('Modifiers',[(m.name,m.type) for m in ceramic.modifiers])
    print('Attr',[(m.name,m.data_type,m.domain) for m in ceramic.data.attributes])
    print('Slots',[(m.name,tuple(m.diffuse_color)) for m in ceramic.data.materials])
    print('Shader',[(n.name,n.type) for n in clay.node_tree.nodes])
    print('Smoothing',Counter((p.material_index,p.use_smooth) for p in ceramic.data.polygons))
    print('Custom normals',ceramic.data.has_custom_normals,'sharp',sum(e.use_edge_sharp for e in ceramic.data.edges))
    print('Studio lights',[l.name for l in bpy.context.preferences.studio_lights if l.type=='STUDIO'])
    for n in clay.node_tree.nodes:
        print(n.type,[(p.name,str(p.default_value)[:35]) for p in n.inputs if p.name in ('Scale','Detail','Roughness','Distance','Strength','Coat Weight','Coat Roughness','Specular IOR Level','Weight')])
    def print_topology():
        v=ceramic.data.vertices
        centers=Counter()
        for p in v:
            q=p.co-root
            if q.dot(ax)>.55:centers[round(q.dot(ax),4)]+=1
        print('Control rows',centers.most_common(20))
        # Section the exterior in instrument space. This also works on the
        # older, coarsely sampled neck without relying on a specific ring.
        indices={i for face_poly in ceramic.data.polygons if face_poly.material_index==0
                 for i in face_poly.vertices}
        coords=np.asarray([v[i].co for i in indices])-np.asarray(root)
        distance=coords@np.asarray(ax)
        for lo in np.arange(.59,1.37,.06):
            band=coords[(distance>=lo)&(distance<lo+.06)]
            if not len(band):continue
            print('Neck section',round(lo,2),len(band),'vertices. Span and height in mm',
                  np.round(10*np.array([np.ptp(band[:,0]),np.ptp(band@np.asarray(up))]),4))
    print_topology()
if method=='inventory':
    import hashlib,json
    def digest(elements,attr,k,dtype):
        b=np.empty(len(elements)*k,dtype=dtype)
        elements.foreach_get(attr,b)
        return hashlib.sha256(b.tobytes()).hexdigest()
    def stamp(o):
        values=[o.type,o.parent.name if o.parent else '',np.asarray(o.matrix_basis).reshape(-1).tolist()]
        if o.type=='MESH':
            data=o.data
            values.extend([list(s.name if s else '' for s in data.materials),
                digest(data.vertices,'co',3,np.float32),digest(data.loops,'vertex_index',1,np.int32)])
            if o==face:
                values.append([digest(attr.data,'color',4,np.float32) for attr in data.color_attributes])
        if o.type=='CAMERA':
            values.extend([o.data.lens,o.data.clip_start,o.data.clip_end])
        return values
    snapshot={o.name:stamp(o) for o in bpy.data.objects}
    dst=stage_dir/'original_objects.json'
    if label=='Before':
        dst.write_text(json.dumps(snapshot,ensure_ascii=False),encoding='utf8')
        print('Objects recorded',len(snapshot))
    else:
        original=json.loads(dst.read_text(encoding='utf8'))
        diff=[k for k,v in snapshot.items() if original.get(k)!=v]
        missing=original.keys()-snapshot.keys()
        print('Objects',len(snapshot),'Unchanged objects',len(snapshot)-len(diff),'Removed',sorted(missing),'Changed',diff)
        assert not missing and diff==[ceramic.name]
        assert original[ceramic.name][:4]==snapshot[ceramic.name][:4]
if method in ('apply','save'):
    extend('porcelain')
    import_form(ceramic,stage_dir,label)
    tune_honey_glaze(clay)
    bpy.context.view_layer.update()
if method in ('apply','save','audit'):
    extend('sealcheck')
    check_mouth(face,ceramic)
if method=='save':
    dst=stage_dir/(label+'.blend')
    assert not dst.exists()
    assert all(q.render.engine=='CYCLES' for q in views)
    bpy.context.window.scene=scene
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.view_layer.update()
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
    print('Saved',dst,dst.stat().st_size)
def view(name):
    scene=views[0]
    layer=scene.view_layers[0]
    for c in layer.layer_collection.children:
        if c.name[:2] not in ('02','12'):c.exclude=True
    layer.update()
    target,east,azimuth,span,ratio={
        'clay':((-.159,0,.118),(.205,-1.,1.011),0.,4.08,.591),
        'back':((-.155,.261,.213),(-.176,.46,1.),0.,4.1,.612),
        'tail':((-1.415,-.02,-.02),(.057,-1.,.312),0.,1.234,.73),
        'join':((.25,.57,.415),(.29,-.42,1.23),0.,1.308,.60),
        'beak':((.276,.923,.601),(-.959,-.517,1.225),0.,.835,.69),
        'neck':((.214,.67,.51),(-.30,-.49,.976),0.,1.84,.69),
        'stem':((.205,.68,.476),(1.,-.111,.457),0.,1.785,.727),
        'angle':((.172,.76,.521),(-1.,-.415,.792),0.,1.637,.708),
        'tip':((.2,.96,.674),(-.791,.441,.871),0.,1.082,.684),
        'under':((-.02,.36,.05),(.433,.94,-.581),0.,3.795,.659),
        'outline':((.23,.684,.52),(-1.,.009,.004),0.,1.502,.688),
    }[name]
    oldcam=views[1].camera
    cam=oldcam.copy()
    cam.data=oldcam.data.copy()
    scene.collection.objects.link(cam)
    scene.camera=cam
    ctr=cer_matrix@V(target)
    loc=ctr+(cer_matrix.to_3x3()@V(east)).normalized()*11.6
    cam.matrix_world=M.Translation(loc)@(ctr-loc).to_track_quat('-Z','Y').to_matrix().to_4x4()
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.clip_start=.01
    cam.data.dof.use_dof=False
    cam.data.lens=cam.data.sensor_width*11.6/(span*.97)
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.use_compositing=False
    scene.render.film_transparent=False
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.display.render_aa='16'
    sh=scene.display.shading
    sh.light='STUDIO';sh.color_type='VERTEX'
    sh.studio_light='paint.sl'
    if method=='rim':
        sh.studio_light='rim.sl'
        sh.color_type='SINGLE'
        sh.single_color=(.14,.145,.155)
    sh.show_cavity=True;sh.cavity_type='BOTH'
    sh.cavity_ridge_factor=.25;sh.cavity_valley_factor=.4
    sh.curvature_ridge_factor=.28;sh.curvature_valley_factor=.4
    sh.show_specular_highlight=True;sh.show_shadows=False;sh.show_object_outline=False
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    scene.render.resolution_percentage=100
    scene.render.resolution_x=1072;scene.render.resolution_y=round(1072*ratio)
    scene.render.filepath=str(stage_dir/(label+'_'+name+'.png'))
    print('View',name,flush=True)
    assert 'FINISHED' in bpy.ops.render.render(scene=scene.name,write_still=True)
for name in args[3:]:view(name)
