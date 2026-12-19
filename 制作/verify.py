from pathlib import Path
import bpy,sys
args=sys.argv[sys.argv.index('--')+1:]
def extend(n):
    p=Path(__file__).with_name(n+'.py')
    exec(compile(p.read_text(encoding='utf8'),str(p),'exec'),globals())
if args and args[0]=='clay':
    extend('glazestudy')
elif args and args[0]=='mouth':
    extend('mouthstudy')
elif args and args[0]=='assembly':
    extend('joincheck')
elif args and args[0]=='bark':
    extend('barkproof')
elif args and args[0]=='lips':
    extend('lipcheck')
elif args and args[0]=='framing':
    extend('projection')
else:
    extend('proof')
