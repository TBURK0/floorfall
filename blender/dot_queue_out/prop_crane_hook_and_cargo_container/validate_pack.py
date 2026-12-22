import bpy, os, math, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path(os.getcwd())
data=json.loads((d/'manifest.json').read_text())
for name, expected in data['props'].items():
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
 if name.startswith('A'):
  assert all(hit((x,y,.32),(0,0,-1),.36) for x in (-2.65,2.65) for y in (-.9,.9))
  assert hit((.0,0,6.5),(0,0,-1),2)
  print('A: 4/4 grade bearing probes and overhead center coverage; no active equipment/load test')
 else:
  points=[(x,z) for x in (-.68,-.49,-.25) for z in (.49,.89,1.26,1.65,2.10)]
  clears=[(x,z) for x,z in points if not hit((x,-4.6,z),(0,1,0),2.0)]
  assert len(clears)==len(points),(clears,points)
  assert all(hit((x,y,.70),(0,0,-1),.49) for x in (-.65,.65) for y in (-2.3,-1,0,1,2.3))
  print('B: 15/15 half-open entries and 10/10 interior floor supports; no runtime physics')
 print('CRANE49_REIMPORT',name,tris,sorted(maps),[(o.name,tuple(round(v,3) for v in o.dimensions)) for o in obs],flush=True)
