"""Check evaluated surfaces, in world coordinates. A welded mesh is not required.
Record disconnected islands and distances of the smaller ones to the assembly.
The stand, flying insects and airborne pollen are independent parts by design.
"""
import bpy,sys,time,math,collections
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
scene=bpy.context.scene
def parts(c):
    return set(q for q in c.all_objects if q.type=='MESH')
def lookup(prefix):return next(c for c in scene.collection.children if c.name.startswith(prefix))
def objgroup(q):return q.users_collection[0].name
groups=[parts(lookup('%02d'%i)) for i in range(1,15)]
for n in ('蓝眸 · 凝神','合眼 · 听歌'):
    bpy.data.collections[n].hide_viewport=False
    def reveal(l):
        if l.name==n:l.exclude=False
        for k in l.children:reveal(k)
    reveal(scene.view_layers[0].layer_collection)
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
def load(o):
    q=o.evaluated_get(deps)
    d=q.data
    if not hasattr(d,'vertices') or not d.vertices:return None
    pts=[q.matrix_world@v.co for v in d.vertices]
    a=np.array(pts)
    bvh=BVHTree.FromPolygons(pts,[list(f.vertices) for f in d.polygons])
    return a.min(0),a.max(0),bvh,pts
def inspect(objects,label,limit=70):
    obs=sorted(objects,key=lambda o:o.name)
    data=[load(o) for o in obs]
    assert all(d is not None for d in data)
    lo,hi=[np.array([d[j] for d in data]) for j in (0,1)]
    tree=[d[2] for d in data];v=[d[3] for d in data]
    parent=list(range(len(obs)))
    adj=collections.defaultdict(set)
    def find(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    def join(i,j):parent[find(i)]=find(j)
    def box(i):return np.maximum(np.maximum(lo[i]-hi,lo-hi[i]),0).max(1)
    print('Inspecting',len(obs),label,flush=True)
    for i,o in enumerate(obs):
        for j in np.nonzero(box(i)[:i]<.0001)[0]:
            if tree[i].overlap(tree[j]):
                join(i,j);adj[i].add(j);adj[j].add(i)
    clusters=collections.defaultdict(list)
    for i in range(len(obs)):clusters[find(i)].append(i)
    print('Contact groups',len(clusters),'largest',sorted([len(q) for q in clusters.values()],reverse=True)[:8])
    def dist(i,j):
        if j in adj[i]:return 0
        if len(v[j])<len(v[i]):i,j=j,i
        return min(tree[j].find_nearest(p)[3] for p in v[i][::max(1,len(v[i])//2000)])
    a=sorted(clusters.values(),key=lambda g:-len(g))
    for cluster in a[1:limit]:
        near=1000.;pair=None
        for i in cluster:
            ds=box(i)
            for j in np.argsort(ds):
                if ds[j]>=near:break
                if find(i)==find(j):continue
                gap=dist(i,j)
                if gap<near:near=gap;pair=(i,j)
        i,j=pair
        print('Island',len(cluster),'gap %.3fmm'%(near*10),obs[i].name,'to',obs[j].name,'|', ' '.join(obs[f].name for f in cluster if f!=i)[:71],flush=True)
    if label=='performer':
        k=obs.index(bpy.data.objects['妖精陶笛 · 一体成形的吹嘴与陶腔'])
        contact={obs[j].name for j in adj[k]}
        fingers={s+' · '+d for s in ('左手','右手') for d in ('拇指','食指','中指','无名指','小指')}
        assert fingers-contact=={'右手 · 中指','左手 · 无名指'},contact
        assert not any('缝边' in name or '掌骨' in name for name in contact),contact
        face=scene.objects['萨莉亚 · 面型与手绘肤色']
        if '口型' in face:
            assert face.name in contact,contact
            extend('sealcheck')
            check_mouth(face,obs[k])
        else:
            assert len([s for s in contact if s.startswith(('上唇','下唇'))])==4,contact
        print('Confirmed: 8 fingers on the ceramic, 2 raised, 4 lip quadrants in contact.')
        for i,o in enumerate(obs):
            if '一体成形' in o.name or o.name in ('萨莉亚 · 面型与手绘肤色','灯笼短裤','罗纹袖身','罗纹袖身.001','靴筒与栗色皮鞋头','靴筒与栗色皮鞋头.001','左手 · 连指底与掌骨','右手 · 连指底与掌骨'):
                print('TOUCH',o.name,','.join(obs[j].name for j in adj[i])[:400])
    if label=='butterflies':
        for i,o in enumerate(obs):
            if o.name.startswith('晨露'):
                j=obs.index(bpy.data.objects['森地 · 落叶'])
                print('DEW',o.name,round(dist(i,j)*10,4))
                assert j in adj[i],o.name
        for i,o in enumerate(obs):
            if o.parent and o.parent.name.startswith('落在树桩') and o.name.startswith('细足'):
                j=obs.index(bpy.data.objects['森地 · 落叶'])
                print('FOOT',o.name,round(dist(i,j)*10,4))
                assert j in adj[i],o.name
    if label=='performer':
        selected=['靴筒与栗色皮鞋头','靴筒与栗色皮鞋头.001','灯笼短裤','灯笼短裤.001','靴底','靴底.001']
        for name in selected:
            i=obs.index(bpy.data.objects[name])
            candidates=[j for j in np.argsort(box(i)) if obs[j] in groups[2] and ('年轮' in obs[j].name or '树桩' in obs[j].name or '树结' in obs[j].name)]
            seat_distance=min([(round(10*dist(i,j),4),obs[j].name) for j in candidates],default=None)
            print('SEAT',name,seat_distance)
            assert seat_distance is not None and (seat_distance[0]==0)==name.startswith('灯笼短裤')
targets=args[1:]
if 'performer' in targets:inspect(groups[0]|groups[1]|{o for o in groups[2] if o.name.startswith(('年轮','树桩','树结','锯面','树洞','树瘤'))},'performer',160)
if 'masonry' in targets:inspect(groups[4],'masonry',165)
if 'butterflies' in targets:inspect(groups[7],'butterflies',40)
if 'stand' in targets:inspect(groups[8],'stand',60)
if 'garden' in targets:
    chosen={o for o in scene.objects if o.type=='MESH' and o.name.startswith(('林间草甸 · 起伏','菌托','蜂蜜层孔菌','蜜色层孔菌','菌纹','伞裙','菌柄 · 雨后','菌盖内壁','焦糖色伞盖','朱红斑伞','菌褶与斑点','小枯枝','树桩 · 叠片','树桩 · 连续','左古树','右古树','腕根','盘根','细根','先民石板','林坡 · 风化的山石','绒面防滑底','林下土层','胡桃木 · 回转车制'))}
    inspect(chosen,'garden',60)
if 'grove' in targets:
    wood={o for o in groups[3] if o.name.startswith(('左古树','右古树','古树 · 横柯','盘根','细根','细杈','缠墙的根')) and '沟槽' not in o.name}
    wood.update(o for o in scene.objects if o.name.startswith(('林间草甸 · 起伏','林下土层')))
    inspect(wood,'grove',40)
