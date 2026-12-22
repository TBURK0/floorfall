import bpy,math,os,json
from pathlib import Path
root=Path(os.getcwd())
for f in sorted(root.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(f),global_scale=1)
 s=bpy.context.scene;obs=[o for o in s.objects if o.type=='MESH'];assert len(obs)==2 and not any(o.type=='LIGHT' for o in s.objects)
 pts=[];ts=[]
 for o in obs:
  m=o.data;m.calc_loop_triangles();ts.append(len(m.loop_triangles));u=m.uv_layers.active.data
  for t in m.loop_triangles:
   a,b,c=[u[i].uv for i in t.loops];v=b-a;w=c-a
   assert all(math.isfinite(x) for x in (*a,*b,*c))
   assert abs(v.x*w.y-v.y*w.x)>1e-11,(o.name,t.index)
  pts += [o.matrix_world@v.co for v in m.vertices]
 assert 5000<=sum(ts)<=30000,(f.name,ts)
 lo=[min(q[k] for q in pts) for k in range(3)];hi=[max(q[k] for q in pts) for k in range(3)]
 assert -.015<=lo[2]<=.025 and 3.2<hi[2]<4.2,(lo,hi)
 imgs=[]
 for im in bpy.data.images:
  if im.source=='FILE':
   assert Path(bpy.path.abspath(im.filepath)).is_file() and list(im.size)==[2048,2048],im.name
   if 'albedo' not in im.name:assert im.colorspace_settings.name=='Non-Color',im.name
   imgs.append(im.name)
 assert len(imgs)>=6,imgs
 for mt in bpy.data.materials:
  if not mt.node_tree:continue
  for node in mt.node_tree.nodes:
   if node.type=='BSDF_PRINCIPLED':assert node.inputs['Emission Strength'].default_value==0,mt.name
  for lk in mt.node_tree.links:
   if lk.from_node.type=='TEX_IMAGE' and lk.to_socket.name=='Base Color':assert lk.from_node.image.colorspace_settings.name=='sRGB',mt.name
 print('STREETLIGHT44_REIMPORT',f.name,ts,lo,hi,'No light objects; zero emissive materials',imgs)
