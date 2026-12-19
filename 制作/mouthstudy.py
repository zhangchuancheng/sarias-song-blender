"""Edit the linked head once. Temporary inspection views use solid studio shading."""
import os, math, bpy, sys, bmesh
import numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
from math import pi,sin,cos,tau,sqrt,exp,radians,atan2
from pathlib import Path
scratch=Path(os.environ.get('SARIA_TEMP',str(Path(__file__).parent)))/'lips03'
scratch.mkdir(parents=True,exist_ok=True)
views=sorted(bpy.data.scenes,key=lambda s:s.name)
scene=views[0]
bpy.context.window.scene=scene
bpy.context.view_layer.update()
head=scene.objects['脸与头发']
face=scene.objects['萨莉亚 · 面型与手绘肤色']
fluteBody=scene.objects['妖精陶笛 · 一体成形的吹嘴与陶腔']
method,label=args[1:3]
assert label.isalnum()
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
a=radians(144)
ax=V((0,-cos(a),sin(a)))
up=X.cross(ax)
end=V((.194,0,.014))+ax*1.299
rel=face.matrix_world.inverted()@fluteBody.matrix_world
p0=rel@end;u=rel.to_3x3()@X;v=rel.to_3x3()@up;w=rel.to_3x3()@ax
print('Lip coordinates',p0,u,v,w, 'face matrix',face.matrix_basis,flush=True)
if method=='inspect':
    print('Head',len(face.data.vertices),len(face.data.polygons),'attributes',[(c.name,c.domain,c.data_type) for c in face.data.attributes],[(m.type,m.name) for m in face.modifiers])
    print('Head collection',face.users_collection[0].name,'color',face.data.color_attributes.active_color.name)
    print('Ceramic',fluteBody.matrix_basis)
    for j in range(len(face.data.vertices)//256):
        z=face.data.vertices[256*j].co.z
        if -2.21<=z<=-1.39:print('row',j,'front',tuple(round(m,4) for m in face.data.vertices[256*j].co),'x12',round(face.data.vertices[256*j+12].co.x,4))
    for c in [o for o in views[0].objects if o.name.startswith(('下唇','上唇','唇隙'))]:
        print('Part',c.name,c.parent.name,len(c.data.vertices),c.users)
if method in ('new','save'):
    extend('embouchure')
    fit_mouth(face,fluteBody)
    oldnames={'下唇 · 绯红','上唇 · 蔷薇','唇隙'}
    old_lips=[o for o in scene.objects if o.parent==head and o.name.split('.')[0] in oldnames]
    assert len(old_lips)==6
    for obj in old_lips:
        data=obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
        if not data.users:bpy.data.meshes.remove(data)
    bpy.context.view_layer.update()
if method in ('new','save','check'):
    extend('sealcheck')
    check_mouth(face,fluteBody,method!='new')
if method=='save':
    path=scratch/(label+'.blend')
    assert not path.exists()
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    saved=bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
    assert 'FINISHED' in saved
    print('Save',path,path.stat().st_size)
# Each shot is taken in an isolated, disposable session after any save.
# No changes to the delivery cameras, Cycles or output paths are persisted.
originals={q.name:q.camera for q in views}
def solid(name):
    global scene
    closed=name in ('closed','front','music','lower','left','profile','listen')
    scene=views[0 if closed else 1]
    bpy.context.window.scene=scene
    layer=scene.view_layers[0]
    for c in layer.layer_collection.children:
        key=c.name[:2]
        if key not in ('01','02','12'):c.exclude=True
    layer.update()
    H=face.matrix_world
    a0=H@p0
    cam0=originals[scene.name]
    cam=cam0.copy();cam.data=cam0.data.copy()
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.type='PERSP'
    cam.data.sensor_width=36
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.clip_start=.015;cam.data.clip_end=500.
    cam.data.dof.use_dof=False
    dx,ay,z,offset,span,width,height={
        'front':(0,-1,.018,.017,1.175,930,520),
        'left':(-.929,-1,.089,.016,1.353,930,544),
        'side':(.952,-1,.084,.043,1.353,930,544),
        'profile':(-2.65,-1,.072,.026,1.827,980,648),
        'lower':(.17,-1,-.383,.038,1.55,920,580),
        'high':(-.073,-1,.48,.021,1.346,920,580),
        'near':(0,-1,0,.009,1.102,910,454),
        'match':(0,-1,0,.060,1.82,1064,536),
        'slope':(-1.722,-1,.098,.075,1.89,936,528),
        'level':(.181,-1,.091,.10,1.877,1080,560),
        'normal':(0,-1,0,.164,2.226,1036,602),
        'grip':(.685,-1,.089,-.05,4.5,1220,820),
        'face':(-.176,-1,.197,1.33,7.56,1320,1080),
        'listen':(.395,-1,.127,1.065,8.675,1180,1210),
        'gaze':(-.17,-1,.141,1.15,8.39,1180,1210),
        'playing':(-.417,-1,.092,.101,2.23,1000,548),
        'closed':(.518,-1,.093,1.209,7.51,1200,985),
        'music':(-.058,-1,.14,.036,5.998,1340,886),
        'three':(-.67,-1,.167,.415,4.199,1100,740),
        'mouth':(-.439,-1,.143,.063,1.392,1080,586),
    }[name]
    centre=a0+(H.to_3x3()@Z)*offset
    if name in ('near','normal','match'):
        location=cam0.matrix_world.translation
        rot=(centre-location).to_track_quat('-Z','Y')
    else:
        location=centre+H.to_3x3()@V((dx,ay,z)).normalized()*(12.7 if span<3 else 23.776)
        rot=(centre-location).to_track_quat('-Z','Y')
    cam.matrix_world=M.Translation(location)@rot.to_matrix().to_4x4()
    cam.data.lens=36*(centre-location).length/span
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.use_compositing=False
    scene.render.use_border=False
    scene.render.film_transparent=False
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.display.render_aa='16'
    sh=scene.display.shading
    sh.light='STUDIO';sh.color_type='VERTEX'
    sh.studio_light='paint.sl';sh.show_cavity=True;sh.cavity_type='BOTH'
    sh.cavity_ridge_factor=.24;sh.cavity_valley_factor=.45
    sh.curvature_ridge_factor=.23;sh.curvature_valley_factor=.46
    sh.background_type='VIEWPORT';sh.background_color=(.067,.123,.136)
    sh.show_specular_highlight=True;sh.show_shadows=False;sh.show_object_outline=False
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    scene.render.resolution_percentage=100
    scene.render.resolution_x=width;scene.render.resolution_y=height
    dst=scratch/(label+'_'+name+'.png')
    scene.render.filepath=str(dst)
    print('Solid viewport',name,dst,flush=True)
    res=bpy.ops.render.render(scene=scene.name,write_still=True)
    assert 'FINISHED' in res
for name in args[3:]:solid(name)
