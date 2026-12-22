import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path('blender/dot_queue_out/prop_toilet_sink_bathroom_set/stage_r4').resolve()
for v in json.loads((d/'manifest.json').read_text()):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(d/(v['id']+'.fbx')))
 assert bpy.context.scene.unit_settings.system=='METRIC' and abs(bpy.context.scene.unit_settings.scale_length-1)<1e-6
 obs=sorted(bpy.context.selected_objects,key=lambda o:o.name)
 assert len(obs)==2 and obs[0].name.startswith('BASIN') and obs[1].name.startswith('WC')
 cnt=[]
 for o in obs:
  me=o.data;me.calc_loop_triangles();cnt.append(len(me.loop_triangles));uv=me.uv_layers.active
  vv=[o.matrix_world@p.co for p in me.vertices]
  assert abs(min(p.z for p in vv))<.005
  bad=0
  for t in me.loop_triangles:
   a,b,c=[uv.data[i].uv for i in t.loops]
   assert all(math.isfinite(z) for p in (a,b,c) for z in p)
   bad+=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<=1e-12
  assert bad==0,(o.name,bad)
  t=BVHTree.FromPolygons(vv,[tuple(q.vertices) for q in me.loop_triangles],all_triangles=True)
  key='BASIN' if o.name.startswith('BASIN') else 'WC'
  dz=.922 if key=='BASIN' else .49
  for x,y,z in v['recess_checks'][key]:
   h=t.ray_cast(Vector((x,y,dz)),Vector((0,0,-1)),1.17)[0]
   assert h and abs(h.z-z)<.00011
 assert v['counts']==cnt and all(5000<=t<=30000 for t in cnt)
 images=[(p.name,tuple(p.size),p.colorspace_settings.name) for p in bpy.data.images if p.source=='FILE']
 assert len(images)>=9 and all(s==(2048,2048) and (c=='sRGB' if 'albedo' in n else c=='Non-Color') for n,s,c in images),images
 print('REIMPORT',v['id'],cnt,'zero collapsed UV; 18 verified recessed surface samples;',len(images),'2K decoded maps')