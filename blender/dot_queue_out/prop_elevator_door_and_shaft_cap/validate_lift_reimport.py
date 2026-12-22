
import bpy, math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base=Path.cwd()/'blender/dot_queue_out/prop_elevator_door_and_shaft_cap/stage_r4'
for file in sorted(base.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(file),use_manual_orientation=False,global_scale=1)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 assert len(obs)==4
 count=0; bad=0
 for o in obs:
  m=o.data;m.calc_loop_triangles(); assert len(m.uv_layers)==1
  uv=m.uv_layers.active.data;count+=len(m.loop_triangles)
  for t in m.loop_triangles:
   a,b,c=[uv[i].uv for i in t.loops]
   assert all(math.isfinite(v) for q in [a,b,c] for v in q)
   bad+=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<1e-12
 cap=next(o for o in obs if o.name.startswith('CAP_'))
 cv=[cap.matrix_world@v.co for v in cap.data.vertices]; cf=[tuple(p.vertices) for p in cap.data.polygons]
 ray=BVHTree.FromPolygons(cv,cf)
 ext=.98*(1.08 if file.name.startswith('A') else 1.20)
 miss=[(i,j) for i in range(-6,7) for j in range(13) if ray.ray_cast(Vector((i*ext/14,-.04,.07+j*.162)),Vector((0,1,0)),.62)[0] is None]
 imgs=[(i.name,list(i.size),i.colorspace_settings.name) for i in bpy.data.images if i.source=='FILE']
 print('REIMPORT',file.name,'tris',count,'bad',bad,'cap',169-len(miss),'of',169,[(o.name,tuple(o.location)) for o in obs],imgs)
 assert 5000<=count<=30000 and not bad and not miss and len(imgs)==6 and all(i[1]==[2048,2048] for i in imgs)