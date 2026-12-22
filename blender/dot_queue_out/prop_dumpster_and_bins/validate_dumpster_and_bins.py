import bpy,math,os,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
root=Path(os.getcwd())
for f in sorted(root.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(f),global_scale=1)
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(obs)==3
 pts=[];ts=[];trees={}
 for o in obs:
  m=o.data;m.calc_loop_triangles();ts.append(len(m.loop_triangles));u=m.uv_layers.active.data
  for t in m.loop_triangles:
   a,b,c=[u[i].uv for i in t.loops];v=b-a;w=c-a
   assert all(math.isfinite(x) for x in (*a,*b,*c))
   assert abs(v.x*w.y-v.y*w.x)>1e-11,(o.name,t.index)
  pp=[o.matrix_world@v.co for v in m.vertices];pts+=pp
  trees[o.name]=BVHTree.FromPolygons(pp,[t.vertices for t in m.polygons])
 assert 5000<=sum(ts)<30000,(f.name,ts)
 lo=[min(v[k] for v in pts) for k in range(3)];hi=[max(v[k] for v in pts) for k in range(3)]
 assert -.025<lo[2]<.022 and .87<hi[2]<2.1,(lo,hi)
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
 if f.name.startswith('A_'):
  tree=next(t for k,t in trees.items() if 'dumpster shell' in k); hits=[]
  for x in (-.42,-.15,.15,.42):
   for y in (-.31,-.16,0):
    p=tree.ray_cast((x,y,1.80),(0,0,-1),1.8)[0]
    assert p is not None and .26<p.z<.35,p
    hits.append(round(p.z,3))
  print('Real open shell floor: 12/12 direct vertical samples',hits)
 else:
  tree=next(t for k,t in trees.items() if 'two metal bin outlines' in k)
  for x,y in ((-.62,.11),(.52,-.10)):
   p=tree.ray_cast((x,y,1.80),(0,0,-1),1.8)[0]
   assert p is not None and p.z<.40,(x,y,p)
  print('2/2 actual round-bin cavity positions')
 print('WASTE45_REIMPORT',f.name,ts,lo,hi,imgs)
