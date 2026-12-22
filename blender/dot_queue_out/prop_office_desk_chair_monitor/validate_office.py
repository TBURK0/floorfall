
import bpy, math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base=Path.cwd()/'blender/dot_queue_out/prop_office_desk_chair_monitor/stage_r2'
files=sorted(base.glob('*.fbx'));assert len(files)==2
for file in files:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(file),use_manual_orientation=False,global_scale=1)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(obs)==3
 n=bad=0;trees={}
 for o in obs:
  m=o.data;m.calc_loop_triangles();assert len(m.uv_layers)==1
  uv=m.uv_layers.active.data
  for t in m.loop_triangles:
   a,b,c=[uv[i].uv for i in t.loops]
   assert all(math.isfinite(v) for q in [a,b,c] for v in q)
   bad+=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<=1e-12
   n+=1
  vs=[o.matrix_world@q.co for q in m.vertices]
  trees[o.name.split('_',1)[0]]=BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in m.polygons])
 is_a=file.name.startswith('A')
 center=.06 if is_a else -.263
 contact=[]
 for x in (center-.031,center,center+.031):
  support=trees['DESK'].ray_cast(Vector((x,.188,1.15)),Vector((0,0,-1)),.62)[0]
  base_hit=trees['MONITOR'].ray_cast(Vector((x,.188,.801)),Vector((0,0,-1)),.037)[0]
  assert support is not None and base_hit is not None
  contact.append(base_hit.z-support.z)
 chair=next(o for o in obs if o.name.startswith('CHAIR'))
 low=min((chair.matrix_world@v.co).z for v in chair.data.vertices)
 imgs=[(i.name,list(i.size),i.colorspace_settings.name) for i in bpy.data.images if i.source=='FILE']
 print('REIMPORT',file.name,n,bad,contact,low,imgs,flush=True)
 assert 5000<=n<=30000 and not bad and abs(low)<.010 and all(abs(x)<.02 for x in contact) and len(imgs)==9 and all(i[1]==[2048,2048] for i in imgs)