import bpy, os, math, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path(os.getcwd())
data=json.loads((d/'manifest.json').read_text())
for name, expected in data['assets'].items():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(d/(name+'.fbx')))
 scene=bpy.context.scene
 assert scene.unit_settings.system=='METRIC' and abs(scene.unit_settings.scale_length-1)<.001
 obs=[o for o in scene.objects if o.type=='MESH']
 assert len(obs)==2
 tris=0; maps={}
 trees=[]
 for o in obs:
  o.data.calc_loop_triangles();tris+=len(o.data.loop_triangles);uv=o.data.uv_layers.active
  assert uv and all(math.isfinite(j) for t in uv.data for j in t.uv)
  bad=0
  for t in o.data.loop_triangles:
   a,b,c=[uv.data[i].uv for i in t.loops]
   bad+=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<1e-12
  assert bad==0,(o.name,bad)
  trees.append((o.name,BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[t.vertices for t in o.data.polygons])))
  for m in o.data.materials:
   if m and m.use_nodes:
    for n in m.node_tree.nodes:
     if n.type=='TEX_IMAGE' and n.image:
      im=n.image
      assert tuple(im.size)==(2048,2048),(im.name,im.size)
      maps[im.name]=im.colorspace_settings.name
 assert tris==expected['triangles'] and 5000<=tris<30000,(name,tris)
 def hit(p,vec,L=1e9):return any(tree.ray_cast(Vector(p),Vector(vec),L)[0] for _,tree in trees)
 pts=[o.matrix_world@v.co for o in obs for v in o.data.vertices]; b=[[min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]]
 assert -.05 < b[0][2] < .1 and b[1][2]<3.2,b
 if name.startswith('A'):
  assert all(hit((x,y,.18),(0,0,-1),.2) for x in (-.52,0,.52) for y in (-.22,.2))
  assert all(hit((x,-1.1,1.46),(0,1,0),1.4) for x in (-.23,0,.23))
  print('A: 6/6 base coverage and 3/3 solid recessed face samples')
 else:
  assert all(hit((x,y,.38),(0,0,-1),.44) for x in (-.52,.52) for y in (-.37,0,.41))
  count=len(trees[0][1].overlap(trees[1][1]));assert count>0,'No overlap between visible cradle and retired vessel'
  print('B: 6/6 curb coverage and',count,'overlapping vessel/cradle surface pairs')
 print('FUEL51_REIMPORT',name,tris,[[round(j,4) for j in v] for v in b],sorted(maps),flush=True)
