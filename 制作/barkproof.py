"""Check the actual meshes read back from disk, including oblique branch joins."""
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=bpy.context.scene
def index(objects,filtered=False):
    a,b=[],[]
    for obj in objects:
        k=len(a)
        a.extend(obj.matrix_world@v.co for v in obj.data.vertices)
        b.extend(tuple(k+i for i in f.vertices) for f in obj.data.polygons if not filtered or obj.data.materials[f.material_index].name.startswith('藤间'))
    assert len(b)
    return BVHTree.FromPolygons(a,b)
wood=index([o for o in s.objects if o.type=='MESH' and o.name.startswith(('左古树','右古树','古树 · 横柯','盘根','细根','细杈','缠墙的根','蜜色层孔菌','菌托','菌纹'))])
trunks=[index([s.objects[tree]]) for tree in ['左古树 · 守望','右古树 · 归巢']]
rejected=[]
for name in ['攀援 · 青藤','附生兰 · 树上花园']:
    leaf_set=index([s.objects[name]],True)
    hits=wood.overlap(leaf_set)
    print('Wood vs. '+name,len(hits),'intersections',len(set(v for u,v in hits)),'affected faces')
    if hits:rejected.append(name)
roots=[o for o in s.objects if o.name.startswith('盘根') and '沟槽' not in o.name]
count=0
for o in roots:
    cap=next(f for f in o.data.polygons if 0 in f.vertices and len(f.vertices)>10)
    ring=[o.matrix_world@o.data.vertices[i].co for i in cap.vertices]
    idx=trunks[int(ring[0].x>0)]
    exposed=0
    for p in ring:
        hit,normal,_,d=idx.find_nearest(p)
        if normal.dot(p-hit)>=0:exposed+=1
    if exposed:
        print('Uncovered collar',o.name,exposed,'/',len(ring))
        rejected.append(o.name)
    else:count+=1
print('Root end caps enclosed',count,'/',len(roots))
assert len(roots)==22
dg=bpy.context.evaluated_depsgraph_get()
cliff=[s.objects['切面 · 板岩与碎石'].evaluated_get(dg)]
if s.objects.get('断面 · 岩生藓'):cliff.append(s.objects['断面 · 岩生藓'])
tendrils=s.objects.get('断面 · 垂挂的藤蔓')
if tendrils is not None:
    hits=index(cliff).overlap(index([tendrils],True))
    print('Rock vs. cliff vine foliage',len(hits),'intersections')
    if hits:rejected.append(tendrils.name)
masonry=index([obj.evaluated_get(dg) for obj in next(k for k in s.collection.children if k.name.startswith('05 · Temple')).all_objects if obj.type=='MESH' and not obj.name.startswith(('石缝 · 钟形藤','常春藤 · 绕柱与过梁'))])
for obj in ('石缝 · 钟形藤','常春藤 · 绕柱与过梁'):
    hits=masonry.overlap(index([s.objects[obj]],True))
    print('Masonry vs.',obj,len(hits),'intersections')
    if hits:rejected.append(obj)
rim=index([s.objects['林间草甸 · 起伏'],s.objects['林下土层']])
moss=s.objects['草甸边缘 · 小丘']
hits=rim.overlap(index([moss]))
pillows={moss.data.polygons[i].vertices[0]//45 for _,i in hits}
total=len(moss.data.vertices)//45
print('Edge moss touching terrain',len(pillows),'/',total)
for i in sorted(set(range(total))-pillows):
    v=moss.data.vertices[45*i:45*(i+1)]
    p=sum((q.co for q in v),Vector())/45
    d=min(rim.find_nearest(q.co)[3] for q in v)
    print('Check cushion',i,tuple(round(f,2) for f in p),'gap (mm)',round(10*d,3))
if 'baseline' not in args:
    assert not rejected,rejected
    assert len(pillows)==total
