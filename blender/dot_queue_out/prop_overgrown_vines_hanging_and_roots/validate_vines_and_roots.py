import bpy,math,os,json
from pathlib import Path
root=Path(os.getcwd())
rr={x['tag']:x for x in json.loads((root/'manifest.json').read_text())}
for f in sorted(root.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(f),global_scale=1)
 s=bpy.context.scene;obs=[o for o in s.objects if o.type=='MESH']; assert len(obs)==2
 assert any('ivy' in o.name for o in obs)
 pts=[];ts=[]
 for o in obs:
  m=o.data;m.calc_loop_triangles();ts.append(len(m.loop_triangles));u=m.uv_layers.active.data
  for t in m.loop_triangles:
   a,b,c=[u[i].uv for i in t.loops];v=b-a;w=c-a;assert all(math.isfinite(x) for x in (*a,*b,*c))
   assert abs(v.x*w.y-v.y*w.x)>1e-11,(o.name,t.index)
  pts += [o.matrix_world@v.co for v in m.vertices]
 assert 5000<=sum(ts)<30000,(f.name,ts)
 lo=[min(q[k] for q in pts) for k in range(3)];hi=[max(q[k] for q in pts) for k in range(3)]
 d=rr[f.stem]
 if f.name.startswith('A_'):
  assert len(d['mount_anchors_m'])==9 and all(2.9<p[2]<3.1 for p in d['mount_anchors_m'])
  assert hi[2]>3 and lo[2]<.5 and d['leaf_count']>=45
 else:
  assert -.11<lo[2]<.04 and hi[2]<.70 and d['leaf_count']>=22
 imgs=[]
 for im in bpy.data.images:
  if im.source=='FILE':
   assert Path(bpy.path.abspath(im.filepath)).is_file() and list(im.size)==[2048,2048],im.name
   if 'albedo' not in im.name: assert im.colorspace_settings.name=='Non-Color',im.name
   imgs.append(im.name)
 for mt in bpy.data.materials:
  if not mt.node_tree: continue
  for link in mt.node_tree.links:
   if link.from_node.type=='TEX_IMAGE' and link.to_socket.name=='Base Color': assert link.from_node.image.colorspace_settings.name=='sRGB',mt.name
 assert len(imgs)>=6 and any('ivy' in x for x in imgs)
 print('VINE42_REIMPORT',f.name,ts,lo,hi,d['leaf_count'],'leaf blades',len(d['mount_anchors_m']),'ledge anchors',imgs)
