"""Source-only integration gate test. Does NOT import Blender or create meshes."""
from pathlib import Path
import argparse, ast, collections, hashlib, json
import numpy as np
p=argparse.ArgumentParser()
for n in ('driver','plan','seal','graph-projection'):p.add_argument('--'+n,required=True)
a=p.parse_args()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
driver=Path(a.driver);source=driver.read_text();compile(source,'<integration-source>','exec')
assert sha(driver)=='d39f1ca3de21cdfded3f795419aae65c28acf71fd1ba06e81b0f354d9d86cd09'
assert sha(a.plan)=='97026b011f666e38477bde80d2432bf2a698cecf9710118bb33836366126c0bd'
assert sha(a.seal)=='4bab354d669e72edde9f3ada945c26dffdeb9f6a32944462b64e945a32dc1ab0'
assert sha(a.graph_projection)=='5e855b7b7c94c9b440d87dc1057c569cede9f0fae19f0003f963efb045695a1e'
P=read(a.plan);S=read(a.seal);G=read(a.graph_projection)
assert S['official_runtime_recertified']is False and S['historical_route_recertification']is False and S['candidate_native_installed']is False and S['no_save_render_edit']is True and len(S['prior_chain'])==4
assert P['blender_sha256']==S['runtime_sha256']=='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
assert P['model_sha256']==S['exact_input_current_model_sha256']=='6a4d5558e4eb2fb825b512499c001f94cf9d633f82b6d23849b03bed0cac27d4'
assert len(P['pins'])==21
for n,h in P['pins'].items():
 q=Path(n);assert q.is_file()and not q.is_symlink()and q.resolve(strict=True)==q and sha(q)==h,n
E=read(P['geometry_plan']);A=np.load(P['candidate_arrays'],allow_pickle=False)
O=read(P['actual_native_inventory']);old=np.asarray(list(O['actual_native_all_world_AABBs'].values()))
assert E['light_proposal']['actual_light_creation_authorized']is False and E['historical_sweep_recertification']is False
roles=collections.Counter()
tri=0
for n,q in E['parts'].items():
 v,f,u=(A[n+'_'+k]for k in ('V','F','UV'));assert [hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()for x in (v,f,u)]==q['arrays_sha256']
 assert u.shape==(len(f),3,2) and f.shape[1]==3 and len(f)==q['triangles'] and 0<len(f)<17000 and q['bounds']==[v.min(0).astype(float).tolist(),v.max(0).astype(float).tolist()]
 assert f.min()>=0 and f.max()<len(v) and np.isfinite(v).all()and np.isfinite(u).all()
 l,h=q['bounds'];assert not np.any(np.all(np.minimum(old[:,1],h)-np.maximum(old[:,0],l)>2e-6,axis=1))
 roles[q['role']]+=1;tri+=len(f)
assert len(old)==6082 and len(E['parts'])==31 and tri==380 and roles=={'dark_frame':4,'lantern_lens':1,'panel_metal':5,'steel':21}
fallback={'panel_metal':'Corner_tank_metal','steel':'Corner_tank_metal','dark_frame':'Corner_dark_frame','lantern_lens':'Corner_lantern_lens'}
for n in set(fallback.values()):
 x=G['native_graph_projection'][n];assert x['use_nodes'] and all(z[1] not in ('ShaderNodeTexImage','ShaderNodeGroup')for z in x['nodes'])
for n in ('Corner_panel_metal','Corner_steel'):
 assert any(z[1]=='ShaderNodeTexImage'for z in G['native_graph_projection'][n]['nodes'])
tree=ast.parse(source)
for token in ('bpy.data.materials.new','bpy.data.lights.new','bpy.data.images.new','bpy.ops.file.pack_all','bpy.ops.wm.open_mainfile'):
 assert token not in source
calls=[ast.unparse(n.func)for n in ast.walk(tree)if isinstance(n,ast.Call)]
assert calls.count('bpy.ops.wm.save_as_mainfile')==1 and calls.count('bpy.ops.render.render')==1
print('INTEGRATION_SOURCE_ONLY_TEST_PASS',json.dumps({'current_exact_pins':21,'source_parts':31,'triangles':380,'roles':dict(roles),'procedural_fallbacks':26,'all_existing_procedural_graphs_no_external_image_nodes':True,'new_light_authorized':False,'old_AABB_overlap_positive':0,'diagnostic_seal_sha256':sha(a.seal),'actual_Blender_launched':False,'native_candidate_installed':False},sort_keys=True))
