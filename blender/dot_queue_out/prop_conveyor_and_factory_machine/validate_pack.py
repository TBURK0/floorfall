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
  feet=[(x,y,.145) for x in (-1.81,-.61,.64,1.8) for y in (-.43,.43)]
  assert all(hit(p,(0,0,-1),.18) for p in feet)
  opening=next(t for k,t in trees if k.startswith('Conveyor rounded'))
  tested=[opening.ray_cast(Vector((x,0,1.26)),Vector((0,0,-1)),.52)[0] is not None for x in (-1.4,-.6,-.18,.586,.788,1.01,1.7)]
  assert all(tested),tested
  print('A: 8/8 foot coverage and 7/7 roller/belt height samples')
 else:
  feet=[(x,y,.145) for x in (-.78,.78) for y in (-.53,.53)]
  assert all(hit(p,(0,0,-1),.18) for p in feet)
  for x in (-.37,0,.37):assert not hit((x,-.84,1.10),(0,1,0),.50)
  assert all(hit((x,-.75,.67),(0,0,-1),.36) for x in (-.36,0,.36))
  print('B: 4/4 base and 3/3 clear visible intake rays, 3/3 tray support')
 print('CONV56_REIMPORT',name,tris,[[round(j,4) for j in v] for v in b],sorted(maps),flush=True)
