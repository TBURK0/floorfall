import bpy,math,os
from pathlib import Path
from mathutils.bvhtree import BVHTree
root=Path(os.getcwd())
for f in sorted(root.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(f),global_scale=1)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH']; A=f.name.startswith('A_')
 assert len(obs)==(1 if A else 2),[o.name for o in obs]
 pts=[];counts=[];trees=[]
 for o in obs:
  m=o.data;m.calc_loop_triangles(); counts.append(len(m.loop_triangles));u=m.uv_layers.active.data
  for t in m.loop_triangles:
   a,b,c=[u[i].uv for i in t.loops];v=b-a;w=c-a
   assert all(math.isfinite(q) for q in (*a,*b,*c))
   assert abs(v.x*w.y-v.y*w.x)>1.e-11
  pp=[o.matrix_world@v.co for v in m.vertices];pts+=pp
  z0=min(v.z for v in pp);assert (-.036 if 'pile' in o.name else -.025)<=z0<=.06,(o.name,z0)
  trees.append(BVHTree.FromPolygons(pp,[t.vertices for t in m.polygons]))
 assert 5000<=sum(counts)<=30000,counts
 lo=[min(v[j] for v in pts) for j in range(3)];hi=[max(v[j] for v in pts) for j in range(3)]
 assert .175<hi[2]<1.12,(lo,hi)
 imgs=[]
 for im in bpy.data.images:
  if im.source=='FILE':
   assert Path(bpy.path.abspath(im.filepath)).is_file() and list(im.size)==[2048,2048],im.name
   assert (im.colorspace_settings.name=='Non-Color')==('albedo' not in im.name)
   imgs.append(im.name)
 assert len(imgs)>=6,len(imgs)
 if A:
  widths=[trees[0].ray_cast((.65,y,z),(-1,0,0),1.3)[0] is None for y in (-.267,-.192,-.117,-.042,.033,.108,.183,.258) for z in (.525,.605,.690)]
  assert any(widths), 'Basket appears solid in every sampled line'
  print('Across-basket open wire cells measured',sum(widths),'/',len(widths))
 print('CART40_REIMPORT',f.name,counts,lo,hi,imgs)
