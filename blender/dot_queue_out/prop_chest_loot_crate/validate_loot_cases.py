import bpy,math,os
from pathlib import Path
from mathutils.bvhtree import BVHTree
root=Path(os.getcwd())
for f in sorted(root.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(f),global_scale=1)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH']; A=f.name.startswith('A_')
 assert len(obs)==2 and all(any(k.lower() in o.name.lower() for o in obs) for k in ('Base','Lid'))
 pts=[];counts=[];trees={}
 for o in obs:
  m=o.data;m.calc_loop_triangles();counts.append(len(m.loop_triangles));u=m.uv_layers.active.data
  for t in m.loop_triangles:
   a,b,c=[u[i].uv for i in t.loops];v=b-a;w=c-a
   assert all(math.isfinite(q) for q in (*a,*b,*c))
   assert abs(v.x*w.y-v.y*w.x)>1.e-11
  pp=[o.matrix_world@v.co for v in m.vertices];pts+=pp
  trees['lid' if 'Lid' in o.name else 'body']=BVHTree.FromPolygons(pp,[t.vertices for t in m.polygons])
 assert 5000<=sum(counts)<=30000,counts
 lo=[min(v[j] for v in pts) for j in range(3)];hi=[max(v[j] for v in pts) for j in range(3)]
 assert -.012<lo[2]<=.015 and .27<hi[2]<.9,(lo,hi)
 imgs=[]
 for im in bpy.data.images:
  if im.source=='FILE':
   assert Path(bpy.path.abspath(im.filepath)).is_file() and list(im.size)==[2048,2048],im.name
   assert (im.colorspace_settings.name=='Non-Color')==('albedo' not in im.name)
   imgs.append(im.name)
 assert len(imgs)>=6,len(imgs)
 tests=[]
 for x in (-.14,-.07,0,.07,.14):
  for y in (-.085,-.063,-.039,-.018):
   tests.append([t.ray_cast((x,y,.98),(0,0,-1),1)[0] for t in (trees['body'],trees['lid'])])
 if A: assert sum(b is not None and b.z<.190 and c is None for b,c in tests)>=15,[(b.is_none if False else b is None,c is None) for b,c in tests]
 else: assert all(b is not None and c is not None and c.z>b.z+.029 for b,c in tests)
 print('CHEST41_REIMPORT',f.name,counts,lo,hi,imgs,f'interior reachable via {sum(b is not None and b.z<.19 and c is None for b,c in tests)}/20 vertical samples' if A else 'lid intercepts all 20 upper rays before floor')
