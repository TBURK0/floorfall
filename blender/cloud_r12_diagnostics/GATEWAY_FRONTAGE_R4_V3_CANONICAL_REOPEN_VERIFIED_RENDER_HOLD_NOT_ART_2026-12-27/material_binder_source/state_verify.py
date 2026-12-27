"""Exact current Gateway lineage, real image and scene signatures for material-only successor."""
import bpy,ast,runpy,json,hashlib,numpy as np
from pathlib import Path
from stable_snapshot_R1F import stable_props
from typed_snapshot_R1E import typed_customs
from rna_signatures import graph_snapshot
from gateway_lineage import verify_dynamic_lineage,ast_hashes
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;G=W/'far_gateway_R4_actual_binder';read=lambda p:json.loads(Path(p).read_text());sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(str(m))
def helpers(path,names):
 tree=ast.parse(path.read_text());f=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in names];need({x.name for x in f}==set(names),'exact helper names');exec(compile(ast.Module(body=f,type_ignores=[]),str(path),'exec'),globals())
helpers(W/'shutter_R1C_source/actual_rebind.py',{'digest','seq','objstate','nodestate','matstate','regional_exact'})
helpers(W/'north_t_actual_binder/driver.py',{'image_byte_receipts'})
def configure_gateway_helpers(p):
 driver=Path(p['gateway_actual_source_driver']);need(sha(driver)==p['gateway_actual_source_driver_sha256'] and ast_hashes(driver)==p['gateway_helper_ast_sha256'],'actual explicit latest Gateway helper exact source');helpers(driver,{'realimages','ev_arrays'})
capture=runpy.run_path(str(W/'north_terminal_R2_actual_binder/canonical_graph.py'))['capture']

def actual_old_regions(gateway_dir):
 global s,occ,oldarr,dep
 s=bpy.context.scene;dep=bpy.context.evaluated_depsgraph_get();occ=read(W/'occupancy/ACTUAL_WEST_SIDE_CITY_PROBE.json');oldarr=np.load(W/'occupancy/ACTUAL_SIDE_CITY_TRIANGLES.npz',allow_pickle=False);need(len(regional_exact())==150,'preserved old150 region')
 F=W/'far_context_occupancy_probe_source/actual_1798343550209390559';r=read(F/'ACTUAL_FAR_OCCUPANCY_RECEIPT.json');a=np.load(F/'ACTUAL_FAR_EVALUATED_OCCUPANCY.npz',allow_pickle=False);need(len(r['actual_object_records'])==27,'old27 count')
 for q in r['actual_object_records']:
  v=ev_arrays(s.objects[q['name']]);need(all(np.array_equal(a[q['key']+'_'+k],x)for k,x in zip(['V','F','P','M'],v)),'exact old27 actual regional arrays')
 gp=read(gateway_dir/'DYNAMIC_PLAN.json');P=Path(gp['gateway_probe_dir']);r=read(P/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json');a=np.load(P/'ACTUAL_GATEWAY_EVALUATED_OCCUPANCY.npz',allow_pickle=False);need(len(r['actual_evaluated_object_records'])==2,'gateway old2 count')
 for q in r['actual_evaluated_object_records']:
  v=ev_arrays(s.objects[q['name']]);need(all(np.array_equal(a[q['key']+'_'+k],x)for k,x in zip(['V','F','P','M'],v)),'exact gateway old2 actual regional arrays')
 return {'old150':150,'old27':27,'old_gateway2':2}

def scene_state():
 s=bpy.context.scene
 return {'scene_camera':s.camera.name,'world':s.world.name,'scene_custom':typed_customs(s),'render':stable_props(s.render,{'filepath'}),'view':stable_props(s.view_settings),'collection_tree':{c.name:{'object_names':sorted(x.name for x in c.objects),'children':sorted(x.name for x in c.children),'hide_render':bool(c.hide_render),'hide_viewport':bool(c.hide_viewport)}for c in bpy.data.collections},'scene_root_collection_children':sorted(c.name for c in s.collection.children),'all_scene_names':sorted(x.name for x in bpy.data.scenes),'all_camera_data':{x.name:stable_props(x)for x in bpy.data.cameras},'all_light_data':{x.name:stable_props(x)for x in bpy.data.lights},'all_visibility':{x.name:[x.hide_get(),x.visible_get(),x.hide_viewport,x.hide_render]for x in s.objects}}
def all_material_props():return {m.name:{'typed':stable_props(m),'custom':typed_customs(m),'native_users':m.users,'fake_user':bool(m.use_fake_user)}for m in bpy.data.materials}
def image_users(real):return {n:bpy.data.images[n].users for n in real}
def full_capture():
 real,view=realimages();names=sorted(bpy.data.materials.keys());groups=sorted(bpy.data.node_groups.keys());return {'objects':{o.name:objstate(o)for o in bpy.context.scene.objects},'canonical':capture(names,groups),'material_props':all_material_props(),'real_images':real,'real_image_native_users':image_users(real),'scene':scene_state(),'exact_real_empty_viewer_presence':view}

def verify_gateway_chain(plan):
 verify_dynamic_lineage(plan);configure_gateway_helpers(plan);D=Path(plan['gateway_dir']);model=Path(plan['model']);pf=read(D/'ACTUAL_PREFLIGHT.json');f=read(D/'FINAL_ACTUAL_RECEIPT.json');r=read(D/'INDEPENDENT_REOPEN.json');gp=read(D/'DYNAMIC_PLAN.json');need(model==D/'GATEWAY_R4_EDITABLE.blend'and sha(model)==plan['model_sha256']==f['model_sha256']==r['model_sha256'] and Path(bpy.data.filepath).resolve()==model,'exact future independently reopened Gateway, no fallback');need(f['state']=='ACTUAL_GATEWAY_R4_CANONICAL_EDITABLE_NO_RENDER_REOPEN_REQUIRED_NOT_ART' and r['state']=='ACTUAL_GATEWAY_R4_CANONICAL_REOPENED_EXACT_GEOMETRY_ATTRIBUTES_GRAPHS_59_REAL_IMAGES_NOT_RENDER_NOT_ART'and (D/'actual_natural_exit.txt').read_text().strip()=='0'and (D/'reopen_natural_exit.txt').read_text().strip()=='0','actual Gateway natural0 and independent reopen');need(sha(D/'FINAL_ACTUAL_RECEIPT.json')==r['actual_final_receipt_sha256'] and sha(D/'ACTUAL_PREFLIGHT.json')==f['actual_preflight_sha256']and sha(D/'DYNAMIC_PLAN.json')==f['dynamic_plan_sha256'],'actual receipt chain');s=bpy.context.scene;need({'mode':s.render.threads_mode,'threads':s.render.threads}==r['active_threads']==pf['actual_scene_thread_settings'],'actual same CPU runtime scene settings, no omission');
 anchor=full_capture();old=pf['actual_old_object_digests'];new=pf['actual_new_115_chunks'];lights=pf['actual_new_practical_lenses_and_lights'];need(len(old)==10094 and len(new)==115 and len(lights)==2 and set(anchor['objects'])==set(old)|set(new)|set(lights),'exact actual Gateway original inventory');need(all(anchor['objects'][n]==v for n,v in old.items())and all(anchor['objects'][n]==v['digest']for n,v in new.items()),'exact preserved Gateway actual old/new object signatures');
 for n,q in lights.items():
  o=s.objects[n];v=o.data;need(o.type=='LIGHT'and v.type=='AREA'and list(o.location)==q['location']and [v.size,v.size_y]==q['size']and list(v.color)==q['color']and v.energy==q['power'],'exact original Gateway physical lights')
 need(anchor['canonical']==pf['actual_all_canonical_graphs']and anchor['real_images']==pf['actual_old_real_image_bytes']==r['actual_real_images']and len(anchor['real_images'])==59,'exact canonical old graph/maps 59')
 need(actual_old_regions(D)=={'old150':150,'old27':27,'old_gateway2':2},'actual inherited regional exact');return D,anchor

def verify_delta(before,after,target_names,clone_records,expected_clones_by_chunk):
 need(set(before['objects'])==set(after['objects'])and set(n for n in before['objects']if before['objects'][n]!=after['objects'][n])==set(target_names),'exact 33 object material-only state signatures');need(before['scene']==after['scene'],'scene camera/world/render/light/visibility/collection settings exact');need(before['real_images']==after['real_images']and len(before['real_images'])==59,'all original real images byte-exact');
 old=before['canonical'];new=after['canonical'];need(new['groups']==old['groups']and new['world']==old['world']and new['image_identity_cache']==old['image_identity_cache']and all(new['materials'].get(n)==v for n,v in old['materials'].items())and set(new['materials'])==set(old['materials'])|set(clone_records),'all original canonical graphs and exactly new clone graphs')
 need(set(after['material_props'])==set(before['material_props'])|set(clone_records)and all(after['material_props'][n]==v for n,v in before['material_props'].items()),'all old native material typed props/custom/users/fake exact')
 deltas={n:0 for n in before['real_images']}
 for n,q in clone_records.items():
  m=bpy.data.materials[n];oldm=bpy.data.materials[q['old_material']];need(graph_snapshot(oldm)==q['old_graph'] and graph_snapshot(m)==q['new_graph'],'original and cloned graph exact');users=sum(n in v for v in expected_clones_by_chunk.values());need(users>0 and m.users==users and not m.use_fake_user,'new native exact material users')
  for node in m.node_tree.nodes:
   i=getattr(node,'image',None)
   if i:deltas[i.name]+=1
 need(after['real_image_native_users']=={n:u+deltas[n]for n,u in before['real_image_native_users'].items()},'only exact new clone derived image-user increments')
 return {'exact_old_objects_except_scoped_33':True,'old_graph_and_props_native_exact':True,'all_59_real_images_exact':True,'exact_new_clone_names':sorted(clone_records),'exact_clone_image_user_deltas':deltas,'scope':'native geometry and graph scope; no render/art claim'}
