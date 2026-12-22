import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path('blender/dot_queue_out/prop_server_rack_and_cable_trays/stage_r3').resolve()
for q in json.loads((d/'manifest.json').read_text()):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(d/(q['id']+'.fbx')))
 assert bpy.context.scene.unit_settings.system=='METRIC' and abs(bpy.context.scene.unit_settings.scale_length-1)<1e-6
 oo=sorted(bpy.context.selected_objects,key=lambda o:o.name,reverse=True)
 assert [o.name[:4] for o in oo]==['SERV','CABL']
 c=[];mdata={}
 for o in oo:
  m=o.data;m.calc_loop_triangles();c.append(len(m.loop_triangles));uv=m.uv_layers.active
  vv=[o.matrix_world@v.co for v in m.vertices]
  for f in m.loop_triangles:
   a,b,p=[uv.data[l].uv for l in f.loops]
   assert all(math.isfinite(w) for v in (a,b,p) for w in v)
   assert abs((b.x-a.x)*(p.y-a.y)-(b.y-a.y)*(p.x-a.x))>1e-12
  mdata[o.name[:4]]=(BVHTree.FromPolygons(vv,[tuple(t.vertices) for t in m.loop_triangles],all_triangles=True),vv)
 assert c==q['counts'] and all(5000<=n<=30000 for n in c)
 r,rv=mdata['SERV'];t,tv=mdata['CABL']
 assert abs(min(p.z for p in rv))<.006 and abs(max(p.z for p in rv)-2)<.026
 assert 3.99<max(p.x for p in tv)-min(p.x for p in tv)<4.02
 present=absent=0
 for x,y,z in q['tray_rung_samples']:
  a=t.ray_cast(Vector((x,y,3.55)),Vector((0,0,-1)),1.29)[0]
  if z is None:assert a is None;absent+=1
  else:assert a is not None and abs(a.z-z)<.00011;present+=1
 assert absent>=2 and present>=6
 xc=.75 if q['id'].startswith('B') else -.69
 for i in range(6):
  pos=Vector((xc-.195+.074*i,-.48+.19+.031*i,2.018))
  assert r.find_nearest(pos)[3]<.015 and t.find_nearest(pos)[3]<.016
 print('Physical endpoint overlap: 6 roof-mounted strain reliefs')
 images=[(p.name,tuple(p.size),p.colorspace_settings.name) for p in bpy.data.images if p.source=='FILE']
 assert len(images)>=4 and all(s==(2048,2048) and (co=='sRGB' if 'albedo' in n else co=='Non-Color') for n,s,co in images)
 print('REIMPORT',q['id'],c,'clean UVs, actual rung-hit',present,'negative control clear',absent,'2K maps',len(images))