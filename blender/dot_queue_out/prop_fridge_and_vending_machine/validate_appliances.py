import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path('blender/dot_queue_out/prop_fridge_and_vending_machine/stage_r4').resolve()
for v in json.loads((d/'manifest.json').read_text()):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(d/(v['id']+'.fbx')))
 assert bpy.context.scene.unit_settings.system=='METRIC' and abs(bpy.context.scene.unit_settings.scale_length-1)<1e-6
 obs=sorted(bpy.context.selected_objects,key=lambda o:o.name);assert [o.name[:4] for o in obs]==['REFR','VEND']
 count=[]
 for o in obs:
  me=o.data;me.calc_loop_triangles();count.append(len(me.loop_triangles));uv=me.uv_layers.active
  vv=[o.matrix_world@p.co for p in me.vertices]
  assert abs(min(p.z for p in vv))<.003
  bad=0
  for t in me.loop_triangles:
   a,b,c=[uv.data[i].uv for i in t.loops]
   assert all(math.isfinite(z) for p in (a,b,c) for z in p)
   bad+=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<=1e-12
  assert bad==0,(o.name,bad)
  tr=BVHTree.FromPolygons(vv,[tuple(t.vertices) for t in me.loop_triangles],all_triangles=True)
  if o.name.startswith('VEND'):
   for x,z,y in v['vending_pass']:
    p=tr.ray_cast(Vector((x,-.8,z)),Vector((0,1,0)),1.25)[0];assert p is not None and abs(p.y-y)<.0001
  if o.name.startswith('REFR') and 'open' in v['id']:
   opened=[tr.ray_cast(Vector((.77+x,-.998,z)),Vector((0,1,0)),1.5)[0] for x in (-.30,-.25,-.18) for z in (.916,1.15,1.44,1.668)]
   hits=sum(p is not None and .27<p.y<.42 for p in opened);print('FRIDGE OPEN RAYS',hits,'of',len(opened));leaf=sum(p is not None and -.76<p.y<-.50 for p in opened);assert hits==8 and leaf==4,opened;print('OPEN REFRIGERATOR CONTROL',leaf,'rays intersect its partly opened leaf before the back wall')
 assert count==v['counts'] and all(t>=5000 for t in count)
 images=[(p.name,tuple(p.size),p.colorspace_settings.name) for p in bpy.data.images if p.source=='FILE']
 assert len(images)>=5 and all(s==(2048,2048) for _,s,_ in images)
 print('REIMPORT',v['id'],count,'zero UV collapses',len(v['vending_pass']),'vending access samples',images)