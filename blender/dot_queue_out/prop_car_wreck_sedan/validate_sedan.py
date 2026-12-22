import bpy,json,math,os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(os.getcwd())
for f in sorted(p.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(f),global_scale=1)
 s=bpy.context.scene
 osb=[o for o in s.objects if o.type=='MESH']; assert len(osb)==2
 points=[]; ts=[]; tracks=[]
 for o in osb:
  me=o.data;me.calc_loop_triangles()
  ts.append(len(me.loop_triangles));uv=me.uv_layers.active.data
  for t in me.loop_triangles:
   a,b,c=[uv[i].uv for i in t.loops]
   assert all(math.isfinite(v) for q in (a,b,c) for v in q)
   u=b-a;v=c-a
   assert abs(u.x*v.y-u.y*v.x)>1.e-11,(o.name,t.index)
  vv=[o.matrix_world@v.co for v in me.vertices]
  points+=vv
  tracks.append(BVHTree.FromPolygons(vv,[q.vertices for q in me.polygons]))
 assert 5000<=sum(ts)<=30000,ts
 lo=[min(v[j] for v in points) for j in range(3)]; hi=[max(v[j] for v in points) for j in range(3)]
 assert -.01<=lo[2]<=.015 and 4.1<hi[1]-lo[1]<5 and 1.2<hi[2]<1.65
 opens=sum(all(t.ray_cast((-2,y,z),(1,0,0),4)[0] is None for t in tracks) for y in (-.48,-.32,-.10,.12,.3,.46) for z in (.98,1.05,1.13,1.23,1.29))
 assert opens>=3, ('no coherent open cabin',opens)
 maps=[]
 for im in bpy.data.images:
  if im.source=='FILE':
   assert Path(bpy.path.abspath(im.filepath)).is_file(),im.filepath
   assert tuple(im.size)==(2048,2048),(im.name,tuple(im.size))
   assert ('Non-Color'==im.colorspace_settings.name)==('albedo' not in im.name),im.name
   maps.append(im.name)
 assert len(maps)>=3,maps
 print('REIMPORT',f.name,ts,lo,hi,opens,'of 30 across-cabin rays clear',maps,flush=True)
