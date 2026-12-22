"""Exact standalone Signal Core modular package. No render. Separate authorization required."""
import ast,hashlib,runpy,sys
from pathlib import Path
p=Path(__file__).resolve().parent
src=p.parent/'candidate_broken_lens_signal_exact_camera_proof'/'audit_signal_core_camera_proof.py'
receipt=src.parent/'QA_NATIVE_PREFLIGHT.json'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='4b2f0c3a514e7f0f916c4aef6fa883876e42d7cd6b4480a73394d6a579665263'
assert hashlib.sha256(receipt.read_bytes()).hexdigest()=='209a2568080fbf015ed9ed7639d9a24691b2f390d11508ff3ecedfb1a18e8f29'
argv=sys.argv[:];sys.argv=[str(src),'--source-check'];s=runpy.run_path(str(src))['s'];sys.argv=argv
s+="""
# All actual native camera, supports, geoUV, route/LOD gates have passed above.
# Role-faithful PBR channel conversion for FBX, direct source sRGB maps retained.
import numpy as np,shutil
assert sum(counts.values())==495681 and max(counts.values())==14500
pack=p/'textures';pack.mkdir(exist_ok=False);copies={};image_info={};derived={};role_proof={}
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def sourceinfo(im):
 if im in image_info:return image_info[im]
 f=Path(bpy.path.abspath(im.filepath)).resolve();rel=f.relative_to(q.parent).as_posix()
 assert rel in DIRECT_PINS and sha(f)==DIRECT_PINS[rel],rel
 row={'source':rel,'sha256':DIRECT_PINS[rel],'colorspace':im.colorspace_settings.name,'dimensions':list(im.size)}
 image_info[im]=row;return row
def direct_sidecar(im):
 row=sourceinfo(im);h=row['sha256']
 if h not in copies:
  f=q.parent/row['source'];target=pack/(f.stem+'_'+h[:10]+f.suffix.lower())
  shutil.copy2(f,target);assert sha(target)==h
  copies[h]={'file':target.name,'sha256':h,'source':row['source'],'colorspace':row['colorspace'],'dimensions':row['dimensions']}
 return copies[h]
def sample_image(im):
 # Blender decodes sRGB to scene-linear for color samples; Non-Color raw ARM/normal
 # retains source channel values. Base Color direct file remains sRGB, factor1 (no double gamma).
 row=sourceinfo(im);pixels=np.empty(im.size[0]*im.size[1]*4,dtype=np.float32)
 im.pixels.foreach_get(pixels);return pixels.reshape((-1,4)),row
def scalar_socket(inp):
 if not inp.is_linked:return float(inp.default_value),{'constant':float(inp.default_value)}
 assert len(inp.links)==1
 out=inp.links[0].from_socket;n=inp.links[0].from_node
 if n.type=='TEX_IMAGE':
  pix,row=sample_image(n.image)
  if out.name=='Alpha':a=pix[:,3]
  elif out.name=='Color':
   # Scalar RGB-to-value conversion in scene-linear; direct grayscale textures
   # are unchanged and never routed through this math for color maps.
   a=pix[:,0]*.2126+pix[:,1]*.7152+pix[:,2]*.0722
  else:raise AssertionError((n.type,out.name))
  return a,{'image':row,'channel':out.name}
 if n.type=='SEPARATE_COLOR':
  assert len(n.inputs[0].links)==1
  node=n.inputs[0].links[0].from_node;assert node.type=='TEX_IMAGE'
  pix,row=sample_image(node.image);index={'Red':0,'Green':1,'Blue':2}[out.name]
  assert row['colorspace']=='Non-Color'
  return pix[:,index],{'image':row,'channel':out.name}
 if n.type=='MATH':
  a,pa=scalar_socket(n.inputs[0]);b,pb=scalar_socket(n.inputs[1]);operation=n.operation
  if operation=='MULTIPLY':v=a*b
  elif operation=='SUBTRACT':v=a-b
  elif operation=='LESS_THAN':v=np.asarray(a<b,dtype=np.float32)
  else:raise AssertionError(('unsupported actual scalar math',operation))
  return v,{'operation':operation,'inputs':[pa,pb]}
 raise AssertionError(('unsupported actual scalar shader node',n.type))
def first_image(proof):
 if 'image' in proof:return proof['image']
 for v in proof.get('inputs',[]):
  r=first_image(v)
  if r:return r
 return None
def scalar_texture(a,proof,key):
 a=np.asarray(a,dtype=np.float32);lo=float(a.min());hi=float(a.max())
 if hi-lo<1e-7:return None,{'constant':lo,'source_expression':proof}
 src0=first_image(proof);assert src0 and int(np.prod(src0['dimensions']))==a.size
 sig=hashlib.sha256((json.dumps(proof,sort_keys=True)+key).encode()).hexdigest()
 if sig in derived:return derived[sig][0],derived[sig][1]
 name=Path(src0['source']).stem+'_'+key.lower()+'_'+sig[:10];im=bpy.data.images.new(name,width=src0['dimensions'][0],height=src0['dimensions'][1],alpha=False,float_buffer=False)
 im.colorspace_settings.name='Non-Color'
 data=np.ones((a.size,4),dtype=np.float32);data[:,:3]=a[:,None]
 im.pixels.foreach_set(data.ravel());im.filepath_raw=str(pack/(name+'.png'));im.file_format='PNG';im.save()
 im.reload();test=np.empty_like(data.ravel());im.pixels.foreach_get(test)
 maxerr=float(np.max(np.abs(test.reshape((-1,4))[:,0]-a)));assert maxerr<=.006,(key,maxerr)
 proofrow={'file':Path(im.filepath).name,'sha256':sha(Path(im.filepath)),'source_expression':proof,'range':[lo,hi],'max_quantization_error':maxerr,'colorspace':'Non-Color','dimensions':src0['dimensions']}
 derived[sig]=(im,proofrow);return im,proofrow
core_mats={m for o in asset_meshes for m in o.data.materials if m}
for mat in sorted(core_mats,key=lambda m:m.name):
 nt=mat.node_tree;assert nt;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');row={}
 # All actual Base Color links were unmodified direct source image or scalar. Raw glTF
 # baseColorFactor RGB=(1,1,1) for every added donor. No fabricated or gamma-multiplied tint.
 for key in ('Base Color','Normal'):
  socket=bs.inputs[key]
  if not socket.is_linked:
   v=socket.default_value;row[key]={'constant':list(v) if hasattr(v,'__len__') else float(v)};continue
  node=socket.links[0].from_node;out=socket.links[0].from_socket
  if key=='Normal' and node.type=='BUMP':
   assert mat.name=='Shallow standing runoff'
   row[key]={'native_procedural_only':True,'source':'authored local wet bump; not falsely identified as source texture'}
   continue
  if key=='Normal':
   assert node.type=='NORMAL_MAP';strength=float(node.inputs['Strength'].default_value);node=node.inputs['Color'].links[0].from_node
  else:strength=None
  assert node.type=='TEX_IMAGE' and node.image,(mat.name,key,node.type)
  p0=direct_sidecar(node.image);row[key]={'file':p0['file'],'sha256':p0['sha256'],'source':p0['source'],'colorspace':p0['colorspace'],'dimensions':p0['dimensions']}
  if key=='Base Color':
   assert p0['colorspace']=='sRGB';row[key]['linear_tint_factor']=[1.,1.,1.];row[key]['source_alpha']='implicit1_or_actual_source_alpha_role'
  else:assert p0['colorspace']=='Non-Color';row[key]['strength']=strength
 for key in ['Roughness','Metallic','Alpha']:
  socket=bs.inputs[key]
  if not socket.is_linked:
   row[key]={'constant':float(socket.default_value)};continue
  node=socket.links[0].from_node;out=socket.links[0].from_socket
  if node.type=='TEX_IMAGE' and out.name=='Color' and key!='Alpha':
   p0=direct_sidecar(node.image);assert p0['colorspace']=='Non-Color';row[key]={'file':p0['file'],'sha256':p0['sha256'],'source':p0['source'],'colorspace':p0['colorspace'],'dimensions':p0['dimensions']};continue
  value,proof=scalar_socket(socket);im,desc=scalar_texture(value,proof,key)
  for l in list(socket.links):nt.links.remove(l)
  if im is None:socket.default_value=desc['constant']
  else:
   tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;nt.links.new(tx.outputs['Color'],socket)
  row[key]=desc
 role_proof[mat.name]=row
# Replace direct texture references by hash-deduplicated packaged copies. Source maps used only
# in detached upstream glTF nodes are no longer required by the actual rendering graph.
for mat in bpy.data.materials:
 if not mat.node_tree:continue
 nt=mat.node_tree;roots=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'];alive=set()
 def walk(n):
  if n in alive:return
  alive.add(n)
  for inp in n.inputs:
   for l in inp.links:walk(l.from_node)
 for n in roots:walk(n)
 for no in list(nt.nodes):
  if no.type=='TEX_IMAGE' and no.image:
   if no not in alive:nt.nodes.remove(no);continue
   im=no.image
   if Path(bpy.path.abspath(im.filepath)).resolve().parent==pack.resolve():continue
   side=direct_sidecar(im)
# Remap shared images only after evaluating all actual source channels.
for im,row in image_info.items():
 h=row['sha256']
 if h in copies:im.filepath=str(pack/copies[h]['file']);im.reload()
# Package receipt per actual object/slot, independent FBX importer checks linked channel semantics.
manifest['native_preflight_sha256']='209a2568080fbf015ed9ed7639d9a24691b2f390d11508ff3ecedfb1a18e8f29'
manifest['triangles_by_object']=counts;manifest['geometry_groups']={k:[o.name for o in oo] for k,oo in groups.items() if k!='stage'}
manifest['actual_donor_instances']=donor_instances;manifest['source_lod_receipts']=lod_receipts;manifest['material_roles']=role_proof
manifest['object_materials']={o.name:[m.name if m else None for m in o.data.materials] for o in asset_meshes}
manifest['sidecars']=list(copies.values())+[v[1] for v in derived.values()]
manifest['actual_camera_views']=[list(v) for v in views]
manifest['new_practicals']=[a for a in lights if a['name'] in {o.name for o in asset_meshes}]
manifest['candidate_status']='EXACT files pending independent FBX QA and modular visual review; never hero signoff'
for role0 in ['shell','interior']:
 oo=[o for k,v in groups.items() if ((k.startswith('shell') if role0=='shell' else k.startswith('inside')) and k!='stage') for o in v]
 assert oo
 bpy.ops.object.select_all(action='DESELECT')
 for o in oo:o.select_set(True)
 bpy.context.view_layer.objects.active=oo[0]
 bpy.ops.export_scene.fbx(filepath=str(p/('broken_lens_signal_'+role0+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',apply_unit_scale=True)
(p/'manifest.json').write_text(json.dumps(manifest,indent=2))
for im in bpy.data.images:
 if im.filepath and Path(bpy.path.abspath(im.filepath)).resolve().parent==pack.resolve():im.filepath='//textures/'+Path(im.filepath).name
bpy.ops.wm.save_as_mainfile(filepath=str(p/'broken_lens_signal_modular_master.blend'))
print('EXACT SOURCE PACKAGE WRITTEN; independent fresh FBX QA pending',len(copies),len(derived),sum(counts.values()),flush=True)
"""
ast.parse(s)
if '--source-check' in sys.argv:print('Exact standalone export source AST valid')
else:
 assert '--execute-reviewed-exact-export' in sys.argv
 exec(compile(s,str(src),'exec'),{'__file__':__file__,'__name__':'__main__'})

