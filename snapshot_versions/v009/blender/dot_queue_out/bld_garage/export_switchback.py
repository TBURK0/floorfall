"""Build approved R2 exact geometry, preserve real donor UV and split PBR channels; no context in asset exports."""
import bpy,bmesh,json,math,shutil,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;R=P/'textures';assert not R.exists();R.mkdir()
a=P/'build_switchback_garage.py';g={'__file__':str(a)};exec(compile(a.read_text(encoding='utf-8-sig'),str(a),'exec'),g)
s=g['s'];roles=g['roles'];manifest=g['manifest_draft'];M=g['M']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
local={};sources={};channels={}
def copy_image(im):
 path=Path(bpy.path.abspath(im.filepath))
 assert path.is_file(),(im.name,path)
 h=sha(path);name=h[:12]+'_'+path.name
 dst=R/name
 if not dst.exists():shutil.copyfile(path,dst)
 if name not in local:
  ni=bpy.data.images.load(str(dst),check_existing=True);ni.colorspace_settings.name=im.colorspace_settings.name;local[name]=ni
 sources[name]={'source_relative':str(path.relative_to(P.parents[3])) if path.is_relative_to(P.parents[3]) else str(path),'sha256':h,'size_m':list(local[name].size)}
 return local[name]
def find_image(node,seen=None):
 if seen is None:seen=set()
 if node in seen:return None
 seen.add(node)
 if node.type=='TEX_IMAGE':return node.image
 for sock in node.inputs:
  for l in sock.links:
   f=find_image(l.from_node,seen)
   if f:return f
 return None
def split_channel(im,ch):
 path=Path(bpy.path.abspath(im.filepath));assert path.is_file(),path;key=(sha(path),ch)
 if key in channels:return channels[key]
 name=key[0][:12]+'_'+('roughness' if ch==1 else 'metallic')+'.png';dst=R/name
 w,h=im.size;raw=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(raw);px=raw.reshape(-1,4);v=px[:,ch].copy()
 px[:,:3]=v[:,None];px[:,3]=1
 out=bpy.data.images.new(name,w,h,alpha=False,float_buffer=False);out.colorspace_settings.name='Non-Color';out.pixels.foreach_set(raw);out.filepath_raw=str(dst);out.file_format='PNG';out.save()
 ni=bpy.data.images.load(str(dst),check_existing=True);ni.colorspace_settings.name='Non-Color'
 channels[key]=ni;sources[name]={'source_relative':str(path.relative_to(P.parents[3])) if path.is_relative_to(P.parents[3]) else str(path),'source_sha256':key[0],'sha256':sha(dst),'channel':ch,'size_m':[w,h]}
 return ni
materials=set()
for ob in s.objects:
 if ob.type=='MESH':
  materials.update(m for m in ob.data.materials if m)
for mt in materials:
 if not mt.use_nodes:continue
 nt=mt.node_tree;bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if bs is None:continue
 for socket,ch in (('Roughness',1),('Metallic',2)):
  sk=bs.inputs[socket]
  if not sk.is_linked:continue
  source=sk.links[0].from_node
  if source.type=='TEX_IMAGE':continue
  im=find_image(source)
  if im:
   im.colorspace_settings.name='Non-Color';ni=split_channel(im,ch)
   tex=nt.nodes.new('ShaderNodeTexImage');tex.image=ni;nt.links.new(tex.outputs['Color'],sk)
 # Localize real texture files. Direct links are retained; alpha UV cutout comes from original image.
 for n in nt.nodes:
  if n.type=='TEX_IMAGE' and n.image:n.image=copy_image(n.image) if not Path(bpy.path.abspath(n.image.filepath)).is_relative_to(R) else n.image
def tri_cleanup(ob):
 bm=bmesh.new();bm.from_mesh(ob.data)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='FIXED',ngon_method='EAR_CLIP')
 dead=[f for f in bm.faces if f.calc_area()<1e-8]
 if dead:bmesh.ops.delete(bm,geom=dead,context='FACES_ONLY')
 bm.to_mesh(ob.data);bm.free();ob.data.update()
 me=ob.data
 if not me.uv_layers:me.uv_layers.new(name='Metric')
 uv=me.uv_layers.active
 for u in list(me.uv_layers):
  if u!=uv:me.uv_layers.remove(u)
 uv.name='FloorfallUV';uv.active_render=True
 rep=2.0
 for f in me.polygons:
  li=list(f.loop_indices)
  if len(li)!=3:raise RuntimeError('triangulate failed')
  aa,bb,cc=[uv.data[i].uv.copy() for i in li];delta=(bb-aa).cross(cc-aa)
  if abs(delta)<1e-12:
   a,b,c=[me.vertices[me.loops[i].vertex_index].co.copy() for i in li]
   u=(b-a).normalized();v=(b-a).cross(c-a).normalized().cross(u)
   uv.data[li[0]].uv=aa;uv.data[li[1]].uv=aa+Vector(((b-a).dot(u)/rep,0))
   uv.data[li[2]].uv=aa+Vector(((c-a).dot(u)/rep,(c-a).dot(v)/rep))
 me.calc_loop_triangles()
 return len(me.loop_triangles)
def select(obs):
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
final={}
for group,obs in roles.items():
 for ob in obs:
  if ob.type!='MESH':continue
  select([ob]);bpy.ops.object.convert(target='MESH')
  tri_cleanup(ob)
 chunks=[];cur=[];ct=0
 for ob in obs:
  if ob.type!='MESH':continue
  n=len(ob.data.loop_triangles);assert 0<n<17000,(ob.name,n)
  standalone=ob.name.startswith(('Blade_','Lantern_'))
  if standalone:
   final[ob.name]=ob;continue
  if ct+n>14500 and cur:chunks.append(cur);cur=[];ct=0
  cur.append(ob);ct+=n
 if cur:chunks.append(cur)
 for j,chunk in enumerate(chunks):
  select(chunk)
  if len(chunk)>1:bpy.ops.object.join()
  ob=bpy.context.object;ob.name=group+'_%02d'%j;n=tri_cleanup(ob)
  assert 0<n<17000,(ob.name,n);final[ob.name]=ob
# Object role names preserve standalone arbitrary sign and practical marker geometry.
for ob in final.values():
 ob.data.transform(ob.matrix_world);ob.matrix_world=Matrix.Identity(4)
tris={n:len(ob.data.loop_triangles) for n,ob in final.items()}
manifest['triangles_by_object']=tris
manifest['textures']=sources;manifest['status']='Exported R2 with direct local maps; independent QA pending'
manifest['primary_maps_2k']=sum(1 for v in sources.values() if v['size_m']==[2048,2048])
manifest['actual_donor_maps_1k']=sum(1 for v in sources.values() if v['size_m']==[1024,1024])
manifest['lights']=[dict(x,xyz=list(x['xyz'])) for x in manifest['lights']]
# Keep original filenames of separate Lamps and Blade meshes for runtime material switching.
for role in ('shell','interior'):
 obs=[ob for n,ob in final.items() if (n.startswith(('s_','Blade_')))==(role=='shell')]
 select(obs)
 bpy.ops.export_scene.fbx(filepath=str(P/('switchback_'+role+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False)
(P/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')

bpy.ops.wm.save_as_mainfile(filepath=str(P/'switchback.blend'))
print('EXPORTED_GARAGE',len(final),sum(tris.values()),max(tris.values()),manifest['primary_maps_2k'],manifest['actual_donor_maps_1k'],flush=True)


