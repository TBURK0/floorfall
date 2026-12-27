"""Pure, exact combined plan. No launch, no Blender, no changes to prior source."""
from pathlib import Path
import sys,json,hashlib,stat,argparse
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent
F=W/'far_material_hierarchy_R1_actual_binder_V3_rebound_source/exact_frontage_V3_20261227T084329Z/DYNAMIC_PLAN.json'
S=W/'gateway_salvage_R1_actual_binder_V2/actual_1798360896784915151/DYNAMIC_PLAN.json'
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
rd=lambda p:json.loads(Path(p).read_text())
p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--seal-sha256',required=True);a=p.parse_args();O=Path(a.out).resolve(strict=True);assert O.parent==H and not any(O.iterdir())
seal=H/'SOURCE_SEAL.json';assert sha(seal)==a.seal_sha256;manifest=rd(seal);assert sha(F)==manifest['far_dynamic_sha256'] and sha(S)==manifest['salvage_dynamic_sha256']
f=rd(F);s=rd(S);assert len(f['pins'])==373 and len(s['pins'])==393 and f['model_sha256']==s['model_sha256']=='109eadc5070c5504faf664e265c0954d2c3dab465e4f45380fab060a1823f3d6' and f['model']==s['model'] and f['gateway_dir']==s['gateway_dir'] and f['frontage_dir']==s['material_dir'] and f['binary_sha256']==s['binary_sha256']
pins={}
def pin(path,row=None):
 path=Path(path);assert path.resolve(strict=True)==path and not path.is_symlink() and path.is_relative_to(REC) and stat.S_ISREG(path.stat().st_mode)
 actual={'sha256':sha(path),'bytes':path.stat().st_size};assert row is None or actual==row
 rel=str(path.relative_to(REC));assert rel not in pins or pins[rel]==actual;pins[rel]=actual
for group in [f['pins'],s['pins'],manifest['pins']]:
 for n,row in group.items():pin(REC/n,row)
for path in [F,S,seal]:pin(path)
s=dict(s,out=str(O));P=O/'DYNAMIC_PLAN.json';P.write_text(json.dumps(s,indent=2,sort_keys=True)+'\n')
q={'state':'SEALED_EXACT_GATEWAY_FAR_SALVAGE_SINGLE_SAVE_NOT_LAUNCHED','model_sha256':f['model_sha256'],'model':f['model'],'far_dynamic_path':str(F),'far_dynamic_sha256':sha(F),'original_salvage_dynamic_path':str(S),'original_salvage_dynamic_sha256':sha(S),'salvage_dynamic_sha256':sha(P),'pins':pins}
C=O/'COMBINED_PLAN.json';C.write_text(json.dumps(q,indent=2,sort_keys=True)+'\n');print('COMBINED SOURCE PLAN ONLY',len(pins),sha(P),sha(C))
