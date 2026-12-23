"""Corner R4 exact source serialization only. No renders, source/geometry changes."""
import bpy,hashlib,json,math,shutil,sys,numpy as np
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent;SRC=P.parent/'candidate_sump_lantern_market_r4_supported_crate_source'
assert '--corner-r4-exact' in sys.argv
hashfile=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
pins={'source_sump_lantern_market_r4_supported_crate.py':'f6fc8296dd0138ea5e5a5b718eeb62996a7b2059e8a747c32b16c9069ac6731d','PRE_EXPORT_R4_SUPPORTED_CRATE_ACTUAL.json':'9a12e57d698804046da9adff2f00ae213f11faf631f192fddd73c819a9a10593','preflight_sump_lantern_market_r4_supported_crate.py':'fe6d10b5cefb476c626f1f760c305de6a70bdda4d1e0b4605f0ddd91f4932c8b'}
assert all(hashfile(SRC/k)==v for k,v in pins.items()) and shutil.disk_usage(P).free>11*2**30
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
 name=h[:12]+'_'+src.name;f=P/name;assert not f.exists()
 with src.open('rb') as a,f.open('xb') as b:shutil.copyfileobj(a,b,1024*1024)
 assert hashfile(f)==h;maps[name]={'sha256':h,'bytes':f.stat().st_size,'kind':'unchanged_verified_source','dimensions':[2048,2048],'source':expected['source'],'source_sha256':h};byhash[h]=name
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
 nm=maps[rawname]['sha256'][:12]+'_arm_'+('roughness_g' if col==1 else 'metallic_b')+'.png';f=P/nm;assert not f.exists()
 im2=bpy.data.images.new(nm,width=2048,height=2048,alpha=False);im2.colorspace_settings.name='Non-Color';im2.pixels.foreach_set(a.ravel());im2.update();im2.filepath_raw=str(f);im2.file_format='PNG';im2.save()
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
for im in bpy.data.images:
 name=Path(bpy.path.abspath(im.filepath)).name if im.filepath else ''
 if name in maps:im.filepath='//'+name
# Inactive imported data may still point to old source, but actual material graph is completely local.
for mat in allmats:
 for node in mat.node_tree.nodes:
  if node.type=='TEX_IMAGE' and node.image:assert node.image.filepath.startswith('//') and Path(node.image.filepath).name in native_bound
manifest={'name':'Sump Lantern Market R4 verified source candidate','status':'Exact serialized candidate; independent reimport pending; hero RETURN49','source_pins':pins,'source_preflight_sha256':pins['PRE_EXPORT_R4_SUPPORTED_CRATE_ACTUAL.json'],'mesh_audit':audit,'total_triangles':476590,'role_triangles':dict(rolecount),'routes':g['routes'],'doors':g['doors'],'slots':g['slots'],'lights':g['lights'],'treads':g['treads'],'donor_used':g['donor_used'],'cheap_stock_records':g['cheap_stock_records'],'cheap_template_records':g['cheap_template_records'],'crate_move_receipt':g['crate_move_receipt'],'lod_before':g['lod_before'],'lod_after':g['lod_after'],'lod_records':g['lod_records'],'channel_semantics':g['channel_semantics'],'actual_material_channel_bindings':bindings,'actual_material_native_constants':constants,'source_texture_records':maps,'actual_bound_files':sorted(bound),'face_used_materials':face_used_materials,'native_bound_files':sorted(native_bound),'native_only_files':sorted(native_bound-bound),'raw_provenance_only_files':sorted(set(maps)-native_bound),'source_channel_receipts':math_receipts,'visual_status':'Source comparison nonregression PASS; HERO RETURN49, final exact art review pending. No runtime or Studio.'}
# No stage context or review lights were included in source.
assert {o for _,o in prod}=={o for o in sc.objects if o.type=='MESH'}
bpy.ops.wm.save_as_mainfile(filepath=str(P/'corner_store_native.blend'),compress=True,relative_remap=False)
for role in ('shell','interior'):
 for o in sc.objects:o.select_set(False)
 obs=[o for r,o in prod if r==role];assert obs
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 bpy.ops.export_scene.fbx(filepath=str(P/('corner_store_'+role+'.fbx')),use_selection=True,object_types={'MESH'},use_custom_props=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',path_mode='RELATIVE',embed_textures=False,add_leaf_bones=False,use_mesh_modifiers=False,use_triangles=True)
for n in ('shell','interior','native'):
 f=P/('corner_store_'+n+('.blend' if n=='native' else '.fbx'));manifest[n+'_sha256']=hashfile(f)
(P/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
print('CORNER_EXACT_EXPORT',len(audit),sum(rolecount.values()),len(maps),len(bound),flush=True)
