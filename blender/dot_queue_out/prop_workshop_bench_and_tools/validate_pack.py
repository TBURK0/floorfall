import bpy, os, math, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path(__file__).resolve().parent
data=json.loads((d/'manifest.json').read_text())
for name, expected in data['assets'].items():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(d/(name+'.fbx')))
 scene=bpy.context.scene
 assert scene.unit_settings.system=='METRIC' and abs(scene.unit_settings.scale_length-1)<.001
 obs=[o for o in scene.objects if o.type=='MESH']
 assert len(obs)==(5 if name.startswith('A') else 4)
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
 a=name.startswith('A')
 legs=(-.86,.86) if a else (-.70,.70)
 side=(-.30,.30) if a else (-.283,.283)
 assert all(hit((x,y,.21),(0,0,-1),.26) for x in legs for y in side)
 tb_name='A_workbench_frame' if a else 'B_low_flat_repair_table'
 tb=next(t for k,t in trees if k.startswith(tb_name))
 deskZ=.995 if a else .863
 for x in (-.54,0,.55):
  for y in (-.275,.0,.265):
   pos=tb.ray_cast(Vector((x,y,deskZ+.21)),Vector((0,0,-1)),.28)[0]
   assert pos and abs(pos.z-deskZ)<.027,(name,x,y,pos)
 tools=[o for o in obs if 'grounded retained' in o.name]
 assert len(tools)==(3 if a else 2),(name,[o.name for o in obs])
 for tool in tools:
  v=[tool.matrix_world@q.co for q in tool.data.vertices]
  z=min(q.z for q in v); checked=[q for q in v if q.z<=z+.027]
  ft=next(tree for k,tree in trees if k==tool.name)
  xy=[(q.x,q.y) for q in v if q.z<z+.24]
  hits=[]
  for x,y in xy:
   lo=ft.ray_cast(Vector((x,y,.56)),Vector((0,0,1)),.8)[0]
   hi=tb.ray_cast(Vector((x,y,deskZ+.06)),Vector((0,0,-1)),.08)[0]
   if lo and hi and abs(hi.z-deskZ)<.023:hits.append(lo.z-hi.z)
  assert hits and any(-.025<gap<.018 for gap in hits),(name,tool.name,z,(min(hits),max(hits)) if hits else None)
  print('SEATING',tool.name,'contact-probe count',sum(-.025<gap<.018 for gap in hits),flush=True)
 print(name,'4/4 base support; 9/9 desk; verified seating for',len(tools),'named source tools')
 print('BENCH58_REIMPORT',name,tris,[[round(j,4) for j in v] for v in b],sorted(maps),flush=True)
