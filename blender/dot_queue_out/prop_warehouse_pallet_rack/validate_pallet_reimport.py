
import bpy, math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base=Path.cwd()/'blender/dot_queue_out/prop_warehouse_pallet_rack/stage_r2'
for file in sorted(base.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(file),use_manual_orientation=False,global_scale=1)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 assert len(obs)==3
 total=bad=0
 trees={}
 for o in obs:
  m=o.data;m.calc_loop_triangles();assert len(m.uv_layers)==1
  uv=m.uv_layers.active.data;total+=len(m.loop_triangles)
  for t in m.loop_triangles:
   a,b,c=[uv[i].uv for i in t.loops]
   assert all(math.isfinite(v) for q in [a,b,c] for v in q)
   bad+=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<1e-12
  v=[o.matrix_world@q.co for q in m.vertices]
  trees[o.name.split('_',1)[0]]=BVHTree.FromPolygons(v,[tuple(p.vertices) for p in m.polygons])
 is_a=file.name.startswith('A')
 columns=[-.675,.675] if is_a else [-1.35,0,1.35]
 levels=(.61,1.68,2.81) if is_a else (.52,1.69,2.84)
 fu=sum(trees['UPRIGHT'].ray_cast(Vector((x,y,.077)),Vector((0,0,-1)),.13)[0] is not None for x in columns for y in (-.477,.477))
 be=sum(trees['BEAM'].ray_cast(Vector((x,y,z+.144)),Vector((0,0,-1)),.14)[0] is not None for i in range(len(columns)-1) for x in (columns[i]+.021,columns[i+1]-.021) for y in (-.469,.469) for z in levels)
 imgs=[(i.name,list(i.size),i.colorspace_settings.name) for i in bpy.data.images if i.source=='FILE']
 print('REIMPORT',file.name,total,bad,fu,be,imgs)
 assert 5000<=total<=30000 and bad==0 and fu==len(columns)*2 and be==(len(columns)-1)*12 and len(imgs)==6 and all(i[1]==[2048,2048] for i in imgs)