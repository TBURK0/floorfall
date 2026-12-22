import bpy, math, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base=Path.cwd()/'blender/dot_queue_out/prop_stairwell_flight_with_rail/stage_r4'
def make(obs):
 vs=[]; fs=[]; n=0;bad=0
 for o in obs:
  me=o.data; me.calc_loop_triangles(); assert len(me.uv_layers)==1
  uv=me.uv_layers.active.data
  for tr in me.loop_triangles:
   a,b,c=[uv[i].uv for i in tr.loops]
   assert all(math.isfinite(v) for q in [a,b,c] for v in q)
   bad+=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<=1e-12
   fs.append(tuple(len(vs)+i for i in tr.vertices)); n+=1
  vs.extend(o.matrix_world@v.co for v in me.vertices)
 return BVHTree.FromPolygons(vs,fs,all_triangles=True),n,bad
for f in sorted(base.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(f),use_manual_orientation=False,global_scale=1)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 assert len(obs)==2
 floor=next(o for o in obs if o.name.startswith('CONCRETE'))
 ft,_,_=make([floor]);at,n,bad=make(obs)
 faceYmax=max((floor.matrix_world@v.co).y for v in floor.data.vertices)
 miss=0;excursion=0;heights=[]
 for j in range(160):
  y=-.58+(faceYmax+.53)*j/159
  for x in (-.27,0,.27):
   q=ft.ray_cast(Vector((x,y,5)),Vector((0,0,-1)),6)[0]
   if q is None:miss+=1;continue
   a=at.ray_cast(Vector((x,y,q.z+.041)),Vector((0,0,1)),1.96)[0]
   if a is not None:excursion+=1
   if x==0: heights.append(q.z)
 risers=[max(0,b-a) for a,b in zip(heights,heights[1:])]
 imgs=[(i.name,list(i.size),i.colorspace_settings.name) for i in bpy.data.images if i.source=='FILE']
 print('REIMPORT',f.name,'tris',n,'uvbad',bad,'floor_samples',480,'missing',miss,'head_blocked',excursion,'max_riser',max(risers),'maps',imgs)
 assert 5000<=n<=30000 and bad==0 and not miss and not excursion and max(risers)<.199
 assert len(imgs)==6 and all(x[1]==[2048,2048] for x in imgs)