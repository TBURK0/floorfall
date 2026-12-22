import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
old=json.loads((p/'clean_reimport.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
for role,v in old['roles'].items():
 f=p.parent/'candidate_r4_art'/v['file']
 assert hashlib.sha256(f.read_bytes()).hexdigest()==v['sha256']
 bpy.ops.import_scene.fbx(filepath=str(f))
s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
def hit(start,direction,length):
 ok,loc,_,_,o,_=s.ray_cast(d,Vector(start),Vector(direction),distance=length)
 return {'pos':list(loc),'object':o.name} if ok else None
out=[]
for role,cx,base in [('west',-5.1,.01),('east',5.15,3.84)]:
 for x in (cx-.65,cx,cx+.65):
  ym,yp=-2.493,-2.237
  pre=hit((x,ym,base+.09),(0,0,-1),.22)
  post=hit((x,yp,base+.24),(0,0,-1),.14)
  assert pre and post
  a,b=pre['pos'][2],post['pos'][2]
  overhead=[];sweep=[];lift=[]
  for h in (.025,.16,.40,.70,1.05,1.40,1.75,2.10):
   # The player rises at the supported approach before translating through the riser.
   lift.append(hit((x,ym,a+h),(0,0,1),max(0,b-a)))
   sweep.append(hit((x,ym,b+h),(0,1,0),yp-ym))
  for i in range(7):
   y=ym+(yp-ym)*i/6
   overhead.append(hit((x,y,b+.025),(0,0,1),2.075))
  out.append(dict(flight=role,x=x,pre=pre,post=post,rise_m=b-a,lift_hits=lift,lifted_translation_hits=sweep,overhead_hits=overhead))
(p/'first_riser_envelope.json').write_text(json.dumps(out,indent=2))
print('DEFINED FIRST-RISER WITNESSES',[(q['flight'],q['x'],q['rise_m'],sum(bool(i) for i in q['lift_hits']+q['lifted_translation_hits']+q['overhead_hits'])) for q in out],flush=True)
