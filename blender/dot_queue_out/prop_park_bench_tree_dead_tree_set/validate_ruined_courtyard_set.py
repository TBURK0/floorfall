import bpy,os,math,json
from pathlib import Path
r=Path(os.getcwd()); rr={a['tag']:a for a in json.loads((r/'manifest.json').read_text())}
for f in sorted(r.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(f),global_scale=1)
 s=bpy.context.scene;obs=[o for o in s.objects if o.type=='MESH'];assert len(obs)==4 and not any(o.type=='LIGHT' for o in s.objects)
 p=[];ts=[]
 for o in obs:
  m=o.data;m.calc_loop_triangles();ts.append(len(m.loop_triangles));u=m.uv_layers.active.data
  for t in m.loop_triangles:
   a,b,c=[u[i].uv for i in t.loops];v=b-a;w=c-a
   assert all(math.isfinite(q) for q in (*a,*b,*c))
   assert abs(v.x*w.y-v.y*w.x)>1e-11,(o.name,t.index)
  p += [o.matrix_world@v.co for v in m.vertices]
 assert 5000<=sum(ts)<30000,ts
 lo=[min(v[k] for v in p) for k in range(3)];hi=[max(v[k] for v in p) for k in range(3)]
 assert -.055<lo[2]<.027 and (1.9<hi[2]<3.6 if f.name.startswith('A_') else .37<hi[2]<1.1),(lo,hi)
 imgs=[]
 for im in bpy.data.images:
  if im.source=='FILE':
   assert Path(bpy.path.abspath(im.filepath)).is_file() and list(im.size)==[2048,2048],im.name
   if 'albedo' not in im.name:assert im.colorspace_settings.name=='Non-Color',im.name
   imgs.append(im.name)
 assert len(set(Path(bpy.path.abspath(i.filepath)).name for i in bpy.data.images if i.source=='FILE'))>=12,imgs
 for mt in bpy.data.materials:
  if not mt.node_tree:continue
  for lk in mt.node_tree.links:
   if lk.from_node.type=='TEX_IMAGE' and lk.to_socket.name=='Base Color':assert lk.from_node.image.colorspace_settings.name=='sRGB',mt.name
 assert rr[f.stem]['leaf_count']>12
 print('PARK47_REIMPORT',f.name,ts,lo,hi,rr[f.stem]['leaf_count'],'geometrical blades, no fixtures',imgs)
