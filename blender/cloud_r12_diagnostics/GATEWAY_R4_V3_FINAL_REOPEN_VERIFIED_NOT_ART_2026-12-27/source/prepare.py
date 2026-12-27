"""Seal exact Gateway R4 actual installation against stable Far model; no launch."""
from pathlib import Path
import json,hashlib,time,argparse
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;S=W/'far_gateway_R4_structured_source'
F=W/'far_district_R2_actual_binder_V2/actual_1798348029157647727';A=W/'far_gateway_R3_envelope_source/actual_probe_V2_source/actual_1798350517964992637'
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def read(p):return json.load(open(p))
def row(p):return {'sha256':sha(p),'bytes':p.stat().st_size}
a=argparse.ArgumentParser();a.add_argument('--binary',required=True);q=a.parse_args();B=Path(q.binary).resolve(strict=True)
model=F/'FAR_DISTRICT_R2_EDITABLE.blend';assert sha(model)=='cfd82e258d7a9a40a74e60d377a4ebb31bdd08c19e786588820905d63cc12c38';assert sha(F/'INDEPENDENT_REOPEN_V2.json')=='cc6cd67fcd5166c73fbfb1bf7375b6681dead6268580ece63de6d0daa73bb1b0' and (F/'reopen_final_v2_natural_exit.txt').read_text().strip()=='0'
r=read(F/'INDEPENDENT_REOPEN_V2.json');f=read(F/'FINAL_ACTUAL_RECEIPT.json');pf=read(F/'ACTUAL_PREFLIGHT.json')
assert f['new_model_sha256']==r['model_sha256']==sha(model) and f['actual_preflight_sha256']==sha(F/'ACTUAL_PREFLIGHT.json') and (F/'actual_natural_exit.txt').read_text().strip()=='0'
assert len(r['actual_image_bytes'])==59 and r['actual_semantic_range_count']==4302 and len(r['actual_new_chunk_meshes'])==44 and r['actual_all_canonical_material_world_groups_verified']
assert sha(A/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json')=='7f7c6cb15d2f968f7152fa1f69746c6d213b483870019b5aa736e2fe57352237' and sha(A/'ACTUAL_GATEWAY_EVALUATED_OCCUPANCY.npz')=='6ee13ef0ec7b6d3751b975f0775443386196c99b2244e1834f5a259fe2da79c4' and (A/'actual_natural_exit.txt').read_text().strip()=='0'
o=read(A/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json');assert o['exact_model_sha256']==sha(model) and o['actual_hero_gray_first_solid_counts']=={'NO_SOLID_HIT':2172} and len(o['actual_old_north_walk_seam_support_68'])==68
manifest=S/'SOURCE_MANIFEST.json';assert sha(manifest)=='c0526e29ac5d0ae095c071a69188da0437a77c93004664cb23cd9dfa49a72d25'
sm=read(manifest);files=[]
for n,v in sm['files'].items():
 p=S/n;assert row(p)==v;files.append(p)
files +=[manifest,H/'prepare.py',H/'driver.py',H/'materials.py',H/'verify_reopened.py',H/'render_only.py',H/'NOTES.md',F/'FINAL_ACTUAL_RECEIPT.json',F/'ACTUAL_PREFLIGHT.json',F/'INDEPENDENT_REOPEN_V2.json',F/'reopen_final_v2_natural_exit.txt',F/'actual_natural_exit.txt',F/'FAR_REOPEN_VIEWER_DIAGNOSTIC.json',F/'DYNAMIC_PLAN.json',A/'ACTUAL_GATEWAY_OCCUPANCY_RECEIPT.json',A/'ACTUAL_GATEWAY_EVALUATED_OCCUPANCY.npz',A/'DYNAMIC_PLAN.json',A/'actual_natural_exit.txt']
old=W/'far_gateway_R4_actual_binder/actual_1798351285381410578';assert sha(old/'DYNAMIC_PLAN.json')=='51428080edde3f89f8a3a301bbc681d3f114be4a2b10a345aed8d13ab0cb3e01' and (old/'actual_natural_exit.txt').read_text().strip()=='19'
assert 'np.max(abs(c-q[\'source_center_world_m\']))<.015' in (old/'actual.log').read_text() and 'GATEWAY_R4_PREDECESSOR_PASS 10094 2079 1649 2172' in (old/'actual.log').read_text()
files.extend([old/'DYNAMIC_PLAN.json',old/'actual.log',old/'actual_natural_exit.txt',W/'far_gateway_R4_actual_binder/driver.py',W/'far_gateway_R4_actual_binder/SOURCE_SEAL.sha256'])
V2=W/'far_gateway_R4_actual_binder_V2';v2=V2/'actual_1798352248381264289/DYNAMIC_PLAN.json';assert sha(v2)=='f04251a34e058064e28a94cd66a7a377a41fb1c093d905e594cc56e66274bf33'
files.extend([v2,V2/'driver.py',V2/'SOURCE_SEAL.sha256',H/'test_lens_quantization.py',H/'PURE_LENS_QUANTIZATION_PROOF.json'])
for n,v in f['frames'].items():p=F/n;assert sha(p)==v['sha256'];files.extend([p,F/(n+'.frame.json')])
for D in [F/'DYNAMIC_PLAN.json',A/'DYNAMIC_PLAN.json']:
 for n,v in read(D)['pins'].items():p=REC/n;assert row(p)==v;files.append(p)
# Exact source raw image IDs already existed in stable Far; no new external data or orphan material ID.
m=read(S/'MATERIAL_PLAN.json');look={(v['sha256'],v['colorspace'])for v in r['actual_image_bytes'].values()if v['kind']in {'external','packed'}}
for raw in m['raw_families'].values():
 for k,v in raw.items():p=Path(v['path']);assert sha(p)==v['sha256'] and (v['sha256'],'sRGB'if k=='diff'else'Non-Color')in look;files.append(p)
assert sha(B)=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
O=H/('actual_'+str(time.time_ns()));O.mkdir();P=O/'DYNAMIC_PLAN.json';j={'state':'SEALED_GATEWAY_R4_ON_STABLE_FAR_CANONICAL_SAVE_NO_RENDER_NOT_LAUNCHED','model':str(model),'model_sha256':sha(model),'binary':str(B),'binary_sha256':sha(B),'out':str(O),'far_dir':str(F),'gateway_probe_dir':str(A),'source_manifest_sha256':sha(manifest),'pins':{str(p.relative_to(REC)):row(p)for p in files},'scope':'Actual additive Gateway, save canonical first, independent reopen then separate render-only root grants.'}
with P.open('x')as z:json.dump(j,z,indent=2)
print(P,sha(P),len(j['pins']))
