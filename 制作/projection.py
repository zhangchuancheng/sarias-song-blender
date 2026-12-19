"""Find the source of tangents along the silhouette and calculate circle of confusion."""
from bpy_extras.object_utils import world_to_camera_view as ndc
from mathutils import Vector as V
import math
for i,q in enumerate(sorted(bpy.data.scenes,key=lambda v:v.name)):
    if i not in (1,3):continue
    bpy.context.window.scene=q
    bpy.context.view_layer.update()
    cam=q.camera
    w=1410;h=w*9/16
    print(q.name)
    for name,n in [('林间微尘 · 随风而至',35),('林间 · 散景亮点',40)]:
        obj=q.objects[name]
        d=obj.data.vertices
        for id in range(len(d)//n):
            p=obj.matrix_world@(sum([v.co for v in d[id*n:(id+1)*n]],V((0,0,0)))/n)
            pos=ndc(q,cam,p)
            x,y=pos.x*w,(1-pos.y)*h
            if i==3 and (math.dist((x,y),(734,67))<36 or math.dist((x,y),(858,241))<14 or math.dist((x,y),(627,116))<13):
                print('Mote',name,id,tuple(round(v,3) for v in p),round(x),round(y))
    dof=cam.data.dof
    def bokeh(z):
        f=cam.data.lens*.001
        return round(3840*f**2*abs(dof.focus_distance-z)/((dof.focus_distance-f)*z*.036*dof.aperture_fstop),2)
    print('Camera lens',cam.data.lens,'fstop',dof.aperture_fstop,'focus',dof.focus_distance)
    for name in ('蓝宝石虹膜 · 右','蓝宝石虹膜 · 左','主刘海 · 弦月','妖精陶笛 · 一体成形的吹嘴与陶腔','右手 · 食指','左手 · 中指','左手 · 无名指','木牌 · 吊环','靴底','靴底.001','萤玉','浮雕 · 玉盘'):
        obj=q.objects[name]
        inv=cam.matrix_world.inverted()@obj.matrix_world
        ds=[-(inv@v.co).z for v in obj.data.vertices[:][::6]]
        avg=sum(ds)/len(ds)
        print(name,tuple(round(t,3) for t in (min(ds),avg,max(ds))),bokeh(avg),'px',max(bokeh(min(ds)),bokeh(max(ds))))
