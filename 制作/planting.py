"""Move a root to the nearest free pocket of earth.
Obstacles include the individual stone profiles, carved roots and the caps
of previously planted fungi. Searches leave the vegetation seed unchanged.
"""
from mathutils.bvhtree import BVHTree
def terrain_index():
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    def bvh(obs):
        pts,faces=[],[]
        for o in obs:
            q=o.evaluated_get(dg)
            i=len(pts);d=q.data
            pts.extend(q.matrix_world@v.co for v in d.vertices)
            faces.extend([tuple(i+j for j in poly.vertices) for poly in d.polygons])
        return BVHTree.FromPolygons(pts,faces)
    obstacle=('林坡 · 风化','岩顶柔藓','盘根','细根','腕根','树瘤','树桩 · 叠片','先民石板',
        '朱红斑伞','焦糖色伞盖','菌柄 · 雨后','蜜色层孔菌','菌托','方柱 · 石鼓','阶缘','石阶 · ','左古树','右古树','切面 · 板岩','石龛 · ','石碑 · 绿片岩','残墙','石台基','背墙','缠墙的根')
    return bvh([bpy.data.objects['林间草甸 · 起伏']]),bvh([o for o in scene.objects if o.type=='MESH' and o.name.startswith(obstacle)])
earth_idx,rock_idx=terrain_index()
present_caps=[];present_blossoms={}
seating_stats={}
def rooted(x,y,d=.0):
    q,_,_,_=earth_idx.ray_cast(V((x,y,15)),-Z,26.)
    if q is None:return flatpoint(x,y,d)
    return q+Z*d
def nudge(start,kind,probes,heads=(),embed=.045):
    stat=seating_stats.setdefault(kind,[0,0,0.])
    stat[0]+=1
    seed=start.x*14.297+start.y*7.465
    # Probe radii are physical contact radii, not camera-facing rectangles.
    for j in range(376):
        distance=sqrt(j)*.168 if j else 0.
        u=j*2.39996323+seed
        x=start.x+cos(u)*distance;y=start.y+sin(u)*distance
        if x*x+y*y>16.94**2 or (y<-6.3 and abs(x)<1.88 and abs(x)<abs(start.x)-.52):continue
        q=rooted(x,y,-embed)
        if (q.xy-V((0,-.92))).length<4.91:continue
        # Discard pockets lying directly under the rock mass, even if the
        # starting point is fully enclosed and its nearest triangle is distant.
        if rock_idx.ray_cast(q-Z*.013,Z,3.729)[0] is not None:continue
        ok=True
        for step,r in probes:
            w=q+step
            if rock_idx.find_nearest(w,r)[0] is not None:
                ok=False;break
            if step.z>.085 and w.z<ground(w.x,w.y)+.016:
                ok=False;break
            for cap,rad0 in present_caps:
                if abs(cap.x-w.x)>rad0+r or abs(cap.y-w.y)>rad0+r:continue
                d=cap-w
                d.z*=1.351
                if d.length_squared<(rad0+r)**2:
                    ok=False;break
            if not ok:break
        if not ok:continue
        for offset,r in heads:
            v=q+offset
            distances=[(v-p).length_squared-(r+s)**2 for k in range(floor(v.x)-1,floor(v.x)+2)
                    for l in range(floor(v.y)-1,floor(v.y)+2) for p,s in present_blossoms.get((k,l),[])]
            if min(distances,default=1.)<0:ok=False;break
        if ok:break
    else:raise RuntimeError('No position for '+kind+' '+str(start))
    if j:
        stat[1]+=1
        stat[2]=max(distance,stat[2])
    for offset,r in heads:
        v=q+offset
        present_blossoms.setdefault((floor(v.x),floor(v.y)),[]).append((v,r))
    return q
def plant_bell(p,off,h):
    extent=Z*h+off*h*.251
    samples=[(V((0,0,.065)),.052),(Z*.536*h,.09),(extent,.075)]
    blooms=[]
    for j in range(4):
        tip=extent-Z*(.276*j)+off*(.088*(3-j)+.338)+V((.134*(-1)**j,0,-.111))
        samples.extend([(tip,.134),(tip-Z*.312,.242)])
        blooms.append((tip-Z*.222,.179))
    return nudge(p,'campanula',samples,blooms,.078)
def plant_fungus(p,att,h,r):
    cap=att@(Z*(h*.698+.229*r))
    p=nudge(p,'mushroom',[(Z*.075,r*.229),(att@(Z*h*.356),r*.253),(cap,r*.945)],embed=.022)
    present_caps.append((p+cap,r+.039))
    return tr(p)@att
def plant_blossom(q,t,e,sz):
    m=t-q;d=e-q
    root=nudge(q,'blossom',[(Z*.058,.047),(m,.076),(d,sz+.029)],[(d,sz*.845)],.052)
    return root,root+m,root+d
