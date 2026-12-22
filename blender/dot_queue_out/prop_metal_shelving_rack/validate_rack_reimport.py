
from pathlib import Path
import math,json
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path.cwd()/'blender/dot_queue_out/prop_metal_shelving_rack/stage_r4'
for f in sorted(p.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(f),use_manual_orientation=False,global_scale=1)
 os=[o for o in bpy.context.scene.objects if o.type=='MESH']
 assert len(os)==2
 n=bad=0
 for o in os:
  me=o.data;me.calc_loop_triangles();assert len(me.uv_layers)==1
  n+=len(me.loop_triangles);uv=me.uv_layers.active.data
  for t in me.loop_triangles:
   a,b,c=[uv[i].uv for i in t.loops]
   assert all(math.isfinite(v) for u in [a,b,c] for v in u)
   bad+=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<1e-12
 maps=[(i.name,tuple(i.size),i.colorspace_settings.name) for i in bpy.data.images if i.source=='FILE']
 body=next(o for o in os if o.name.startswith('BODY'))
 vs=[body.matrix_world@v.co for v in body.data.vertices];fs=[tuple(q.vertices) for q in body.data.polygons]
 tree=BVHTree.FromPolygons(vs,fs);w=max(v.x for v in vs)
 heights=[.1329,.6386,1.1450,1.6512,2.130] if f.name.startswith('A') else [.1329,.6386,1.1450,1.6512,2.130]
 ok=0
 for h in heights:
  for x in (-w*.56,0,w*.56):
   for y in (-.13,0,.13):
    t=tree.ray_cast(Vector((x,y,h+.075)),Vector((0,0,-1)),.15)[0]
    if t is not None:ok+=1
 print('REIMPORT',f.name,n,bad,'supported deck points',ok,maps,flush=True)
 assert 5000<=n<=30000 and bad==0 and ok==45 and len(maps)==6 and all(d==(2048,2048) for _,d,_ in maps) and sum(n.startswith('aged_') for n,_,_ in maps)==1