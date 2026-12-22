import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path('blender/dot_queue_out/prop_roll_up_shutter_door/stage_r2').resolve()
for b in json.loads((d/'manifest.json').read_text()):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(d/(b['id']+'.fbx')))
 assert bpy.context.scene.unit_settings.system=='METRIC' and abs(bpy.context.scene.unit_settings.scale_length-1)<1e-6
 oo=sorted(bpy.context.selected_objects,key=lambda o:o.name,reverse=True)
 assert len(oo)==2 and 'guides' in oo[0].name and 'curtain' in oo[1].name
 counts=[];buf=[];faces=[];bounds=[]
 for o in oo:
  m=o.data;m.calc_loop_triangles();counts.append(len(m.loop_triangles));uv=m.uv_layers.active
  vv=[o.matrix_world@v.co for v in m.vertices]
  bounds.append([min(p.z for p in vv),max(p.z for p in vv)])
  for t in m.loop_triangles:
   a,bx,c=[uv.data[l].uv for l in t.loops]
   assert all(math.isfinite(w) for v in (a,bx,c) for w in v)
   assert abs((bx.x-a.x)*(c.y-a.y)-(bx.y-a.y)*(c.x-a.x))>1e-12
  prev=len(buf);buf+=vv;faces.extend(tuple(prev+i for i in t.vertices) for t in m.loop_triangles)
 assert counts==b['triangles'] and 5000<=sum(counts)<=30000 and abs(bounds[0][0])<.006
 m=BVHTree.FromPolygons(buf,faces,all_triangles=True)
 clear=0
 for x,z,y in b['opening_rays']:
  p=m.ray_cast(Vector((x,-.60,z)),Vector((0,1,0)),1.1)[0]
  if y is None:assert p is None;clear+=1
  else:assert p is not None and abs(p.y-y)<.00012
 for x in (-.994,.994):
  for z in (.397,1.115,1.842):assert m.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)),1.1)[0] is not None
 assert clear==(56 if b['id'].startswith('B') else 0)
 ims=[(a.name,tuple(a.size),a.colorspace_settings.name) for a in bpy.data.images if a.source=='FILE']
 assert len(ims)>=6 and all(s==(2048,2048) and (co=='sRGB' if 'albedo' in n else co=='Non-Color') for n,s,co in ims)
 print('REIMPORT',b['id'],counts,'triangles, zero bad UVs, 56 opening samples with clear=',clear,'6 side control samples; curtain min z',round(bounds[1][0],5),len(ims),'2K decoded links')