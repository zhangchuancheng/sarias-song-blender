from pathlib import Path
def extend(filename):
    p=Path(__file__).parent/(filename+'.py')
    exec(compile(p.read_text(encoding='utf8'),str(p),'exec'),globals())
extend("core")
extend("stage")
device()
mode=args[0];label=args[1];width=int(args[2]);samples=int(args[3])
if mode=='test':
    group("草模")
    ball("质感",(0,0,5),3,mat("釉彩","b9d842",coat=.35))
    booth()
    draw(camera("试光",(0,-16,7),(0,0,5),65),TMP/(label+".png"),width,width,samples)
else:
    extend('saria')
    if mode=='fit':extend('fitcheck')
    elif mode in ('music','gloves'):
        booth()
        for o in scene.objects:
            if o.type=='MESH' and not (o.parent==instrument or (mode=='gloves' and o.users_collection[0].name.startswith('03 · Hands'))):o.hide_render=True
        for v in args[4:]:
            loc={'front':(-1.,-10.,2.81),'vent':(1.6,11.,-.17),'low':(2.673,-5.551,-9.51),'top':(.0,-.13,11.13),'right':(8.1,-6.31,5.1),'left':(-8.63,-5.615,4.382)}[v]
            loc=flute@V(loc);target=flute@V((-.116,0,0))
            draw(camera(v,loc,target,87.93 if mode=='music' else 76.34),TMP/(label+v+'.png'),width,round(width*.731),samples)
    elif mode=='head' or mode=='girl':
        booth()
        for view in args[4:]:
            loc,tar,lens={
                'front':((0,-33,7.46),(0,-.6,7.80),156),
                'left':((-14,-24,9.2),(0,-.5,7.46),113),
                'side':((27,-8,8.2),(0,-1.2,7.43),118),
                'back':((4,29,8),(0,0,7.6),126),
                'part':((9,-13,19.6),(0,-.3,8.7),77),
                'nape':((-13,19,7.7),(0,.6,7.5),98),
                'crown':((1.16,-1.78,25.6),(0,0,7.9),76),
                'angles':((-15,-26,13.91),(0,-.62,7.7),126),
                'heel':((-16,-1.9,.14),(0,-2.7,-1.16),86),
                'full':((1,-39,9.4),(0,-.8,3.3),77),
                'face':((-3.8,-23,7.94),(0,-2.4,6.78),109),
                'top':((0,-12,24),(0,-1,6),53),
                'upper':((-3,-33,9),(0,-.9,5.793),100),
                'other':((11,-28,9),(0,-1,6.39),92),
                'seat':((23,-27,9),(0,-.9,2.5),64),
                'hand':((1.7,-14,6.97),(-.377,-3.4,4.653),80),
                'backhand':((-11,-9,4.76),(-.578,-3.229,4.857),82),
                'chin':((1,-13,1.889),(-.216,-3.241,4.81),67),
                'hold':((-.271,-16.228,5.507),(-.236,-3.298,4.955),91),
                'palm':((10,-11,9.1),(-.31,-3.4,4.96),77),
                'piper':((-9,-14,8.85),(-.43,-3.1,4.689),88),
                'dress':((5,-18,6.1),(0,-1.55,3.11),82),
                'rearcloth':((13,9,5.5),(0,-.76,2.7),78),
                'boots':((-5,-19,1.0),(0,-3.7,-.944),81),
                'cheek':((-22,-13,6.45),(0,-1,7.01),97),
            }[view]
            draw(camera(view,loc,tar,lens),TMP/(label+view+".png"),width,width,samples)
    else:
        extend('forest')
        extend('atelier')
