"""Future dynamic plan. Requires exact independently reopened Gateway R4. No launch."""
from pathlib import Path
import argparse,json,hashlib,stat,sys
from gateway_lineage import assert_latest_stable,ast_runtime_identity
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;S=W/'gateway_frontage_material_R4_source';sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest();read=lambda p:json.loads(Path(p).read_text())
bundled=REC/'runtime/blender-4.3.2-linux-x64/4.3/python/bin/python3.11';assert Path(sys.executable).resolve()==bundled.resolve() and sha(bundled)=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85';ast_runtime_identity()
p=argparse.ArgumentParser()
for n in ('gateway-dir','gateway-model-sha256','gateway-final-receipt-sha256','gateway-independent-reopen-sha256','gateway-dynamic-plan-sha256','gateway-source-driver-sha256','gateway-source-reopen-sha256','source-seal-sha256','out'):p.add_argument('--'+n,required=True)
a=p.parse_args();D=Path(a.gateway_dir).resolve(strict=True);O=Path(a.out).resolve(strict=True);assert O.parent==H and O.is_dir()and not any(O.iterdir())
lineage=assert_latest_stable(D,{'model_sha256':a.gateway_model_sha256,'gateway_final_receipt_sha256':a.gateway_final_receipt_sha256,'gateway_independent_reopen_sha256':a.gateway_independent_reopen_sha256,'gateway_dynamic_plan_sha256':a.gateway_dynamic_plan_sha256,'gateway_actual_source_driver_sha256':a.gateway_source_driver_sha256,'gateway_actual_source_reopen_sha256':a.gateway_source_reopen_sha256})
M=D/'GATEWAY_R4_EDITABLE.blend';F=D/'FINAL_ACTUAL_RECEIPT.json';R=D/'INDEPENDENT_REOPEN.json';P=D/'ACTUAL_PREFLIGHT.json';GP=D/'DYNAMIC_PLAN.json';seal=H/'SOURCE_SEAL.json';assert sha(seal)==a.source_seal_sha256
assert a.gateway_model_sha256==read(S/'GATEWAY_FRONTAGE_MATERIAL_PLAN.json')['exact_gateway_predecessor_sha256']=='f81a3ffaeddc0430e78b9da79e7ba8c3f872b43c5b34bff7520b4932edbe6cd2';assert sha(M)==a.gateway_model_sha256 and sha(F)==a.gateway_final_receipt_sha256 and sha(R)==a.gateway_independent_reopen_sha256 and (D/'actual_natural_exit.txt').read_text().strip()=='0'and (D/'reopen_natural_exit.txt').read_text().strip()=='0'
f=read(F);r=read(R);pf=read(P);dp=read(GP);assert f['state']=='ACTUAL_GATEWAY_R4_CANONICAL_EDITABLE_NO_RENDER_REOPEN_REQUIRED_NOT_ART'and r['state']=='ACTUAL_GATEWAY_R4_CANONICAL_REOPENED_EXACT_GEOMETRY_ATTRIBUTES_GRAPHS_59_REAL_IMAGES_NOT_RENDER_NOT_ART' and f['model_sha256']==r['model_sha256']==sha(M)and r['actual_final_receipt_sha256']==sha(F) and f['actual_preflight_sha256']==sha(P) and f['dynamic_plan_sha256']==sha(GP)and r['actual_old_4302_component_count']==4302 and r['actual_new_components']==1152 and r['actual_all_graphs_exact'] and len(r['actual_real_images'])==59 and pf['actual_scene_thread_settings']==r['active_threads']
# Original immutable Gateway dynamic inputs, all scoped original Far source and exact external CC0 references.
pins={}
def pin(x,h=None,size=None):
 x=Path(x);assert x.resolve(strict=True)==x and x.is_relative_to(REC)and not x.is_symlink()and stat.S_ISREG(x.stat().st_mode);v=sha(x);assert h is None or v==h;assert size is None or x.stat().st_size==size;pins[str(x.relative_to(REC))]={'sha256':v,'bytes':x.stat().st_size}
for n,q in dp['pins'].items():pin(REC/n,q['sha256'],q['bytes'])
for n,q in read(seal)['pins'].items():pin(REC/n,q['sha256'],q['bytes'])
for x in [bundled,seal,M,F,R,P,GP,D/'actual_natural_exit.txt',D/'reopen_natural_exit.txt',D/'actual.log',D/'reopen.log',D.parent/'driver.py',D.parent/'verify_reopened.py',D.parent/'materials.py',D.parent/'prepare.py',D.parent/'SOURCE_SEAL.sha256']:pin(x)
q={'state':'SEALED_GATEWAY_FRONTAGE_R4_MATERIAL_ONLY_ON_EXACT_STABLE_GATEWAY_NOT_LAUNCHED',**lineage,'source_seal_sha256':sha(seal),'out':str(O),'pins':pins};f=O/'DYNAMIC_PLAN.json';f.write_text(json.dumps(q,indent=2)+'\n');print('GATEWAY_FRONTAGE_R4_DYNAMIC_SEALED_NOT_AUTHORIZATION',len(pins),sha(f))
