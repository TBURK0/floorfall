import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path('blender/dot_queue_out/prop_kitchen_counter_sink_stove/stage_r3').resolve()
for v in json.loads((d/'manifest.json').read_text()):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(d/(v['id']+'.fbx')))
 scene=bpy.context.scene
 assert scene.unit_settings.system=='METRIC' and abs(scene.unit_settings.scale_length-1)<1e-6
 obs=sorted(bpy.context.selected_objects,key=lambda o:o.name);assert [o.name[:4] for o in obs]==['SINK','STOV']
 n=0
 for o in obs:
  me=o.data;me.calc_loop_triangles();n+=len(me.loop_triangles);uv=me.uv_layers.active
  vv=[o.matrix_world@p.co for p in me.vertices];bounds=[(round(min(p[i] for p in vv),5),round(max(p[i] for p in vv),5)) for i in range(3)]
  print('BOUNDS',o.name,bounds)
  assert abs(bounds[2][0])<.01
  for t in me.loop_triangles:
   a,b,c=[uv.data[i].uv for i in t.loops]
   assert all(math.isfinite(z) for p in (a,b,c) for z in p)
   assert abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))>1e-12
  if o.name.startswith('SINK'):
   tr=BVHTree.FromPolygons(vv,[tuple(t.vertices) for t in me.loop_triangles],all_triangles=True)
   for x,y,z in v['bowl']:
    p=tr.ray_cast(Vector((x,y,1.23)),Vector((0,0,-1)),.58)[0];assert p is not None and abs(p.z-z)<.0001
 assert n==v['triangles'] and len(v['bowl'])==12
 images=[(p.name,tuple(p.size),p.colorspace_settings.name) for p in bpy.data.images if p.source=='FILE']
 assert len(images)>=9 and all(s==(2048,2048) for _,s,_ in images),images
 print('REIMPORT',v['id'],n,'zero UV collapses','12 deep bowl rays',images)