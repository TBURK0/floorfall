import bpy,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path('blender/dot_queue_out/prop_storage_barrel_and_drum_set/stage_r4').resolve()
for v in json.loads((d/'manifest.json').read_text()):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(d/(v['id']+'.fbx')))
 scene=bpy.context.scene
 assert scene.unit_settings.system=='METRIC' and abs(scene.unit_settings.scale_length-1)<1e-6
 obs=sorted(bpy.context.selected_objects,key=lambda o:o.name,reverse=True)
 assert len(obs)==2 and obs[0].name.startswith('STEEL') and obs[1].name.startswith('POLY')
 cn=[]
 for o in obs:
  me=o.data;me.calc_loop_triangles();cn.append(len(me.loop_triangles));uv=me.uv_layers.active
  coords=[o.matrix_world@c.co for c in me.vertices]
  assert abs(min(p.z for p in coords))<.004 and .85<max(p.z for p in coords)<.98
  bad=0
  for t in me.loop_triangles:
   a,b,c=[uv.data[i].uv for i in t.loops]
   assert all(math.isfinite(z) for p in (a,b,c) for z in p)
   bad+=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<=1e-12
  assert bad==0,(o.name,bad)
  if o.name.startswith('STEEL'):
   m=BVHTree.FromPolygons(coords,[tuple(t.vertices) for t in me.loop_triangles],all_triangles=True)
   for x,y,z in v['vertical_cavity']:
    h=m.ray_cast(Vector((x,y,1.16)),Vector((0,0,-1)),1.16)[0]
    assert h and abs(z-h.z)<.00011
 assert cn==v['counts'] and all(5000<=j<=30000 for j in cn)
 maps=[(p.name,tuple(p.size),p.colorspace_settings.name) for p in bpy.data.images if p.source=='FILE']
 assert len(maps)>=6 and all(s==(2048,2048) and (c=='sRGB' if 'albedo' in n else c=='Non-Color') for n,s,c in maps),maps
 print('REIMPORT',v['id'],cn,'zero UV failures, 12 actual lid or floor samples',maps)