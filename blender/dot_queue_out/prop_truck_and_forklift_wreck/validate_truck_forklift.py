import bpy,math,os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(os.getcwd())
for f in sorted(p.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(f),global_scale=1)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(obs)==2
 pts=[];counts=[];trees=[]
 for o in obs:
  m=o.data;m.calc_loop_triangles(); counts.append(len(m.loop_triangles));u=m.uv_layers.active.data
  for t in m.loop_triangles:
   a,b,c=[u[i].uv for i in t.loops];v=b-a;w=c-a
   assert all(math.isfinite(q) for q in (*a,*b,*c))
   assert abs(v.x*w.y-v.y*w.x)>1.e-11
  pp=[o.matrix_world@v.co for v in m.vertices];pts+=pp
  trees.append(BVHTree.FromPolygons(pp,[t.vertices for t in m.polygons]))
 assert 5000<=sum(counts)<=30000,counts
 lo=[min(v[j] for v in pts) for j in range(3)];hi=[max(v[j] for v in pts) for j in range(3)]
 assert -.01<=lo[2]<=.025 and 2.4<hi[2]<3.7,(lo,hi)
 imgs=[]
 for im in bpy.data.images:
  if im.source=='FILE':
   assert Path(bpy.path.abspath(im.filepath)).is_file() and list(im.size)==[2048,2048],im.name
   assert (im.colorspace_settings.name=='Non-Color')==('albedo' not in im.name)
   imgs.append(im.name)
 assert len(imgs)>=6,len(imgs)
 typ='A_' in f.name
 shots=[(-.6,-.3,0,.3,.6), (1.35,1.55,1.8,2.12)]
 if typ:
  clearance=[sum(t.ray_cast((x,4.1,z),(0,-1,0),.85)[0] is None for t in trees)==2 for x in shots[0] for z in shots[1]]
  assert sum(clearance)>=15, ('short rear loading opening',sum(clearance))
  print('Rear entry clearance short samples:',sum(clearance),'/',len(clearance))
 else:
  sample=[tuple(t.ray_cast((x,y,1), (0,0,-1),1.1)[0] is not None for t in trees) for x in (-.54,.54) for y in (-.42,1)]
  assert all(q[1] for q in sample),sample
  print('4 mesh hub/tread assembly ground-vertical probe hits',sample)
 print('WRECK39_REIMPORT',f.name,counts,lo,hi,imgs)
