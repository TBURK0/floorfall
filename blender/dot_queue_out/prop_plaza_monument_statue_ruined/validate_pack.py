import bpy, math, json, os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path(os.getcwd())
m=json.loads((d/'manifest.json').read_text())
for tag,entry in m['assets'].items():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(d/(tag+'.fbx')))
 scene=bpy.context.scene
 assert scene.unit_settings.system=='METRIC' and abs(scene.unit_settings.scale_length-1)<1e-5
 obs=[o for o in scene.objects if o.type=='MESH'];assert len(obs)==3
 trees={};tris=0;linked=set()
 for o in obs:
  uv=o.data.uv_layers.active; assert uv
  assert all(math.isfinite(j) for t in uv.data for j in t.uv)
  o.data.calc_loop_triangles(); tris+=len(o.data.loop_triangles)
  for t in o.data.loop_triangles:
   a,b,c=[uv.data[i].uv for i in t.loops]
   assert abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))>=1e-12,(o.name,t.index)
  trees[o.name]=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices for p in o.data.polygons])
  for mt in o.data.materials:
   if mt and mt.use_nodes:
    for n in mt.node_tree.nodes:
     if n.type=='TEX_IMAGE' and n.image:
      assert tuple(n.image.size)==(2048,2048),(n.image.name,n.image.size)
      linked.add(n.image.name)
     if n.type=='BSDF_PRINCIPLED':assert n.inputs['Emission Strength'].default_value==0
 assert tris==entry['triangles'] and 5000<=tris<30000
 assert any('Climbing_Roots' in o.name for o in obs)
 foot=next(t for name,t in trees.items() if 'Bearing_Fractured' in name)
 stone=next(t for name,t in trees.items() if name.startswith('Carved remnant'))
 assert all(foot.ray_cast(Vector((x,y,3)),Vector((0,0,-1)),3)[0] is not None for x in (-.7,0,.7) for y in (-.41,.0,.45))
 # Verify several actual overlaps where the visual static statue load meets the base or rubble.
 pts=[o.matrix_world@v.co for o in obs if o.name.startswith('Carved remnant') for v in o.data.vertices]
 span=max(max(p[i] for p in pts)-min(p[i] for p in pts) for i in range(3))
 assert span>1.45,(tag,span)
 overlap=foot.overlap(stone)
 near=sum(foot.find_nearest(p,.06)[0] is not None for p in pts)
 print('MON50_REIMPORT',tag,tris,'9/9 central footing rays','facing part span',round(span,3),'intersection surface pairs',len(overlap),'nearby surface vertices',near,sorted(linked),flush=True)
 assert overlap or near>=3,(tag,len(overlap),near)
