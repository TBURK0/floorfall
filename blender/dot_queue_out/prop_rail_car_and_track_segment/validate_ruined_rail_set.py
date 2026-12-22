import bpy,os,math,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
r=Path(os.getcwd()); rr={a['tag']:a for a in json.loads((r/'manifest.json').read_text())}
for f in sorted(r.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(f),global_scale=1)
 s=bpy.context.scene;obs=[o for o in s.objects if o.type=='MESH'];assert len(obs)==3 and not any(o.type=='LIGHT' for o in s.objects)
 p=[];ts=[];trees={}
 for o in obs:
  m=o.data;m.calc_loop_triangles();ts.append(len(m.loop_triangles));u=m.uv_layers.active.data
  for t in m.loop_triangles:
   a,b,c=[u[i].uv for i in t.loops];v=b-a;w=c-a
   assert all(math.isfinite(q) for q in (*a,*b,*c))
   assert abs(v.x*w.y-v.y*w.x)>1e-11,(o.name,t.index)
  pp=[o.matrix_world@v.co for v in m.vertices];p+=pp
  trees[o.name]=BVHTree.FromPolygons(pp,[q.vertices for q in m.polygons])
 assert 5000<=sum(ts)<30000,(f.name,ts)
 lo=[min(v[k] for v in p) for k in range(3)];hi=[max(v[k] for v in p) for k in range(3)]
 assert -.022<lo[2]<.04 and 9.8<hi[1]-lo[1]<12.2,(lo,hi)
 imgs=[]
 for im in bpy.data.images:
  if im.source=='FILE':
   assert Path(bpy.path.abspath(im.filepath)).is_file() and list(im.size)==[2048,2048],im.name
   if 'albedo' not in im.name:assert im.colorspace_settings.name=='Non-Color',im.name
   imgs.append(im.name)
 assert len(imgs)>=9,imgs
 for mt in bpy.data.materials:
  if not mt.node_tree:continue
  for n in mt.node_tree.nodes:
   if n.type=='BSDF_PRINCIPLED':assert n.inputs['Emission Strength'].default_value==0,mt.name
  for lk in mt.node_tree.links:
   if lk.from_node.type=='TEX_IMAGE' and lk.to_socket.name=='Base Color':assert lk.from_node.image.colorspace_settings.name=='sRGB',mt.name
 T=next(t for k,t in trees.items() if k.startswith('Solid rail'))
 A=f.name.startswith('A_');z=.309 if A else 1.229
 tracks=[]
 for x in (-.715,.715):
  for y in (-4.70,-2.4,0,2.4,4.70):
   q=T.ray_cast((x,y,z+.40),(0,0,-1),1)[0]
   assert q is not None and abs(q.z-z)<.05,(x,y,q)
   tracks.append(q.z)
 assert len(tracks)==10
 if not A:
  assert all(T.ray_cast((0,y,.62),(0,0,-1),.8)[0] is not None for y in (-3.78,3.78))
  print('2/2 physical pier positions have a lower grounded support surface')
 if A:
  floor=rr[f.stem]['floor_reference']
  values=[all(t.ray_cast((1.72,y,floor+z),( -1,0,0),1.56)[0] is None for t in trees.values()) for y in (-.40,-.22,0,.22,.40) for z in (.22,.45,.75,1.05,1.35,1.65,1.91)]
  assert sum(values)==35,('entry passage blocked',sum(values))
  print('35/35 clear aperture rays to interior center; no traversal physics')
 print('RAIL48_REIMPORT',f.name,ts,lo,hi,'10/10 rail top support positions',imgs)
