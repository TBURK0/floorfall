import bpy,os,math,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
r=Path(os.getcwd())
for f in sorted(r.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(f),global_scale=1)
 objs=[o for o in bpy.context.scene.objects if o.type=='MESH'];A=f.name.startswith('A_')
 assert len(objs)==(3 if A else 2),[o.name for o in objs]
 p=[];ts=[];trees=[]
 for o in objs:
  m=o.data;m.calc_loop_triangles();ts.append(len(m.loop_triangles));u=m.uv_layers.active.data
  for t in m.loop_triangles:
   a,b,c=[u[i].uv for i in t.loops];v=b-a;w=c-a
   assert all(math.isfinite(q) for q in (*a,*b,*c))
   assert abs(v.x*w.y-v.y*w.x)>1e-11,(o.name,t.index)
  v=[o.matrix_world@q.co for q in m.vertices];p+=v; trees.append(BVHTree.FromPolygons(v,[q.vertices for q in m.polygons]))
 assert 5000<=sum(ts)<30000,ts
 lo=[min(v[k] for v in p) for k in range(3)];hi=[max(v[k] for v in p) for k in range(3)]
 assert -.025<lo[2]<.03 and (2.1<hi[2]<2.7 if A else .97<hi[2]<1.30),(lo,hi)
 imgs=[]
 for im in bpy.data.images:
  if im.source=='FILE':
   assert Path(bpy.path.abspath(im.filepath)).is_file() and list(im.size)==[2048,2048],im.name
   if 'albedo' not in im.name:assert im.colorspace_settings.name=='Non-Color',im.name
   imgs.append(im.name)
 assert len(imgs)>=6,imgs
 for mt in bpy.data.materials:
  if not mt.node_tree:continue
  for lk in mt.node_tree.links:
   if lk.from_node.type=='TEX_IMAGE' and lk.to_socket.name=='Base Color':assert lk.from_node.image.colorspace_settings.name=='sRGB',mt.name
 if A:
  checks=[all(t.ray_cast((x,-.9,z),(0,1,0),1.8)[0] is None for t in trees) for x in (.72,.83,.94,1.06,1.17,1.28,1.38) for z in (.21,.45,.72,1.0,1.25,1.52,1.79,1.91)]
  assert sum(checks)==56,('Gate ray hits',sum(checks))
  print('56/56 immutable open-pose forward/gate samples; no sweep animation tested')
 else:
  for x,y in ((-.34,.03),(.93,.23)):
   assert any(t.ray_cast((x,y,1.8),(0,0,-1),1.8)[0] is not None for t in trees)
  print('2/2 full canonical barrier footprints represented')
 print('GATE46_REIMPORT',f.name,ts,lo,hi,imgs)
