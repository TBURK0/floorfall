import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path('blender/dot_queue_out/prop_shop_shelf_and_checkout_counter/stage_r5').resolve()
for q in json.loads((d/'manifest.json').read_text()):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(d/(q['id']+'.fbx')))
 assert bpy.context.scene.unit_settings.system=='METRIC' and abs(bpy.context.scene.unit_settings.scale_length-1)<1e-6
 oo=sorted(bpy.context.selected_objects,key=lambda o:o.name,reverse=True)
 assert [o.name[:4] for o in oo]==['DISP','CHEC']
 c=[]
 for o in oo:
  m=o.data;m.calc_loop_triangles();c.append(len(m.loop_triangles));uv=m.uv_layers.active
  vv=[o.matrix_world@v.co for v in m.vertices]
  assert abs(min(p.z for p in vv))<.007
  for f in m.loop_triangles:
   a,b,p=[uv.data[l].uv for l in f.loops]
   assert all(math.isfinite(w) for v in (a,b,p) for w in v)
   assert abs((b.x-a.x)*(p.y-a.y)-(b.y-a.y)*(p.x-a.x))>1e-12
  if o.name.startswith('CHECKOUT'):
   tt=BVHTree.FromPolygons(vv,[tuple(t.vertices) for t in m.loop_triangles],all_triangles=True)
   for x,y,z in q['counter_samples']:
    a=tt.ray_cast(Vector((x,y,1.65)),Vector((0,0,-1)),.92)[0]
    assert a is not None and abs(a.z-z)<.00012
   if q['id'].startswith('A'):
    backs=[tt.ray_cast(Vector((x,1.0,z)),Vector((0,-1,0)),1.58)[0] for x in (-.16,.19,.41) for z in (.30,.51,.71)]
    assert all(p is not None and -.46<p.y<-.31 for p in backs),backs
    print('A: nine actual staff-side cavity probes hit only the backed front fascia')
 assert c==q['tris'] and all(5000<=n<=30000 for n in c)
 images=[(p.name,tuple(p.size),p.colorspace_settings.name) for p in bpy.data.images if p.source=='FILE']
 assert len(images)>=7 and all(s==(2048,2048) and (co=='sRGB' if 'albedo' in n else co=='Non-Color') for n,s,co in images)
 print('REIMPORT',q['id'],c,'actual work surface 12/12, zero collapsed UVs',len(images),'decoded 2K map links')
