import bpy,math,os,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
root=Path(os.getcwd())
rr={a['tag']:a for a in json.loads((root/'manifest.json').read_text())}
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
  p=[o.matrix_world@v.co for v in m.vertices];pts+=p
  trees[o.name]=BVHTree.FromPolygons(p,[face.vertices for face in m.polygons])
 assert 5000<=sum(ts)<30000,ts
 lo=[min(v[j] for v in pts) for j in range(3)];hi=[max(v[j] for v in pts) for j in range(3)]
 assert -.055<lo[2]<.014 and .14<hi[2]<.55,(lo,hi)
 o=next(t for k,t in trees.items() if 'aggregate' in k); positives=0
 for x in (-.35,-.20,0,.20,.35):
  for y in (-.21,0,.21):
   p=o.ray_cast((x,y,.60),(0,0,-1),.75)[0];positives+=p is not None
 assert positives==15,positives
 imgs=[]
 for im in bpy.data.images:
  if im.source=='FILE':
   assert Path(bpy.path.abspath(im.filepath)).is_file() and list(im.size)==[2048,2048],im.name
   if 'albedo' not in im.name:assert im.colorspace_settings.name=='Non-Color',im.name
   imgs.append(im.name)
 assert len(imgs)>=9
 for mt in bpy.data.materials:
  if not mt.node_tree:continue
  for lk in mt.node_tree.links:
   if lk.from_node.type=='TEX_IMAGE' and lk.to_socket.name=='Base Color':assert lk.from_node.image.colorspace_settings.name=='sRGB',mt.name
 print('DEBRIS43_REIMPORT',f.name,ts,lo,hi,'aggregate support',positives,'/15',rr[f.stem]['intact_edge_panel_count'],'torn tile forms',imgs)
