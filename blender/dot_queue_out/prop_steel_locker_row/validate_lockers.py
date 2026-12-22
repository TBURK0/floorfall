
import bpy, math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base=Path.cwd()/'blender/dot_queue_out/prop_steel_locker_row/stage_r2'
for file in sorted(base.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(file),use_manual_orientation=False,global_scale=1)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(obs)==3
 n=bad=0;vs=[];fs=[]
 for o in obs:
  m=o.data;m.calc_loop_triangles();assert len(m.uv_layers)==1
  uv=m.uv_layers.active.data
  for t in m.loop_triangles:
   a,b,c=[uv[i].uv for i in t.loops]
   assert all(math.isfinite(v) for q in [a,b,c] for v in q)
   bad+=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<=1e-12
   fs.append(tuple(len(vs)+i for i in t.vertices));n+=1
  vs.extend(o.matrix_world@q.co for q in m.vertices)
 tt=BVHTree.FromPolygons(vs,fs,all_triangles=True)
 is_a=file.name.startswith('A')
 coords=(-.654,0,.654) if is_a else (.055,.105,.143)
 yval=[]
 for x in coords:
  for z in (.407,.502,.617):
   q=tt.ray_cast(Vector((x,-.85,z)),Vector((0,1,0)),1.30)[0]
   assert q is not None
   yval.append(round(q.y,5))
 imgs=[(i.name,list(i.size),i.colorspace_settings.name) for i in bpy.data.images if i.source=='FILE']
 print('REIMPORT',file.name,n,bad,yval,imgs)
 assert 5000<=n<=30000 and bad==0 and min(yval)<(-.20 if is_a else .19) and (max(yval)<-.20 if is_a else min(yval)>.05)
 assert len(imgs)==5 and all(i[1]==[2048,2048] for i in imgs)