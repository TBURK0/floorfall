"""Independent pure source lineage checks with exact bundled AST runtime. No bpy/Blender."""
from pathlib import Path
import json,sys
import frontage_lineage as f
from gateway_lineage import ast_runtime_identity
H=Path(__file__).resolve().parent;W=H.parent
if tuple(sys.version_info[:3])!=(3,11,9):
 try:ast_runtime_identity()
 except RuntimeError:print(json.dumps({'state':'HOST_WRONG_AST_RUNTIME_REJECTED','version':list(sys.version_info[:3])}));raise SystemExit(0)
 raise RuntimeError('wrong host accepted')
q=f.stable_frontage_receipt(f.FR);assert f.verify_frontage_chain(q)==q
old=json.load(open(W/'far_material_hierarchy_R1_actual_binder_V2_source/exact_gateway_V3_20261227T070120Z/DYNAMIC_PLAN.json'));assert old['model_sha256']==f.BASE_SHA!=q['model_sha256'];assert set(q['frontage_actual_35_clone_names']).issubset(set(json.load(open(f.FR/'CANDIDATE_CANONICAL.json'))['canonical']['materials']));assert len(q['frontage_actual_33_target_chunks'])==33
wrong=[]
for key,val in [('model_sha256',f.BASE_SHA),('frontage_reopen_sha256','0'*64),('frontage_actual_35_clone_names',q['frontage_actual_35_clone_names'][:-1]),('frontage_candidate_native_sha256','0'*64),('gateway_helper_ast_runtime',{'python_version':[3,12,16]})]:
 x=dict(q);x[key]=val
 try:f.verify_frontage_chain(x)
 except RuntimeError:wrong.append(key)
 else:raise RuntimeError('wrong lineage accepted '+key)
try:f.stable_frontage_receipt(Path(q['gateway_dir']))
except RuntimeError:wrong.append('original_gateway_model_dir')
else:raise RuntimeError('stale original Gateway accepted')
print(json.dumps({'state':'PURE_SOURCE_EXACT_LATEST_DESTRIPED_LINEAGE_NO_BLENDER','exact_model_sha256':q['model_sha256'],'exact_prior_Gateway_35_roles':q['frontage_actual_35_clone_names'],'exact_latest_33_chunks':q['frontage_actual_33_target_chunks'],'original_stale_dynamic_model_sha256':old['model_sha256'],'wrong_fields_rejected':wrong,'exact_bundle_runtime':q['gateway_helper_ast_runtime']},indent=2,sort_keys=True))
