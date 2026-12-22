import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path('blender/dot_queue_out/prop_bed_frame_mattress/stage_r3').resolve()
for b in json.loads((d/'manifest.json').read_text()):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(d/(b['file']+'.fbx')))
 assert bpy.context.scene.unit_settings.system=='METRIC' and abs(bpy.context.scene.unit_settings.scale_length-1)<1e-6
 obs=sorted(bpy.context.selected_objects,key=lambda o:o.name); assert len(obs)==2
 n=0; bv=[]
 for o in obs:
  me=o.data; me.calc_loop_triangles();n+=len(me.loop_triangles);uv=me.uv_layers.active
  for t in me.loop_triangles:
   a,c,e=[uv.data[i].uv for i in t.loops]
   assert all(math.isfinite(z) for v in (a,c,e) for z in v)
   assert abs((c.x-a.x)*(e.y-a.y)-(c.y-a.y)*(e.x-a.x))>1e-12,(o.name,t.index)
  v=[o.matrix_world@p.co for p in me.vertices]
  if o.name.startswith('BED'):assert abs(min(p.z for p in v))<.002
  bv.append(BVHTree.FromPolygons(v,[tuple(t.vertices) for t in me.loop_triangles],all_triangles=True))
 assert n==sum(b['triangles']) and 5000<=n<=30000,n
 texture=[(im.name,tuple(im.size),im.colorspace_settings.name) for im in bpy.data.images if im.source=='FILE'];assert len(texture)>=6 and all(s==(2048,2048) for _,s,_ in texture),texture
 z=b['mattress_bottom']; supports=[]
 for x,y,g in b['seat_rays']:
  f=bv[0].ray_cast(Vector((x,y,z+.5)),Vector((0,0,-1)),.8)[0]
  m=bv[1].ray_cast(Vector((x,y,z-.16)),Vector((0,0,1)),.5)[0]
  assert f is not None and m is not None and abs(m.z-f.z-g)<.00011
  supports.append(round(m.z-f.z,5))
 print('REIMPORT',b['file'],n,'zero UV collapses',texture,'SUPPORT GAP',supports)