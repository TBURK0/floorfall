"""Independent canonical reopen after natural0, exact old/new actual mesh and graph/attribute/image proof. Read-only."""
import bpy,numpy as np,json,hashlib,sys,ast,runpy,os
from pathlib import Path
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;S=W/'far_gateway_R4_structured_source'
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def read(p):return json.load(open(p))
def ad(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
O=Path(sys.argv[sys.argv.index('--')+1]).resolve(strict=True);r=read(O/'FINAL_ACTUAL_RECEIPT.json');pf=read(O/'ACTUAL_PREFLIGHT.json');p=read(O/'DYNAMIC_PLAN.json')
assert r['state']=='ACTUAL_GATEWAY_R4_CANONICAL_EDITABLE_NO_RENDER_REOPEN_REQUIRED_NOT_ART'and (O/'actual_natural_exit.txt').read_text().strip()=='0'and sha(bpy.data.filepath)==r['model_sha256']and sha(O/'ACTUAL_PREFLIGHT.json')==r['actual_preflight_sha256']and sha(O/'DYNAMIC_PLAN.json')==r['dynamic_plan_sha256']and sha(p['model'])==r['exact_input_sha256']and sha(bpy.app.binary_path)==p['binary_sha256']
for n,v in p['pins'].items():f=REC/n;assert sha(f)==v['sha256']and f.stat().st_size==v['bytes']
s=bpy.context.scene;assert {'mode':s.render.threads_mode,'threads':s.render.threads}==pf['actual_scene_thread_settings'],'launch reopen with same CPU threads as save'
occ=read(W/'occupancy/ACTUAL_WEST_SIDE_CITY_PROBE.json');oldarr=np.load(W/'occupancy/ACTUAL_SIDE_CITY_TRIANGLES.npz',allow_pickle=False)
def helpers(path,names):
 tree=ast.parse(path.read_text());f=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in names];assert {x.name for x in f}==set(names);exec(compile(ast.Module(body=f,type_ignores=[]),str(path),'exec'),globals())
helpers(W/'shutter_R1C_source/actual_rebind.py',{'regional_exact','digest','seq','objstate'})
helpers(W/'north_t_actual_binder/driver.py',{'image_byte_receipts'})
helpers(H/'driver.py',{'realimages','arrays_of','ev_arrays'})
assert len(regional_exact())==150
old=pf['actual_old_object_digests'];assert len(old)==10094 and all(objstate(s.objects[n])==v for n,v in old.items())
dep=bpy.context.evaluated_depsgraph_get();A=Path(p['gateway_probe_dir']);pr=read(A/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json');az=np.load(A/'ACTUAL_GATEWAY_EVALUATED_OCCUPANCY.npz',allow_pickle=False)
for q in pr['actual_evaluated_object_records']:
 x=ev_arrays(s.objects[q['name']]);assert all(np.array_equal(v,az[q['key']+'_'+k])for k,v in zip(['V','F','P','M'],x))
F=W/'far_context_occupancy_probe_source/actual_1798343550209390559';fr=read(F/'ACTUAL_FAR_OCCUPANCY_RECEIPT.json');fa=np.load(F/'ACTUAL_FAR_EVALUATED_OCCUPANCY.npz',allow_pickle=False)
for q in fr['actual_object_records']:
 x=ev_arrays(s.objects[q['name']]);assert all(np.array_equal(v,fa[q['key']+'_'+k])for k,v in zip(['V','F','P','M'],x))
# Full old Far 44 mesh arrays and 4302 source components exact preserved.
fch=read(W/'far_district_R2_source/FAR_DISTRICT_CHUNK_PLAN.json');fca=np.load(W/'far_district_R2_source/FAR_DISTRICT_CHUNKS.npz',allow_pickle=False);fa=np.load(W/'far_district_R2_source/FAR_DISTRICT_ARRAYS.npz',allow_pickle=False)
oldcount=0
for q in fch['chunks']:
 k=q['chunk'];V,F,U=arrays_of(s.objects['FarR2_'+k]);assert all(np.array_equal(x,fca[k+'_'+a])for x,a in [(V,'V'),(F,'F'),(U,'UV')])
 for z in q['component_ranges']:
  v0=z['vertex_first'];v1=v0+z['vertex_count'];f0=z['triangle_first'];f1=f0+z['triangle_count'];k0=z['source_id'];assert np.array_equal(V[v0:v1],fa[k0+'_V'])and np.array_equal(F[f0:f1]-v0,fa[k0+'_F'])and np.array_equal(U[f0:f1],fa[k0+'_UV']);oldcount+=1
assert oldcount==4302
ch=read(S/'GATEWAY_CHUNK_PLAN.json');src=read(S/'GATEWAY_PLAN.json');parts=src['parts'];ca=np.load(S/'GATEWAY_CHUNKS.npz',allow_pickle=False);ar=np.load(S/'GATEWAY_ARRAYS.npz',allow_pickle=False);new={};count=0
for q in ch['chunks']:
 n=q['chunk'];ob=s.objects[n];m=ob.data;V,F,U=arrays_of(ob);p0=pf['actual_new_115_chunks'][n];assert all(np.array_equal(x,ca[n+'_'+a])for x,a in [(V,'V'),(F,'F'),(U,'UV')])and m.materials[0].name==p0['material']and objstate(ob)==p0['digest']
 for z in q['component_ranges']:
  v0=z['vertex_first'];v1=v0+z['vertex_count'];f0=z['triangle_first'];f1=f0+z['triangle_count'];k=z['source_name'];assert np.array_equal(V[v0:v1],ar[k+'_V'])and np.array_equal(F[f0:f1]-v0,ar[k+'_F'])and np.array_equal(U[f0:f1],ar[k+'_UV']);count+=1
 for name,i in [('GatewayComponentMin',0),('GatewayComponentMax',1)]:
  a=m.attributes[name];assert a.domain=='CORNER'and a.data_type=='FLOAT_VECTOR';b=np.empty((len(m.loops),3),dtype='<f4');a.data.foreach_get('vector',b.ravel());assert ad(b)==p0['attribute_SHA'][name]
  for z in q['component_ranges']:
   q0=z['triangle_first']*3;q1=q0+z['triangle_count']*3;assert np.array_equal(b[q0:q1],np.broadcast_to(np.asarray(parts[z['source_name']]['bounds'][i],dtype='<f4'),(q1-q0,3)))
 new[n]={'material':p0['material'],'triangle_count':len(F),'component_count':len(q['component_ranges']),'attributes_exact':True}
assert len(new)==115 and count==1152
lights=pf['actual_new_practical_lenses_and_lights'];assert set(s.objects.keys())==set(old)|set(new)|set(lights)and len(lights)==2
for n,q in lights.items():
 o=s.objects[n];d=o.data;assert o.type=='LIGHT'and d.type=='AREA'and list(o.location)==q['location']and [d.size,d.size_y]==q['size']and list(d.color)==q['color']and d.energy==q['power']
raw,view=realimages();assert raw==pf['actual_old_real_image_bytes'] and len(raw)==59
# Every exact raw image byte and decoded dimensions must independently verify, lazy sizes forced by image_byte_receipts.
for n,v in raw.items():
 i=bpy.data.images[n];assert v['kind'] in {'external','packed'}
 if v['kind']=='external':i.reload();assert list(i.size)==v['dimensions']and i.has_data
 else:assert tuple(i.size)==tuple(v['dimensions'])
assert all(bool(bpy.data.materials[n].use_fake_user)==v for n,v in pf['actual_old_material_fake_flags'].items())
capture=runpy.run_path(str(W/'north_terminal_R2_actual_binder/canonical_graph.py'))['capture'];c=pf['actual_all_canonical_graphs'];assert capture(sorted(c['materials']),sorted(c['groups']))==c and 'Render Result'not in c['image_identity_cache']
assert sha(bpy.data.filepath)==r['model_sha256']and sha(p['model'])==r['exact_input_sha256']
out={'state':'ACTUAL_GATEWAY_R4_CANONICAL_REOPENED_EXACT_GEOMETRY_ATTRIBUTES_GRAPHS_59_REAL_IMAGES_NOT_RENDER_NOT_ART','model_sha256':r['model_sha256'],'actual_final_receipt_sha256':sha(O/'FINAL_ACTUAL_RECEIPT.json'),'active_threads':pf['actual_scene_thread_settings'],'actual_old_objects':len(old),'actual_old_4302_component_count':oldcount,'actual_old_150_27_2_evaluated_exact':True,'actual_new_chunks':new,'actual_new_components':count,'actual_all_graphs_exact':True,'actual_real_images':raw,'actual_exact_empty_viewer_present':view,'source_prior_viewer_only_scope':'Previously proved empty runtime viewer with zero native users/no refs; if absent upon save, no actual asset omitted. All59 real images exact.'}
with open(O/'INDEPENDENT_REOPEN.json','x')as f:json.dump(out,f,indent=2,sort_keys=True)
print('GATEWAY_R4_REOPEN_COMPLETE',len(old),len(new),count,len(raw),flush=True)
