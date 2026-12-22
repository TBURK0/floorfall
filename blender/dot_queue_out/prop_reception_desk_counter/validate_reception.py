
import bpy, math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base=Path.cwd()/'blender/dot_queue_out/prop_reception_desk_counter/stage_r4'
for file in sorted(base.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(file),use_manual_orientation=False,global_scale=1)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(obs)==2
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
 dep=[]
 if not is_a:
  for x in (-.32,0,.32):
   for z in (.27,.437,.57):
    q=tt.ray_cast(Vector((x,.457,z)),Vector((0,-1,0)),.88)[0];assert q is not None
    dep.append(round(q.y,5))
  assert all(y<.05 for y in dep),dep
 plateau=[]
 for x in (-.42,0,.42):
  q=tt.ray_cast(Vector((x,-.46 if is_a else -.32,1.75)),Vector((0,0,-1)),1.10)[0];assert q is not None
  plateau.append(round(q.z,5))
 imgs=[(i.name,list(i.size),i.colorspace_settings.name) for i in bpy.data.images if i.source=='FILE']
 print('REIMPORT',file.name,n,bad,plateau,dep,imgs,flush=True)
 assert 5000<=n<=30000 and bad==0 and len(imgs)==(9 if is_a else 7) and all(i[1]==[2048,2048] for i in imgs)