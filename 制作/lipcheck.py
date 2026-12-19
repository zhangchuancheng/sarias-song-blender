"""Clearance checks use finished, bevelled geometry. Units in the report are mm."""
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def topo(o):
    q=o.evaluated_get(dg)
    verts=[q.matrix_world@v.co for v in q.data.vertices]
    return verts,BVHTree.FromPolygons(verts,[list(f.vertices) for f in q.data.polygons])
def signedsurface(pt,tree):
    q,n,k,d=tree.find_nearest(pt)
    return d*10*(-1 if (pt-q).dot(n)<0 else 1)
obj=bpy.data.objects
cer=obj['妖精陶笛 · 一体成形的吹嘴与陶腔']
verts,bvh=topo(cer)
for q in bpy.context.scene.objects:
    if q.type!='MESH' or not q.name.startswith(('左手 · ','右手 · ','上唇','下唇','唇隙','萨莉亚 · 面型','护腕 · 植鞣革')): continue
    if '指甲' in q.name:continue
    a,c=topo(q)
    dist=np.array([signedsurface(v,bvh) for v in a])
    print(q.name,'distance to ocarina (mm) %.4f'%dist.min(),'overlap',len(c.overlap(bvh)), 'relative min',tuple(round(x,4) for x in cer.matrix_world.inverted()@a[dist.argmin()]))
    if q.name.startswith(('上唇','下唇','唇隙','萨莉亚 · 面型')):
        d=np.array([signedsurface(v,c) for v in verts if c.find_nearest(v,.065)[0] is not None])
        print('    mouthpiece to',q.name,'%.4f'%d.min())
