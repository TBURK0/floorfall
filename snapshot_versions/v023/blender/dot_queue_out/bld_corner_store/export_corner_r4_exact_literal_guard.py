"""Corner R4 exact source serialization only. No renders, source/geometry changes."""
import bpy,hashlib,json,math,shutil,sys,numpy as np
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent;D=P.parent/'candidate_sump_lantern_market_r4_exact_path_diagnostic';SRC=P.parent/'candidate_sump_lantern_market_r4_supported_crate_source'
assert '--corner-r4-exact-literal-guard' in sys.argv
assert hashlib.sha256((D/'FROZEN_EXACT_SIDECARS.json').read_bytes()).hexdigest()=='2e24594db1ad3956bb39cda9a95395d8284ebe1494a0ad790bef02f59bdc222c'
assert hashlib.sha256((D/'EXACT_PATH_DIAGNOSTIC_ACTUAL.json').read_bytes()).hexdigest()=='ac18d5cb6e3010cc223839edac15177361f7b107aeb17a8c17596bc8967f085f'
frozen=json.loads((D/'FROZEN_EXACT_SIDECARS.json').read_text())['files'];assert len(frozen)==57
hashfile=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
pins={'source_sump_lantern_market_r4_supported_crate.py':'f6fc8296dd0138ea5e5a5b718eeb62996a7b2059e8a747c32b16c9069ac6731d','PRE_EXPORT_R4_SUPPORTED_CRATE_ACTUAL.json':'9a12e57d698804046da9adff2f00ae213f11faf631f192fddd73c819a9a10593','preflight_sump_lantern_market_r4_supported_crate.py':'fe6d10b5cefb476c626f1f760c305de6a70bdda4d1e0b4605f0ddd91f4932c8b'}
assert all(hashfile(SRC/k)==v for k,v in pins.items()) and shutil.disk_usage(P).free>11.2*2**30
assert not any((P/n).exists() for n in ('corner_store_shell.fbx','corner_store_interior.fbx','corner_store_native.blend','manifest.json'))
q=json.loads((SRC/'PRE_EXPORT_R4_SUPPORTED_CRATE_ACTUAL.json').read_text());assert q['pass'] and q['source_evaluated_triangles']==476590 and q['mesh_objects']==3219
source=SRC/'source_sump_lantern_market_r4_supported_crate.py';g={'__file__':str(source)}
exec(compile(source.read_text(encoding='utf8').split('# Context only: authentic geometry')[0],str(source),'exec'),g)
sc=g['sc'];groups=g['groups'];prod=[(role,o) for (role,tag),obs in groups.items() for o in obs]
assert len(prod)==3219 and len({o.name for _,o in prod})==3219
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
audit={};used=set();allmats=set();rolecount=Counter()
for role,o in prod:
 me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);me.calc_loop_triangles()
 v=[o.matrix_world@p.co for p in me.vertices];u=me.uv_layers.active;assert u is not None
 for t in me.loop_triangles:
  a,b,c=[v[i] for i in t.vertices];assert (b-a).cross(c-a).length>=1e-11,(o.name,'source geometry')
  a,b,c=[u.data[i].uv for i in t.loops];d=b-a;e=c-a;assert abs(d.x*e.y-d.y*e.x)>=1e-12 and all(math.isfinite(x) for a0 in (a,b,c) for x in a0),(o.name,'source UV')
 n=len(me.loop_triangles);assert 0<n<=17000;rolecount[role]+=n
 sl=Counter(t.material_index for t in me.loop_triangles);assert all(me.materials[i] for i in sl)
 names={me.materials[i].name for i in sl};used.update(me.materials[i] for i in sl);allmats.update(m for m in me.materials if m)
 cs=Counter()
 for i,k in sl.items():cs[me.materials[i].name]+=k
 audit[o.name]={'role':role,'triangles':n,'bounds':[[min(p[i] for p in v) for i in range(3)],[max(p[i] for p in v) for i in range(3)]],'material_tri_counts':dict(cs)}
 for m in list(o.modifiers):o.modifiers.remove(m)
 o.data=me
assert dict(rolecount)=={'shell':206875,'interior':269715} and max(x['triangles'] for x in audit.values())==12347
assert {m.name for m in allmats}==set(q['source_channel_roles'])
# Preserve uniquely named raw source payload bytes, and losslessly separate actual non-color ARM channels.
maps={};byhash={};direct_images={};derivatives={};bindings={};constants={};math_receipts=[];source_graphs=q['source_channel_roles']
def raw_local(im,expected):
 src=Path(bpy.path.abspath(im.filepath)).resolve();g['pinned'](src);h=hashfile(src)
 assert h==expected['sha256'] and src.relative_to(g['REPO']).as_posix()==expected['source'] and list(im.size)==[2048,2048]
 if h in byhash:return byhash[h]
 name=h[:12]+'_'+src.name;f=P/name
 assert name in frozen and f.is_file() and frozen[name]['sha256']==h and f.stat().st_size==frozen[name]['bytes'] and hashfile(f)==h
 assert frozen[name]['kind']=='exact_verified_original_source_sha';maps[name]={'sha256':h,'bytes':f.stat().st_size,'kind':'unchanged_verified_source','dimensions':[2048,2048],'source':expected['source'],'source_sha256':h};byhash[h]=name
 return name
def image_local(name,cs):
 key=(name,cs)
 if key not in direct_images:
  im=bpy.data.images.load(str(P/name),check_existing=True);im.colorspace_settings.name=cs;assert list(im.size)==[2048,2048];direct_images[key]=im
 return direct_images[key]
def pixels(im):
 a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);return a.reshape(-1,4)
def split_arm(im,rawname,ch):
 key=(rawname,ch)
 if key in derivatives:return derivatives[key]
 assert im.colorspace_settings.name=='Non-Color'
 col=1 if ch=='Roughness' else 2;src=pixels(im)[:,col:col+1].copy();a=np.ones((2048*2048,4),np.float32);a[:,:3]=src
 nm=maps[rawname]['sha256'][:12]+'_arm_'+('roughness_g' if col==1 else 'metallic_b')+'.png';f=P/nm
 assert nm in frozen and frozen[nm]['kind']=='historical_derived_ARM_pixel_validation_required' and f.is_file() and hashfile(f)==frozen[nm]['sha256'] and f.stat().st_size==frozen[nm]['bytes']
 dec=bpy.data.images.load(str(f),check_existing=False);dec.colorspace_settings.name='Non-Color';actual=pixels(dec)
 err=np.abs(actual[:,:3]-a[:,:3]);mx=float(err.max());p99=float(np.quantile(err,.99));assert mx<=.0041,(nm,mx,p99)
 maps[nm]={'sha256':hashfile(f),'bytes':f.stat().st_size,'kind':'exact_noncolor_ARM_split','dimensions':[2048,2048],'source_raw_local':rawname,'source_sha256':maps[rawname]['sha256'],'channel_index':col,'decoded_max_abs':mx,'decoded_p99_abs':p99}
 derivatives[key]=(nm,dec);return nm,dec
def get_const(x):
 v=x.default_value
 try:return list(v)
 except TypeError:return float(v)
for mat in sorted(allmats,key=lambda m:m.name):
 nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');want=source_graphs[mat.name];rec={};c={}
 for ch in ('Base Color','Normal','Roughness','Metallic','Alpha'):
  inp=bs.inputs[ch]
  if ch not in want:
   assert not inp.is_linked,(mat.name,ch,'unexpected source link')
   if ch!='Normal':c[ch]=get_const(inp)
   continue
  ex=want[ch];lk=inp.links[0];node=lk.from_node
  if ch=='Normal':
   assert node.type=='NORMAL_MAP'
   if 'neutral' in ex:
    assert not node.inputs['Color'].is_linked and node.inputs['Strength'].default_value==0
    nt.links.remove(lk);c['NeutralNormalSource']=ex;continue
   c['NormalStrength']=get_const(node.inputs['Strength']);lk=node.inputs['Color'].links[0];socket=node.inputs['Color'];node=lk.from_node
  else:socket=inp
  if node.type in ('SEPARATE_COLOR','SEPRGB'):
   assert ch in ('Roughness','Metallic') and lk.from_socket.name in (('Green','G') if ch=='Roughness' else ('Blue','B'))
   img=node.inputs[0].links[0].from_node.image;rn=raw_local(img,ex);name,im=split_arm(img,rn,ch)
  else:
   assert node.type=='TEX_IMAGE';img=node.image;name=raw_local(img,ex);im=image_local(name,'sRGB' if ch=='Base Color' else 'Non-Color')
  for link in list(socket.links):nt.links.remove(link)
  new=nt.nodes.new('ShaderNodeTexImage');new.image=im;nt.links.new(new.outputs['Color'],socket)
  rec[ch]=name;math_receipts.append({'material':mat.name,'channel':ch,'source_sha256':ex['sha256'],'file':name,'kind':maps[name]['kind']})
 # Exact native scalar/emission state; FBX transfer scalar differences are reported separately.
 for ch in ('Emission Color','Emission Strength'):c[ch]=get_const(bs.inputs[ch])
 # Remove discarded source nodes, including unused glTF AO and packed texture helpers.
 seen=set()
 def walk(n):
  if n in seen:return
  seen.add(n)
  for i in n.inputs:
   for l in i.links:walk(l.from_node)
 for n in nt.nodes:
  if n.type=='OUTPUT_MATERIAL':walk(n)
 for n in list(nt.nodes):
  if n not in seen and n.type in {'TEX_IMAGE','SEPARATE_COLOR','SEPRGB','MATH','GROUP'}:nt.nodes.remove(n)
 bindings[mat.name]=rec;constants[mat.name]=c
native_bound={x for d in bindings.values() for x in d.values()};face_used_materials=sorted(m.name for m in used);bound={x for n,d in bindings.items() if n in face_used_materials for x in d.values()}
assert len(bindings)==30 and len(math_receipts)==sum('source' in v for a in source_graphs.values() for v in a.values())
# Verify every direct/derived source map is physically present; unbound packed raw inputs retained as provenance only.
assert all(hashfile(P/n)==v['sha256'] for n,v in maps.items())
for role,o in prod:
 for s in o.material_slots:
  if s.material is not None:assert s.material in used or s.material.name not in audit[o.name]['material_tri_counts']
# Diagnostic only. Reproduce the original native-link predicate with full evidence, then test corrected strict guard.
# All generated source sidecars were reused and reverified; no new map, blend, FBX or canonical output.
initial_paths={im.name:im.filepath for im in bpy.data.images if im.filepath}
for im in bpy.data.images:
 name=Path(bpy.path.abspath(im.filepath)).name if im.filepath else ''
 if name in maps:im.filepath='//'+name
rows=[];bad=[];legacy_bad=[];fixed=[]
for mat in sorted(allmats,key=lambda a:a.name):
 nt=mat.node_tree;reachable=set()
 def walk(n):
  if n in reachable:return
  reachable.add(n)
  for i in n.inputs:
   for l in i.links:walk(l.from_node)
 for n in nt.nodes:
  if n.type=='OUTPUT_MATERIAL':walk(n)
 for node in nt.nodes:
  if node.type!='TEX_IMAGE' or not node.image:continue
  im=node.image;raw=im.filepath;legacy=raw.startswith('//') and Path(raw).name in native_bound
  if not legacy:legacy_bad.append([mat.name,node.name,im.name,raw])
  # Do not pass a Blender // pseudo-URI through Windows Path until the relative prefix is stripped.
  literal_name=raw[2:] if raw.startswith('//') else None
  literal_clean=bool(literal_name and '/' not in literal_name and '\\' not in literal_name and literal_name not in ('.','..'))
  abs_explicit=Path(bpy.path.abspath(raw,start=str(P))).resolve() if raw else None
  abs_default=Path(bpy.path.abspath(raw)).resolve() if raw else None
  membership_name=literal_name if literal_clean else (abs_explicit.name if abs_explicit and abs_explicit.parent==P.resolve() else None)
  membership=bool(membership_name and membership_name in native_bound and membership_name in bindings[mat.name].values())
  local=(P/membership_name).resolve() if membership else None
  actual_sha=hashfile(local) if local and local.is_file() else None
  exact_bytes=bool(membership and actual_sha==maps[membership_name]['sha256'] and local.stat().st_size==maps[membership_name]['bytes'] and abs_explicit==local)
  # Fix only an actual candidate-local verified material-owned image path; never rewrite arbitrary sources or unknown active images.
  if exact_bytes and node in reachable and raw!='//'+membership_name:
   im.filepath='//'+membership_name;fixed.append([mat.name,node.name,raw,im.filepath])
  after=im.filepath;after_name=after[2:] if after.startswith('//') else None
  after_clean=bool(after_name and '/' not in after_name and '\\' not in after_name and after_name==membership_name)
  after_resolved=Path(bpy.path.abspath(after,start=str(P))).resolve() if after else None
  good=bool(exact_bytes and node in reachable and after_clean and after_resolved==local)
  row={'material':mat.name,'node':node.name,'image':im.name,'reachable':node in reachable,'raw_before_legacy_loop':initial_paths.get(im.name),'raw_after_legacy_loop':raw,'legacy_path_name':Path(raw).name,'legacy_predicate':legacy,'literal_name':literal_name,'candidate_explicit_resolve':str(abs_explicit) if abs_explicit else None,'default_resolve':str(abs_default) if abs_default else None,'binding_expected_for_material':bindings[mat.name],'material_owned_map':membership,'actual_local_sha256':actual_sha,'exact_candidate_bytes_and_resolved_path':exact_bytes,'raw_after_guard':after,'outgoing_links':[{'from':o.name,'to_node':l.to_node.name,'to_socket':l.to_socket.name} for o in node.outputs for l in o.links],'strict_guard_pass':good}
  rows.append(row)
  if not good:bad.append(row)
# Source channel bindings themselves must remain all present and exact after path guard.
channel_bad=[]
for mat in allmats:
 bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 actual={}
 for ch in ('Base Color','Normal','Roughness','Metallic','Alpha'):
  i=bs.inputs[ch]
  if not i.is_linked:continue
  node=i.links[0].from_node
  if ch=='Normal':
   if node.type!='NORMAL_MAP' or not node.inputs['Color'].is_linked:channel_bad.append([mat.name,ch,'bad normal']);continue
   node=node.inputs['Color'].links[0].from_node
  if node.type!='TEX_IMAGE' or not node.image:channel_bad.append([mat.name,ch,'non direct']);continue
  raw=node.image.filepath
  actual[ch]=raw[2:] if raw.startswith('//') else raw
 if actual!=bindings[mat.name]:channel_bad.append([mat.name,'direct channels',actual,bindings[mat.name]])
assert all(hashfile(P/n)==r['sha256'] and (P/n).stat().st_size==r['bytes'] for n,r in frozen.items())
assert not any((P/n).exists() for n in ('corner_store_shell.fbx','corner_store_interior.fbx','corner_store_native.blend','manifest.json'))
report={'status':'PASS_DIAGNOSTIC_GUARD_ONLY' if not bad and not channel_bad else 'FAIL_REACHABLE_IMAGE_GUARD','scope':'isolated in-memory diagnosis only; no saved model, FBX, texture rewrite or fresh reimport','legacy_failure_count':len(legacy_bad),'legacy_failures':legacy_bad,'strict_failure_count':len(bad),'strict_failures':bad,'channel_failures':channel_bad,'in_memory_safe_path_rewrites':fixed,'actual_image_rows':rows,'frozen_sidecars_count':len(frozen),'source_role_bound_count':len(native_bound),'face_used_bound_count':len(bound),'expected_source_maps':maps,'source_binding_roles':bindings}

assert not bad and not channel_bad and len(rows)==60 and len(native_bound)==53 and len(bound)==53
print('CORNER_CORRECTED_LITERAL_PRE_SAVE',len(rows),len(legacy_bad),len(bad),flush=True)
manifest={'name':'Sump Lantern Market R4 verified source candidate','status':'Exact serialized candidate; independent reimport pending; hero RETURN49','source_pins':pins,'measured_path_diagnostic_sha256':'ac18d5cb6e3010cc223839edac15177361f7b107aeb17a8c17596bc8967f085f','frozen_sidecar_index_sha256':'2e24594db1ad3956bb39cda9a95395d8284ebe1494a0ad790bef02f59bdc222c','pre_save_literal_guard':report,'source_preflight_sha256':pins['PRE_EXPORT_R4_SUPPORTED_CRATE_ACTUAL.json'],'mesh_audit':audit,'total_triangles':476590,'role_triangles':dict(rolecount),'routes':g['routes'],'doors':g['doors'],'slots':g['slots'],'lights':g['lights'],'treads':g['treads'],'donor_used':g['donor_used'],'cheap_stock_records':g['cheap_stock_records'],'cheap_template_records':g['cheap_template_records'],'crate_move_receipt':g['crate_move_receipt'],'lod_before':g['lod_before'],'lod_after':g['lod_after'],'lod_records':g['lod_records'],'channel_semantics':g['channel_semantics'],'actual_material_channel_bindings':bindings,'actual_material_native_constants':constants,'source_texture_records':maps,'actual_bound_files':sorted(bound),'face_used_materials':face_used_materials,'native_bound_files':sorted(native_bound),'native_only_files':sorted(native_bound-bound),'raw_provenance_only_files':sorted(set(maps)-native_bound),'source_channel_receipts':math_receipts,'visual_status':'Source comparison nonregression PASS; HERO RETURN49, final exact art review pending. No runtime or Studio.'}
# No stage context or review lights were included in source.
assert {o for _,o in prod}=={o for o in sc.objects if o.type=='MESH'}
bpy.ops.wm.save_as_mainfile(filepath=str(P/'corner_store_native.blend'),compress=True,relative_remap=False)
# Actual fresh native reopen: no save after this; verify exact native bytes, all actual relative graph paths, geometry/face roles/scalars.
native=P/'corner_store_native.blend';native_sha=hashfile(native)
bpy.ops.wm.open_mainfile(filepath=str(native))
sc=bpy.context.scene
native_fail=[];actual_rows=[];native_meshes=[o for o in sc.objects if o.type=='MESH'];actual_mats=set();native_rolecount=Counter();native_bound_actual=set();native_geo_bad=[];native_uv_bad=[]
assert Path(bpy.data.filepath).resolve()==native.resolve()
if len(native_meshes)!=3219 or {o.name for o in native_meshes}!=set(audit):native_fail.append(['native mesh identity',len(native_meshes)])
for o in native_meshes:
 if o.name not in audit:continue
 r=audit[o.name];me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles);native_rolecount[r['role']]+=n
 v=[o.matrix_world@p.co for p in me.vertices];u=me.uv_layers.active
 bb=[[min(p[i] for p in v) for i in range(3)],[max(p[i] for p in v) for i in range(3)]]
 if n!=r['triangles'] or any(abs(bb[k][i]-r['bounds'][k][i])>1e-5 for k in range(2) for i in range(3)):native_fail.append(['native geometry',o.name,n,bb])
 mc=Counter()
 for t in me.loop_triangles:
  mat=me.materials[t.material_index]
  if mat:mc[mat.name]+=1
  a,b,c=[v[i] for i in t.vertices]
  if (b-a).cross(c-a).length<1e-11:native_geo_bad.append([o.name,t.index])
  if not u:native_uv_bad.append([o.name,t.index]);continue
  a,b,c=[u.data[i].uv for i in t.loops];d=b-a;f=c-a
  if abs(d.x*f.y-d.y*f.x)<1e-12 or not all(math.isfinite(q) for x in (a,b,c) for q in x):native_uv_bad.append([o.name,t.index])
 if dict(mc)!=r['material_tri_counts']:native_fail.append(['native face material identity',o.name,dict(mc),r['material_tri_counts']])
 actual_mats.update(m for m in me.materials if m)
if dict(native_rolecount)!=dict(rolecount):native_fail.append(['native role count',dict(native_rolecount)])
if {m.name for m in actual_mats}!=set(bindings):native_fail.append(['native materials coverage'])
def equal(a,b):
 if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(abs(x-y)<1e-6 for x,y in zip(a,b))
 return isinstance(a,(float,int)) and isinstance(b,(float,int)) and abs(a-b)<1e-6
for mat in sorted(actual_mats,key=lambda m:m.name):
 nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');actual_ch={};reach=set()
 def walk_reopened(n):
  if n in reach:return
  reach.add(n)
  for i in n.inputs:
   for l in i.links:walk_reopened(l.from_node)
 for n in nt.nodes:
  if n.type=='OUTPUT_MATERIAL':walk_reopened(n)
 for node in nt.nodes:
  if node.type!='TEX_IMAGE' or not node.image:continue
  raw=node.image.filepath;name=raw[2:] if raw.startswith('//') else None
  good=bool(name and '/' not in name and '\\' not in name and name in bindings[mat.name].values() and name in maps and node in reach)
  abs_default=Path(bpy.path.abspath(raw)).resolve();abs_explicit=Path(bpy.path.abspath(raw,start=str(P))).resolve()
  local=(P/name).resolve() if good else None
  good=bool(good and local==abs_default==abs_explicit and local.is_file() and hashfile(local)==maps[name]['sha256'])
  actual_rows.append({'material':mat.name,'node':node.name,'literal_filepath':raw,'default_resolved_actual':str(abs_default),'explicit_resolved_actual':str(abs_explicit),'sha256':hashfile(local) if good else None,'pass':good})
  if not good:native_fail.append(['native actual reopened path',mat.name,node.name,raw,str(abs_default)])
  else:native_bound_actual.add(name)
 for ch in ('Base Color','Normal','Roughness','Metallic','Alpha'):
  inp=bs.inputs[ch]
  if not inp.is_linked:continue
  node=inp.links[0].from_node
  if ch=='Normal':
   if node.type!='NORMAL_MAP' or not node.inputs['Color'].is_linked:native_fail.append(['native normal graph',mat.name]);continue
   node=node.inputs['Color'].links[0].from_node
  if node.type!='TEX_IMAGE' or not node.image:native_fail.append(['native direct graph',mat.name,ch]);continue
  raw=node.image.filepath;actual_ch[ch]=raw[2:] if raw.startswith('//') else raw
 if actual_ch!=bindings[mat.name]:native_fail.append(['native actual channel role',mat.name,actual_ch,bindings[mat.name]])
 for ch,expectedval in constants[mat.name].items():
  if ch=='NeutralNormalSource':continue
  if ch=='NormalStrength':
   actualval=get_const(bs.inputs['Normal'].links[0].from_node.inputs['Strength'])
  else:actualval=get_const(bs.inputs[ch])
  if not equal(actualval,expectedval):native_fail.append(['native scalar',mat.name,ch,actualval,expectedval])
native_pass=not native_fail and not native_geo_bad and not native_uv_bad and len(actual_rows)==60 and native_bound_actual==native_bound and hashfile(native)==native_sha
native_reopen={'status':'PASS' if native_pass else 'FAIL','native_sha256':native_sha,'meshes':len(native_meshes),'role_triangles':dict(native_rolecount),'reachable_path_rows':actual_rows,'actual_native_bound_files':sorted(native_bound_actual),'raw_geometry_degenerate':native_geo_bad,'raw_uv_degenerate':native_uv_bad,'failures':native_fail,'native_not_resaved':True}
receipt=P/'NATIVE_REOPEN_QA.json';assert not receipt.exists();receipt.write_text(json.dumps(native_reopen,indent=2),encoding='utf8')
print('CORNER_NATIVE_REOPEN',native_reopen['status'],len(actual_rows),len(native_bound_actual),len(native_fail),len(native_geo_bad),len(native_uv_bad),flush=True)
assert native_pass,native_fail[:10]
manifest['actual_native_reopen_qa_sha256']=hashfile(receipt);manifest['native_sha256']=native_sha
# Reacquire objects from freshly reopened, validated native, not stale pre-save handles.
prod=[(audit[o.name]['role'],o) for o in native_meshes]

for role in ('shell','interior'):
 for o in sc.objects:o.select_set(False)
 obs=[o for r,o in prod if r==role];assert obs
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 bpy.ops.export_scene.fbx(filepath=str(P/('corner_store_'+role+'.fbx')),use_selection=True,object_types={'MESH'},use_custom_props=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False,use_mesh_modifiers=False,use_triangles=True)
for n in ('shell','interior','native'):
 f=P/('corner_store_'+n+('.blend' if n=='native' else '.fbx'));manifest[n+'_sha256']=hashfile(f)
assert hashfile(P/'corner_store_native.blend')==native_sha and all(hashfile(P/n)==r['sha256'] for n,r in frozen.items())
(P/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
print('CORNER_EXACT_EXPORT',len(audit),sum(rolecount.values()),len(maps),len(bound),flush=True)
