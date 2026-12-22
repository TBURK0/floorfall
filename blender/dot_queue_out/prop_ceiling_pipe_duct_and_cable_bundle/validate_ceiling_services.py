import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path('blender/dot_queue_out/prop_ceiling_pipe_duct_and_cable_bundle/stage_r2').resolve()
for q in json.loads((d/'manifest.json').read_text()):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(d/(q['id']+'.fbx')))
 assert bpy.context.scene.unit_settings.system=='METRIC' and abs(bpy.context.scene.unit_settings.scale_length-1)<1e-6
 oo=sorted(bpy.context.selected_objects,key=lambda o: ('DUCT','PIPE','LOOM').index(o.name[:4]))
 c=[];gmin=100
 assert len(oo)==3
 for o in oo:
  m=o.data;m.calc_loop_triangles();c.append(len(m.loop_triangles));uv=m.uv_layers.active
  vv=[o.matrix_world@v.co for v in m.vertices]
  assert min(p.z for p in vv)>2.24 and max(p.z for p in vv)<3.295
  gmin=min(gmin,min(p.z for p in vv))
  for f in m.loop_triangles:
   a,b,p=[uv.data[l].uv for l in f.loops]
   assert all(math.isfinite(w) for v in (a,b,p) for w in v)
   assert abs((b.x-a.x)*(p.y-a.y)-(b.y-a.y)*(p.x-a.x))>1e-12
  if o.name.startswith('DUCT'):
   tt=BVHTree.FromPolygons(vv,[tuple(t.vertices) for t in m.loop_triangles],all_triangles=True)
   for x,y,z in q['duct_clearance']:
    a=tt.ray_cast(Vector((x,y,1.95)),Vector((0,0,1)),1.24)[0]
    assert a is not None and abs(a.z-z)<.00012
 assert c==q['parts'] and max(c)<=30000
 im=[(p.name,tuple(p.size),p.colorspace_settings.name) for p in bpy.data.images if p.source=='FILE']
 assert len(im)>=9 and all(s==(2048,2048) and (co=='sRGB' if 'albedo' in n else co=='Non-Color') for n,s,co in im),im
 print('REIMPORT',q['id'],c,'clean UV; 12 actual duct underside rays; min geometry height',round(gmin,4),'m, decoded 2K maps',len(im))