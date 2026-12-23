"""Independent actual FBX reimport: source material roles + original R4 physical checks."""
import bpy,hashlib,json,math,numpy as np
from pathlib import Path
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;SRC=P.parent/'candidate_sump_lantern_market_r4_supported_crate_source';REPO=P.parents[3]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert not (P/'REIMPORT_QA_EXACT.json').exists()
manifest=json.loads((P/'manifest.json').read_text());expected=manifest['actual_material_channel_bindings'];constants=manifest['actual_material_native_constants'];maps=manifest['source_texture_records'];audit=manifest['mesh_audit']
assert sha(SRC/'PRE_EXPORT_R4_SUPPORTED_CRATE_ACTUAL.json')=='9a12e57d698804046da9adff2f00ae213f11faf631f192fddd73c819a9a10593'
assert sha(SRC/'preflight_sump_lantern_market_r4_supported_crate.py')=='fe6d10b5cefb476c626f1f760c305de6a70bdda4d1e0b4605f0ddd91f4932c8b'
assert sha(SRC/'source_sump_lantern_market_r4_supported_crate.py')=='f6fc8296dd0138ea5e5a5b718eeb62996a7b2059e8a747c32b16c9069ac6731d'
sourceqa=json.loads((SRC/'PRE_EXPORT_R4_SUPPORTED_CRATE_ACTUAL.json').read_text());assert sourceqa['pass']
for n in ('shell','interior','native'):
 f=P/('corner_store_'+n+('.blend' if n=='native' else '.fbx'));assert sha(f)==manifest[n+'_sha256']
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;fail=[];groups={};obs=[]
for role in ('shell','interior'):
 pre=set(sc.objects);bpy.ops.import_scene.fbx(filepath=str(P/('corner_store_'+role+'.fbx')),use_manual_orientation=False,global_scale=1)
 for o in sc.objects:
  if o not in pre and o.type=='MESH':groups[(role,o.name)]=[o];obs.append(o)
assert len(obs)==3219 and set(o.name for o in obs)==set(audit)
# Independently validate direct exact raw source payload and every packed channel split.
def image_pixels(img):
 a=np.empty(len(img.pixels),np.float32);img.pixels.foreach_get(a);return a.reshape(-1,4)
map_checks=[]
for nm,r in maps.items():
 f=P/nm;ok=f.is_file() and f.stat().st_size==r['bytes'] and sha(f)==r['sha256'];assert ok,(nm,'local map bytes')
 if r['kind']=='unchanged_verified_source':
  assert sha(REPO/r['source'])==r['source_sha256']==r['sha256']
  map_checks.append({'file':nm,'source_sha256':r['source_sha256'],'kind':r['kind'],'pass':True})
 else:
  assert r['kind']=='exact_noncolor_ARM_split'
  raw=P/r['source_raw_local'];assert sha(raw)==r['source_sha256']
  a=bpy.data.images.load(str(raw),check_existing=True);a.colorspace_settings.name='Non-Color'
  b=bpy.data.images.load(str(f),check_existing=True);b.colorspace_settings.name='Non-Color'
  assert list(a.size)==list(b.size)==[2048,2048]
  src=image_pixels(a)[:,r['channel_index']:r['channel_index']+1];out=image_pixels(b)[:,:3]
  err=np.abs(out-np.repeat(src,3,axis=1));mx=float(err.max());p99=float(np.quantile(err,.99))
  good=mx<=.0041;map_checks.append({'file':nm,'source_sha256':r['source_sha256'],'channel_index':r['channel_index'],'decoded_max_abs':mx,'decoded_p99_abs':p99,'kind':r['kind'],'pass':good})
  if not good:fail.append(['ARM pixel semantics',nm,mx])
receipts=manifest['source_channel_receipts']
for r in receipts:
 want=sourceqa['source_channel_roles'][r['material']][r['channel']]
 assert want['sha256']==r['source_sha256']==maps[r['file']]['source_sha256']
 assert expected[r['material']][r['channel']]==r['file']
assert len(receipts)==sum('source' in v for d in sourceqa['source_channel_roles'].values() for v in d.values())
# Direct actual imported image links, exact file SHA and source-role correspondence per mesh material.
actual_graphs={};actual_source_by_mat={};bound=set();actual_links=[];actual_mesh_material_counts=[];constant_transfer=[]
def const(i):
 v=i.default_value
 try:return list(v)
 except TypeError:return float(v)
def graph(mat):
 if mat in actual_graphs:return actual_graphs[mat]
 if mat is None or not mat.node_tree:fail.append(['missing node material',str(mat)]);return {},[],{}
 bs=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if bs is None:fail.append(['no principled',mat.name]);return {},[],{}
 dd={};opaque=[];cs={}
 for ch in ('Base Color','Normal','Roughness','Metallic','Alpha'):
  i=bs.inputs[ch]
  if not i.is_linked:
   if ch!='Normal':cs[ch]=const(i)
   continue
  lk=i.links[0];node=lk.from_node
  if ch=='Normal':
   if node.type!='NORMAL_MAP':fail.append(['bad normal node',mat.name,node.type]);continue
   if not node.inputs['Color'].is_linked:
    co=list(node.inputs['Color'].default_value)
    if abs(co[0]-.5)<1e-6 and abs(co[1]-.5)<1e-6 and abs(co[2]-1)<1e-6:continue
    fail.append(['nonneutral untextured normal',mat.name,co]);continue
   cs['NormalStrength']=const(node.inputs['Strength']);lk=node.inputs['Color'].links[0];node=lk.from_node
  if node.type!='TEX_IMAGE' or not node.image:fail.append(['wrong channel node',mat.name,ch,node.type]);continue
  im=node.image;f=Path(bpy.path.abspath(im.filepath)).resolve();nm=f.name;dd[ch]=nm;bound.add(nm)
  if f.parent!=P.resolve() or nm not in maps or not f.is_file() or sha(f)!=maps[nm]['sha256'] or list(im.size)!=[2048,2048]:fail.append(['actual image file',mat.name,ch,str(f)])
  if im.colorspace_settings.name!=('sRGB' if ch in ('Base Color','Alpha') else 'Non-Color'):fail.append(['actual image colorspace',mat.name,ch,im.colorspace_settings.name])
  if ch=='Alpha' and lk.from_socket.name=='Alpha' and np.max(np.abs(image_pixels(im)[:,3]-1))<1e-6:opaque.append(nm)
 for ch in ('Emission Color','Emission Strength'):cs[ch]=const(bs.inputs[ch])
 actual_graphs[mat]=(dd,opaque,cs);return actual_graphs[mat]
def match(mat,candidates):
 dd,opaque,cs=graph(mat);hits=[]
 for n in candidates:
  aa=dict(dd);want=expected[n]
  if 'Alpha' in aa and 'Alpha' not in want and aa['Alpha']==want.get('Base Color') and aa['Alpha'] in opaque and abs(constants[n].get('Alpha',1)-1)<1e-6:del aa['Alpha']
  if aa==want:hits.append(n)
 exact=[n for n in hits if mat.name==n];suffix=[n for n in hits if mat.name.startswith(n+'.') and mat.name[len(n)+1:].isdigit()]
 selected=exact[0] if len(exact)==1 else suffix[0] if len(suffix)==1 else hits[0] if len(hits)==1 else None
 if selected is None:fail.append(['material source role mismatch',mat.name,list(candidates),dd,hits]);return None
 if mat in actual_source_by_mat and actual_source_by_mat[mat]!=selected:fail.append(['material ambiguous across meshes',mat.name,actual_source_by_mat[mat],selected])
 actual_source_by_mat[mat]=selected
 return selected
for o in obs:
 rec=audit[o.name];me=o.data;me.calc_loop_triangles()
 if len(me.loop_triangles)!=rec['triangles']:fail.append(['per-mesh triangle count',o.name,len(me.loop_triangles),rec['triangles']])
 actual_bounds=[[min((o.matrix_world@v.co)[i] for v in me.vertices) for i in range(3)],[max((o.matrix_world@v.co)[i] for v in me.vertices) for i in range(3)]]
 if any(abs(actual_bounds[i][j]-rec['bounds'][i][j])>1e-5 for i in range(2) for j in range(3)):fail.append(['actual geometry bounds',o.name,actual_bounds,rec['bounds']])
 cc=Counter(t.material_index for t in me.loop_triangles);actual=Counter();sourcecounts=rec['material_tri_counts']
 for idx,ntri in cc.items():
  mat=me.materials[idx]
  if not mat:fail.append(['missing slot',o.name,idx]);continue
  n=match(mat,list(sourcecounts))
  if n is None:continue
  actual[n]+=ntri;dd,opaque,cs=graph(mat);actual_links.append({'mesh':o.name,'slot':idx,'source_material':n,'actual_material':mat.name,'actual_channels':dd,'triangles':ntri,'opaque_alpha':opaque})
 if dict(actual)!=sourcecounts:fail.append(['actual face-level source material counts',o.name,dict(actual),sourcecounts])
 actual_mesh_material_counts.append([o.name,sourcecounts,dict(actual)])
if bound!=set(manifest['actual_bound_files']):fail.append(['actual bound map set',sorted(set(manifest['actual_bound_files'])-bound),sorted(bound-set(manifest['actual_bound_files']))])
if set(actual_source_by_mat.values())!=set(manifest['face_used_materials']):fail.append(['actual source material coverage',sorted(set(manifest['face_used_materials'])-set(actual_source_by_mat.values()))])
for mat,n in actual_source_by_mat.items():
 _,_,cs=graph(mat);constant_transfer.append({'actual_material':mat.name,'source_material':n,'native_exact_constants':constants[n],'imported_FBX_scalar_values':cs,'note':'FBX scalar coding is standard approximate; source native exact constants preserved; image roles evaluated independently'})
# Reuse full original pinned independent R4 actual geometry/routing/support/overlap gates, not the generator.
for name in ('routes','doors','slots','lights','treads','donor_used','cheap_stock_records','cheap_template_records','crate_move_receipt','lod_before','lod_after','lod_records','channel_semantics'):globals()[name]=manifest[name]
CHEAP_STOCK_TAGS=set(cheap_stock_records)
original=(SRC/'preflight_sump_lantern_market_r4_supported_crate.py').read_text(encoding='utf8')
body=original.split('# Actual evaluated mesh surfaces, including bevels and donor material partitions.',1)[1].split('# Actual authored source PBR graph, direct pin and role evidence.',1)[0]
body=body.replace('bpy.data.objects[n].data.materials[0]==WOOD',"actual_source_by_mat.get(bpy.data.objects[n].data.materials[0])=='Salvaged timber'")
assert '==WOOD' not in body and 'moved_crate_check=' in body
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
exec(compile(body,str(SRC/'preflight_sump_lantern_market_r4_supported_crate.py')+' [actual imported physical QA]','exec'),globals())
total=sum(tris.values());big=max(tris.values());roletris=Counter()
for n,t in tris.items():roletris[roles_by_name[n]]+=t
for n,v in roles_by_name.items():
 if audit[n]['role']!=v:fail.append(['wrong FBX part',n,v,audit[n]['role']])
passed=(not fail and not rawgeom and not uvbad and total==476590 and big==12347 and len(objects)==3219 and dict(roletris)==manifest['role_triangles'] and all(not x['failure'] for x in checks) and all(x['ok'] for x in te) and all(x['pass'] for x in door_checks+slot_checks+support+donor_checks+replacement_checks+replaced_group_checks) and moved_crate_check['pass'] and not overlap_checks and not replacement_intersections and all(x['pass'] for x in map_checks))
receipt={'status':'PASS' if passed else 'FAIL','source_preflight_sha256':manifest['source_preflight_sha256'],'actual_fbx_sha256':{k:manifest[k+'_sha256'] for k in ('shell','interior')},'actual_native_sha256':manifest['native_sha256'],'mesh_count':len(objects),'triangles':total,'max_chunk':big,'role_triangles':dict(roletris),'raw_geometry_degenerate':rawgeom,'raw_uv_degenerate':uvbad,'routes':checks,'treads':te,'doors':door_checks,'slots':slot_checks,'physical_supports':support,'donor_supports':donor_checks,'rack_overlap':overlap_checks,'replacement_group_checks':replaced_group_checks,'individual_replacement_crate_supports':replacement_checks,'replacement_intersections':replacement_intersections,'moved_crate_actual_geometry_check':moved_crate_check,'actual_material_links':actual_links,'actual_mesh_source_material_counts':actual_mesh_material_counts,'actual_bound_maps':sorted(bound),'map_checks':map_checks,'scalar_transfer':constant_transfer,'failures':fail}
(P/'REIMPORT_QA_EXACT.json').write_text(json.dumps(receipt,indent=2),encoding='utf8')
print('CORNER_EXACT_REIMPORT',receipt['status'],total,len(objects),len(fail),'route failures',sum(bool(r['failure']) for r in checks),'supports',len(support),'geoUV',len(rawgeom),len(uvbad),'maps',len(bound),'first errors',fail[:10],flush=True)
assert passed
