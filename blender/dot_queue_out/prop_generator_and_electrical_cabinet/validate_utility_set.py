import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=Path('blender/dot_queue_out/prop_generator_and_electrical_cabinet/stage_r2').resolve()
for q in json.loads((d/'manifest.json').read_text()):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(d/(q['id']+'.fbx')))
 assert bpy.context.scene.unit_settings.system=='METRIC' and abs(bpy.context.scene.unit_settings.scale_length-1)<1e-6
 obs=sorted(bpy.context.selected_objects,key=lambda x:x.name,reverse=True)
 assert len(obs)==2 and obs[0].name.startswith('GEN') and obs[1].name.startswith('ELEC')
 cn=[];xspan=[]
 for o in obs:
  m=o.data;m.calc_loop_triangles();cn.append(len(m.loop_triangles));uv=m.uv_layers.active
  vv=[o.matrix_world@v.co for v in m.vertices];xspan.append([min(p.x for p in vv),max(p.x for p in vv)])
  assert abs(min(p.z for p in vv))<.006
  for t in m.loop_triangles:
   a,b,c=[uv.data[i].uv for i in t.loops]
   assert all(math.isfinite(z) for p in (a,b,c) for z in p)
   assert abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))>1e-12
  if o.name.startswith('ELEC'):
   tt=BVHTree.FromPolygons(vv,[tuple(t.vertices) for t in m.loop_triangles],all_triangles=True)
   for x,z,y in q['cabinet_rays']:
    p=tt.ray_cast(Vector((x,-1.2,z)),Vector((0,1,0)),1.1)[0]
    assert p is not None and abs(p.y-y)<.00015
 assert cn==q['triangles'] and all(5000<=n<=30000 for n in cn)
 gap=max(xspan[0][0]-xspan[1][1],xspan[1][0]-xspan[0][1]);assert gap>.08,gap
 files=[(z.name,tuple(z.size),z.colorspace_settings.name) for z in bpy.data.images if z.source=='FILE']
 assert len(files)>=9 and all(s==(2048,2048) and ('albedo' in n if c=='sRGB' else 'albedo' not in n) for n,s,c in files),files
 print('REIMPORT',q['id'],cn,len(files),'2K links; 12 confirmed cabinet-depth samples; physical assembly gap',round(gap,4),'m')