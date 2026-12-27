"""Independent read-only reopen exact Gateway Salvage R1, no rendering or edits."""
import bpy,numpy as np,json,hashlib,sys,ast,runpy
from pathlib import Path
CH=Path(__file__).resolve().parent;H=CH.parent/'gateway_salvage_R1_actual_binder_V2';W=H.parent;REC=W.parent;S=W/'gateway_salvage_R1_source';GS=W/'far_gateway_R4_structured_source';sys.path.insert(0,str(H))
from material_lineage import current_anchor,additive_native_delta
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def read(p):return json.load(open(p))
def ad(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
O=Path(sys.argv[sys.argv.index('--')+1]).resolve(strict=True);r=read(O/'FINAL_ACTUAL_RECEIPT.json');pf=read(O/'ACTUAL_PREFLIGHT.json');p=read(O/'DYNAMIC_PLAN.json')
assert r['state']=='ACTUAL_GATEWAY_FAR_SALVAGE_COMBINED_CANONICAL_EDITABLE_REOPEN_REQUIRED_NOT_ART' and (O/'actual_natural_exit.txt').read_text().strip()=='0' and sha(bpy.data.filepath)==r['model_sha256']and sha(O/'ACTUAL_PREFLIGHT.json')==r['actual_preflight_sha256']and sha(O/'DYNAMIC_PLAN.json')==r['dynamic_plan_sha256']and sha(p['model'])==r['exact_input_sha256']and sha(bpy.app.binary_path)==p['binary_sha256']
for n,v in p['pins'].items():f=REC/n;assert f.is_file()and not f.is_symlink()and sha(f)==v['sha256']and f.stat().st_size==v['bytes']
s=bpy.context.scene;assert {'mode':s.render.threads_mode,'threads':s.render.threads}==pf['actual_scene_thread_settings']
occ=read(W/'occupancy/ACTUAL_WEST_SIDE_CITY_PROBE.json');oldarr=np.load(W/'occupancy/ACTUAL_SIDE_CITY_TRIANGLES.npz',allow_pickle=False)
def helpers(path,names):
 t=ast.parse(path.read_text());f=[x for x in t.body if isinstance(x,ast.FunctionDef)and x.name in names];assert {x.name for x in f}==set(names);exec(compile(ast.Module(body=f,type_ignores=[]),str(path),'exec'),globals())
helpers(W/'shutter_R1C_source/actual_rebind.py',{'regional_exact','digest','seq','objstate'})
helpers(W/'north_t_actual_binder/driver.py',{'image_byte_receipts'})
helpers(H/'driver.py',{'realimages','arrays_of','ev_arrays'})
assert len(regional_exact())==150
old=pf['actual_old_object_digests'];new=pf['actual_new_48'];assert len(old)==10211 and len(new)==48 and set(s.objects.keys())==set(old)|set(new)
cp=read(O/'COMBINED_PLAN.json');assert sha(O/'COMBINED_PLAN.json')==r['combined_plan_sha256'] and cp['model_sha256']==p['model_sha256'] and cp['salvage_dynamic_sha256']==sha(O/'DYNAMIC_PLAN.json')
for rel,row in cp['pins'].items():
 x=REC/rel;assert x.is_file() and not x.is_symlink() and x.stat().st_size==row['bytes'] and sha(x)==row['sha256'],rel
assert sha(O/'FAR_COMBINED_SCOPE.json')==r['far_scope_sha256'] and sha(O/'COMBINED_FINAL_CANONICAL.json')==r['combined_canonical_sha256'];fq=read(O/'FAR_COMBINED_SCOPE.json');expected_final=read(O/'COMBINED_FINAL_CANONICAL.json');targets=set(fq['target_non_material_state']);assert len(targets)==6 and all(objstate(s.objects[n])==v for n,v in old.items() if n not in targets)

G=Path(p['gateway_dir']);g=read(G/'DYNAMIC_PLAN.json');gp=read(G/'ACTUAL_PREFLIGHT.json');dep=bpy.context.evaluated_depsgraph_get();A=Path(g['gateway_probe_dir']);pr=read(A/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json');az=np.load(A/'ACTUAL_GATEWAY_EVALUATED_OCCUPANCY.npz',allow_pickle=False)
for q in pr['actual_evaluated_object_records']:
 x=ev_arrays(s.objects[q['name']]);assert all(np.array_equal(v,az[q['key']+'_'+k])for k,v in zip(['V','F','P','M'],x))
F=W/'far_context_occupancy_probe_source/actual_1798343550209390559';fr=read(F/'ACTUAL_FAR_OCCUPANCY_RECEIPT.json');fa=np.load(F/'ACTUAL_FAR_EVALUATED_OCCUPANCY.npz',allow_pickle=False)
for q in fr['actual_object_records']:
 x=ev_arrays(s.objects[q['name']]);assert all(np.array_equal(v,fa[q['key']+'_'+k])for k,v in zip(['V','F','P','M'],x))
# Actual earlier Far and Gateway grouped source exact by native arrays, old graph identity independent.
fc=W/'far_district_R2_source';fch=read(fc/'FAR_DISTRICT_CHUNK_PLAN.json');fca=np.load(fc/'FAR_DISTRICT_CHUNKS.npz',allow_pickle=False);fa=np.load(fc/'FAR_DISTRICT_ARRAYS.npz',allow_pickle=False);fcount=0
for q in fch['chunks']:
 k=q['chunk'];V,F,U=arrays_of(s.objects['FarR2_'+k]);assert all(np.array_equal(x,fca[k+'_'+a])for x,a in [(V,'V'),(F,'F'),(U,'UV')])
 for z in q['component_ranges']:
  v0=z['vertex_first'];v1=v0+z['vertex_count'];f0=z['triangle_first'];f1=f0+z['triangle_count'];n=z['source_id'];assert np.array_equal(V[v0:v1],fa[n+'_V'])and np.array_equal(F[f0:f1]-v0,fa[n+'_F'])and np.array_equal(U[f0:f1],fa[n+'_UV']);fcount+=1
assert fcount==4302
gch=read(GS/'GATEWAY_CHUNK_PLAN.json');ga=np.load(GS/'GATEWAY_ARRAYS.npz',allow_pickle=False);gca=np.load(GS/'GATEWAY_CHUNKS.npz',allow_pickle=False);gcount=0
for q in gch['chunks']:
 k=q['chunk'];o=s.objects[k];V,F,U=arrays_of(o);assert all(np.array_equal(x,gca[k+'_'+a])for x,a in [(V,'V'),(F,'F'),(U,'UV')])
 for z in q['component_ranges']:
  v0=z['vertex_first'];v1=v0+z['vertex_count'];f0=z['triangle_first'];f1=f0+z['triangle_count'];n=z['source_name'];assert np.array_equal(V[v0:v1],ga[n+'_V'])and np.array_equal(F[f0:f1]-v0,ga[n+'_F'])and np.array_equal(U[f0:f1],ga[n+'_UV']);gcount+=1
 for an in ['GatewayComponentMin','GatewayComponentMax']:
  a=o.data.attributes[an];x=np.empty((len(o.data.loops),3),dtype='<f4');a.data.foreach_get('vector',x.ravel());assert ad(x)==gp['actual_new_115_chunks'][k]['attribute_SHA'][an]
assert gcount==1152
sp=read(S/'SALVAGE_PLAN.json')['parts'];ar=np.load(S/'SALVAGE_ARRAYS.npz',allow_pickle=False);normals=np.load(H/'DONOR_NORMALS.npz',allow_pickle=False);outnew={}
for n,q in new.items():
 o=s.objects[n];m=o.data;V,F,U=arrays_of(o);assert objstate(o)==q['digest']and all(np.array_equal(x,ar[n+'_'+a])for x,a in [(V,'V'),(F,'F'),(U,'UV')])and m.materials[0].name==q['material']
 for an,v in q['attributes'].items():
  a=m.attributes[an];assert a.domain=='CORNER'and a.data_type=='FLOAT_VECTOR';x=np.empty((len(m.loops),3),dtype='<f4');a.data.foreach_get('vector',x.ravel());assert ad(x)==v
  idx=['GatewayComponentMin','GatewayComponentMax'].index(an);assert np.array_equal(x,np.broadcast_to(np.asarray(sp[n]['bounds'][idx],dtype='<f4'),x.shape))
 if q['native_normals']:
  a=np.asarray([tuple(x.vector)for x in m.corner_normals],dtype='<f4');t=normals[n+'_N'].reshape(-1,3)
  assert ad(a)==q['native_normals']['actual_encoded_loop_normal_sha256'] and ad(t)==q['native_normals']['native_target_sha256'] and float(np.sum(a*t,axis=1).min())>.9999 and all(x.use_smooth for x in m.polygons)
 outnew[n]={'triangles':len(F),'native_normals_exact':q['native_normals'] is not None,'material':q['material']}
assert sum(x['triangles']for x in outnew.values())==31930 and sum(x['native_normals_exact']for x in outnew.values())==7
# Real image set must equal the exact canonical actual source, no extra/omitted file.
raw,viewer=realimages();assert raw==pf['actual_all_real_images']and len(raw)==61
for n,v in raw.items():
 i=bpy.data.images[n]
 if v['kind']=='external':i.reload();assert list(i.size)==v['dimensions']and i.has_data
 else:assert tuple(i.size)==tuple(v['dimensions'])
assert all(bool(bpy.data.materials[n].use_fake_user)==v for n,v in pf['actual_old_material_fake_flags'].items())
capture=runpy.run_path(str(W/'north_terminal_R2_actual_binder/canonical_graph.py'))['capture'];c=pf['actual_all_canonical_graphs'];oldc=pf['actual_old_canonical_graphs'];assert capture(sorted(c['materials']),sorted(c['groups']))==c and capture(sorted(oldc['materials']),sorted(oldc['groups']))==oldc
# Independent final canonical map against exact actual in-memory saved scope.
latest,latestpf=current_anchor(p)
sys.path.insert(0,str(CH));from combined_helpers import far_modules,selected_endpoints,delta_for_61
fsv,fsc,fgi,frays=far_modules();fp0=read(cp['far_dynamic_path']);assert sha(cp['far_dynamic_path'])==cp['far_dynamic_sha256'];fsv.configure_gateway_helpers(fp0)
cur=fsv.full_capture();assert cur==expected_final,'actual final canonical graph, images, material users, scene and objects exact'
mid=read(O/'ACTUAL_FULL_NATIVE_CANDIDATE.json')
# Replay exact original additive native helper with explicit independently
# verified intermediate map as capture input. Final actual capture and scope
# deltas reconstruct the whole scene, not a claim intermediate saved model.
import material_lineage as ml
sv=ml.sv;original_capture=sv.full_capture
try:
 sv.full_capture=lambda:mid
 mid_again,delta=additive_native_delta(p,latest,new)
finally:sv.full_capture=original_capture
assert mid_again==mid and delta==read(O/'ACTUAL_LATEST_MATERIAL_NATIVE_DELTA.json')
src,selected,remap,flabels,glabels=fsc.component_remap();assert remap==fq['source_remap'] and set(selected)==targets
from r4_material_install import verify_declared_graph
from rna_signatures import graph_snapshot
clones_by={}
for n,rows in selected.items():
 ob=s.objects[n];assert fsc.immutable_target(ob)==fq['target_non_material_state'][n] and fsc.indices(ob)==fq['old_new_indices'][n]['changed'] and [x.material.name for x in ob.material_slots]==fq['expected_slots'][n]
 assert fsc.tangent_receipt(ob,rows)==fq['target_tangent_parity'][n];clones_by[n]=fq['expected_slots'][n][len(fq['original_slots'][n]):]
for n,q in fq['graph_clones'].items():
 mm=bpy.data.materials[n];oldm=bpy.data.materials[q['old_material']];assert graph_snapshot(oldm)==q['old_graph'] and graph_snapshot(mm)==q['new_graph'] and verify_declared_graph(mm,q['new_graph_contract'])==q['actual_declared_graph']
assert delta_for_61(fsv,mid,cur,sorted(selected),fq['graph_clones'],clones_by)==fq['scope_delta']
fd=Path(fp0['gateway_dir']);fsv.actual_old_regions(fd);frays.configure(fd,flabels,glabels,fp0)
assert selected_endpoints(frays,{n:set(v)for n,v in selected.items()})==fq['protected_endpoints'] and fsc.actual_camera_support(src,selected,remap,frays.detail)==fq['source_visibility']
# Independently replay original full route, protected roof/street and expected
# actually-proven salvage hero changes; no material assignment alters geometry.
import numpy as _np
frays.dep=bpy.context.evaluated_depsgraph_get()
a=frays.oldroutes();assert len(a[1]['wet320'])==320 and len(a[1]['shutter32'])==32 and len(a[6])==657 and len(a[7])==116 and len(a[8])==726
assert len(frays.far_routes())==2128;frays.old_seam();gw=frays.gateway_routes();assert tuple(len(gw[k]) for k in ['road','door','threshold','bridge','eye'])==(2703,294,294,315,5)
roof=[frays.detail(frays.roofeye,q['direction_world']) for q in frays.white];street=[frays.detail(frays.streeteye,q['direction_world']) for q in frays.streetrows];hero=[frays.detail(frays.heroeye,q['direction_world']) for q in frays.herorows]
assert len(roof)==2079 and sum(x is not None for x in roof)==321 and len(street)==1649 and all(x is not None for x in street) and len(hero)==2172
for h,rr,ex in zip(roof,frays.farroof,frays.roofopt):
 b=rr['actual'];q=ex['new_source']
 if b:frays.same(h,b)
 elif q:assert h and frays.semantic(h) in q[1] and abs(h['distance']-q[0])<.003
 else:assert h is None
for h,b in zip(street,frays.streetold):
 if b:frays.eqhit([h['name'],h['point']],b[0])
 else:assert h['name'] in flabels
for h,b,q in zip(hero,pf['actual_2172_hero_old_only_recast_and_restored'],frays.herorows):
 assert b['yx']==q['yx'];frays.same(h,b['actual'])
assert pf['actual_hero_new_nearer_count']<=2


assert sha(bpy.data.filepath)==r['model_sha256']and sha(p['model'])==r['exact_input_sha256']and s.camera.name=='Street eye'
out={'state':'ACTUAL_GATEWAY_FAR_SALVAGE_COMBINED_REOPEN_EXACT_OLD_NEW_GEOMETRY_NATIVE_NORMALS_GRAPHS_61_IMAGES_NOT_RENDER_NOT_ART','actual_far_6_chunks_268_faces_and_protected_endpoints_exact':True,'actual_final_combined_canonical_sha256':sha(O/'COMBINED_FINAL_CANONICAL.json'),'model_sha256':r['model_sha256'],'actual_final_receipt_sha256':sha(O/'FINAL_ACTUAL_RECEIPT.json'),'actual_old_objects':len(old),'actual_old_Far_4302_components':fcount,'actual_old_Gateway_1152_components':gcount,'actual_new_48':outnew,'native_bag_7_loop_normals_exact':True,'all_old_new_graphs_exact':True,'all_35_prior_designed_clones_exact_native_users_and_graphs':True,'actual_real_images':raw,'only_empty_runtime_viewer_scope':viewer}
with open(O/'INDEPENDENT_REOPEN.json','x')as f:json.dump(out,f,indent=2,sort_keys=True)
print('SALVAGE_REOPEN_COMPLETE',len(old),len(new),gcount,len(raw),flush=True)
