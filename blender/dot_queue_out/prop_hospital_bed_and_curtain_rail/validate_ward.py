
import bpy, math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base=Path.cwd()/'blender/dot_queue_out/prop_hospital_bed_and_curtain_rail/stage_final'
def tree(obs):
 vs=[];fs=[]
 for o in obs:
  n=len(vs);m=o.data
  vs.extend(o.matrix_world@v.co for v in m.vertices)
  fs.extend(tuple(n+i for i in p.vertices) for p in m.polygons)
 return BVHTree.FromPolygons(vs,fs)
for file in sorted(base.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(file),use_manual_orientation=False,global_scale=1)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(obs)==3
 n=bad=0
 for o in obs:
  m=o.data;m.calc_loop_triangles();assert len(m.uv_layers)==1
  uv=m.uv_layers.active.data
  for t in m.loop_triangles:
   a,b,c=[uv[i].uv for i in t.loops]
   assert all(math.isfinite(v) for q in [a,b,c] for v in q)
   bad+=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<=1e-12
   n+=1
 bed=[o for o in obs if o.name.startswith('BED')]
 top=next(o for o in obs if o.name.startswith('RAIL'))
 rail_regions=set()
 for v in top.data.vertices:
  p=top.matrix_world@v.co
  if p.z>2.608:rail_regions.add((p.x>0,p.y>0))
 c=tree(bed)
 wheels=sum(c.ray_cast(Vector((x,y,-.014)),Vector((0,0,1)),.035)[0] is not None for x in (-.32,.32) for y in (-.70,.70))
 full=tree(obs)
 xmid=.773 if file.name.startswith('A') else -.773
 blocked=sum(full.ray_cast(Vector((x,-1.38,z)),Vector((0,1,0)),2.60)[0] is not None for x in (xmid-.09,xmid,xmid+.09) for z in (.12,.65,1.12,1.55))
 imgs=[(i.name,list(i.size),i.colorspace_settings.name) for i in bpy.data.images if i.source=='FILE']
 print('REIMPORT',file.name,n,bad,wheels,len(rail_regions),blocked,imgs,flush=True)
 assert 5000<=n<=30000 and not bad and wheels==4 and len(rail_regions)==4 and not blocked and len(imgs)==9 and all(i[1]==[2048,2048] for i in imgs)