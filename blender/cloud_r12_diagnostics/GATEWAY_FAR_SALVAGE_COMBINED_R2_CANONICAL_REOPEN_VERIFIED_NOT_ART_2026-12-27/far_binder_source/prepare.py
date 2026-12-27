"""Exact latest stable de-striped Gateway -> source-only dynamic Far material plan, no launch."""
from pathlib import Path
import argparse,json,hashlib,stat,sys
from frontage_lineage import stable_frontage_receipt,FR,MODEL_SHA,FINAL_SHA,REOPEN_SHA,DYNAMIC_SHA
from gateway_lineage import ast_runtime_identity
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest();read=lambda p:json.loads(Path(p).read_text());bundled=REC/'runtime/blender-4.3.2-linux-x64/4.3/python/bin/python3.11';assert Path(sys.executable).resolve()==bundled.resolve() and sha(bundled)=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85';ast_runtime_identity();p=argparse.ArgumentParser()
for n in ('frontage-dir','frontage-model-sha256','frontage-final-sha256','frontage-reopen-sha256','frontage-dynamic-sha256','source-seal-sha256','out'):p.add_argument('--'+n,required=True)
a=p.parse_args();D=Path(a.frontage_dir).resolve(strict=True);O=Path(a.out).resolve(strict=True);assert D==FR and a.frontage_model_sha256==MODEL_SHA and a.frontage_final_sha256==FINAL_SHA and a.frontage_reopen_sha256==REOPEN_SHA and a.frontage_dynamic_sha256==DYNAMIC_SHA and O.parent==H and not any(O.iterdir());q=stable_frontage_receipt(D);seal=H/'SOURCE_SEAL.json';assert sha(seal)==a.source_seal_sha256;parts=read(D/'DYNAMIC_PLAN.json');pins={}
def pin(p,h=None,size=None):
 p=Path(p);assert p.resolve(strict=True)==p and p.is_relative_to(REC) and not p.is_symlink() and stat.S_ISREG(p.stat().st_mode);v=sha(p);assert h is None or v==h;assert size is None or p.stat().st_size==size;pins[str(p.relative_to(REC))]={'sha256':v,'bytes':p.stat().st_size}
for n,r in parts['pins'].items():pin(REC/n,r['sha256'],r['bytes'])
for n,r in read(seal)['pins'].items():pin(REC/n,r['sha256'],r['bytes'])
for x in [seal,bundled,*[D/n for n in ('DYNAMIC_PLAN.json','GATEWAY_FRONTAGE_R4_EDITABLE.blend','FINAL_ACTUAL_RECEIPT.json','INDEPENDENT_REOPEN.json','ACTUAL_PREFLIGHT.json','BASELINE_CANONICAL.json','CANDIDATE_CANONICAL.json','ACTUAL_PROTECTED_RAYS.json','ACTUAL_SOURCE_VISIBILITY_AND_MASK_WEIGHTS.json','actual_natural_exit.txt','reopen_natural_exit.txt','actual.log','reopen.log')]]:pin(x)
j={'state':'SEALED_FAR_R1_MATERIAL_ONLY_ON_EXACT_DESTRIPED_GATEWAY_NOT_LAUNCHED',**q,'source_seal_sha256':sha(seal),'out':str(O),'pins':pins};f=O/'DYNAMIC_PLAN.json';f.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print('FAR_EXACT_DESTRIPED_DYNAMIC_SEALED_NOT_AUTHORIZATION',len(pins),sha(f))
