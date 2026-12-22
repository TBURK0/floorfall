import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path('blender/dot_queue_out/prop_window_frame_boarded_and_shattered/stage_r3').resolve()
for q in json.loads((d/'manifest.json').read_text()):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(d/(q['id']+'.fbx')))
 assert bpy.context.scene.unit_settings.system=='METRIC' and abs(bpy.context.scene.unit_settings.scale_length-1)<1e-6
 assert len(bpy.context.selected_objects)==1
 o=bpy.context.selected_objects[0];m=o.data;m.calc_loop_triangles();uv=m.uv_layers.active
 assert len(m.loop_triangles)==q['tris'] and 5000<=q['tris']<=30000
 vv=[o.matrix_world@v.co for v in m.vertices]
 assert abs(min(p.z for p in vv))<.005 and 1.25<max(p.z for p in vv)<1.6
 for f in m.loop_triangles:
  a,b,p=[uv.data[l].uv for l in f.loops]
  assert all(math.isfinite(w) for v in (a,b,p) for w in v)
  assert abs((b.x-a.x)*(p.y-a.y)-(b.y-a.y)*(p.x-a.x))>1e-12
 tt=BVHTree.FromPolygons(vv,[tuple(t.vertices) for t in m.loop_triangles],all_triangles=True)
 seen=missing=0
 for x,z,y in q['witness']:
  a=tt.ray_cast(Vector((x,-.46,z)),Vector((0,1,0)),.95)[0]
  if y is None:assert a is None;missing+=1
  else:assert a is not None and abs(a.y-y)<.00012;seen+=1
 assert (missing,seen)==(q['open_rays'],q['blocking_rays'])
 images=[(p.name,tuple(p.size),p.colorspace_settings.name) for p in bpy.data.images if p.source=='FILE']
 assert len(images)>=8 and all(s==(2048,2048) and (co=='sRGB' if 'albedo' in n else co=='Non-Color') for n,s,co in images),images
 print('REIMPORT',q['id'],q['tris'],'zero collapsed UV; clear/blocked',missing,seen,len(images),'decoded 2K links')