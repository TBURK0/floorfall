"""Exact old pre-edit HOLD and bundled AST runtime correction, no bpy/Blender."""
from pathlib import Path
import json,sys,ast,tempfile,hashlib
import gateway_lineage as g
H=Path(__file__).resolve().parent;W=H.parent;D=W/'gateway_frontage_material_R4_actual_binder_source/exact_gateway_V3_20261227T072042Z';read=lambda p:json.load(open(p));sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest();p=read(D/'DYNAMIC_PLAN.json');assert sha(D/'DYNAMIC_PLAN.json')=='34a212b5cfe318c2101e57f8da4d44c43a4f94f6205e9c7f4abd8687cad38dbb' and (D/'actual_natural_exit.txt').read_text().strip()=='19';assert not list(D.glob('*.blend')) and not list(D.glob('*.png'));assert 'exact explicit root-selected model/source/receipts do not agree' in (D/'actual.log').read_text()
def rejects(fn):
 try:fn()
 except RuntimeError:return True
 return False
if tuple(sys.version_info[:3])!=(3,11,9):
 assert rejects(g.ast_runtime_identity);print(json.dumps({'state':'NON_BUNDLED_HOST_REJECTED','version_info':list(sys.version_info[:3]),'FunctionDef_fields':list(ast.FunctionDef._fields)},sort_keys=True));raise SystemExit(0)
assert g.ast_runtime_identity()['python_version']==[3,11,9];q=g.stable_receipt_chain(Path(p['gateway_dir']),verify_all_pins=True);wrong=[k for k,v in p.items() if k in q and q[k]!=v];assert wrong==['gateway_helper_ast_sha256'] and len(q['gateway_helper_ast_sha256'])==10;assert set(q['gateway_helper_ast_sha256'])==set(p['gateway_helper_ast_sha256']);assert all(q['gateway_helper_ast_sha256'][k]!=v for k,v in p['gateway_helper_ast_sha256'].items())
assert g.assert_latest_stable(Path(p['gateway_dir']),q)==q;bad=dict(q,model_sha256='0'*64);assert rejects(lambda:g.assert_latest_stable(Path(p['gateway_dir']),bad));bad2=dict(q,gateway_helper_ast_sha256=p['gateway_helper_ast_sha256']);assert rejects(lambda:g.assert_latest_stable(Path(p['gateway_dir']),bad2));assert rejects(lambda:g.path_identity(W/'far_gateway_R4_actual_binder_V2/actual_1798352248381264289'))
# Synthetic stale branch test: only the enumeration policy isolated; exact stable_receipt_chain was verified above on real actual. No real repo/model modifications.
oldW,oldfunc=g.W,g.stable_receipt_chain
with tempfile.TemporaryDirectory()as x:
 root=Path(x);a=root/'far_gateway_R4_actual_binder_V3/actual_100';b=root/'far_gateway_R4_actual_binder_V4/actual_200';a.mkdir(parents=True);b.mkdir(parents=True)
 for n in ('actual_natural_exit.txt','reopen_natural_exit.txt','INDEPENDENT_REOPEN.json','FINAL_ACTUAL_RECEIPT.json','ACTUAL_PREFLIGHT.json','GATEWAY_R4_EDITABLE.blend'):(b/n).write_text('0' if n.endswith('_exit.txt')else 'synthetic sentinel')
 qa={'version':3,'actual_timestamp':100,'gateway_dir':str(a),'model_sha256':'a'};qb={'version':4,'actual_timestamp':200,'gateway_dir':str(b),'model_sha256':'b'}
 def exact_stub(d,verify_all_pins=False):assert verify_all_pins;return qa if d==a else qb if d==b else (_ for _ in ()).throw(RuntimeError('wrong synthetic dir'))
 g.W=root;g.stable_receipt_chain=exact_stub
 assert rejects(lambda:g.assert_latest_stable(a,qa));assert g.assert_latest_stable(b,qb)==qb
 g.W=oldW;g.stable_receipt_chain=oldfunc
print(json.dumps({'state':'BUNDLED_AST_SCHEMA_EXACT_NO_BLENDER','runtime':g.ast_runtime_identity(),'original_failed_exact_plan_sha256':sha(D/'DYNAMIC_PLAN.json'),'actual_natural19_log_sha256':sha(D/'actual.log'),'all_non_ast_original_lineage_fields_exact':True,'only_cross_runtime_AST_hashes_changed':wrong,'host_previous_ast_hashes':p['gateway_helper_ast_sha256'],'bundled_runtime_ast_hashes':q['gateway_helper_ast_sha256'],'exact_latest_real_selection_pass':True,'wrong_hash_rejected':True,'wrong_AST_hash_rejected':True,'wrong_path_rejected':True,'synthetic_stale_newer_natural0_rejected':True},indent=2,sort_keys=True))
