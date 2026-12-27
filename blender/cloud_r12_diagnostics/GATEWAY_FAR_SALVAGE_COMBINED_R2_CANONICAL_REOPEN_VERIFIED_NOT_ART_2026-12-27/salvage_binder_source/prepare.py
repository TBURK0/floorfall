"""Seal source-only exact Gateway stable -> salvage fit; no launching."""
import hashlib,json,argparse,time
from pathlib import Path
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;S=W/'gateway_salvage_R1_source';G=W/'far_gateway_R4_actual_binder_V3/actual_1798352317144277410'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def read(p):return json.load(open(p))
def row(p):return {'sha256':sha(p),'bytes':p.stat().st_size}
a=argparse.ArgumentParser();a.add_argument('--binary',required=True);q=a.parse_args();B=Path(q.binary).resolve(strict=True);assert sha(B)=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
M=W/'gateway_frontage_material_R4_actual_binder_V3_source/exact_gateway_V3_20261227T075451Z';oldmodel=G/'GATEWAY_R4_EDITABLE.blend';assert sha(oldmodel)=='f81a3ffaeddc0430e78b9da79e7ba8c3f872b43c5b34bff7520b4932edbe6cd2';model=M/'GATEWAY_FRONTAGE_R4_EDITABLE.blend';assert sha(model)=='109eadc5070c5504faf664e265c0954d2c3dab465e4f45380fab060a1823f3d6'
assert sha(M/'FINAL_ACTUAL_RECEIPT.json')=='a013247c43044e122e95936a010290c6b5441434b2b125416b8b0c176c7a9b16' and sha(M/'INDEPENDENT_REOPEN.json')=='54575cb7274faf05fe4b9ffba70c4b2380d9fc6e69126884edb537dc814f5ccd' and (M/'actual_natural_exit.txt').read_text().strip()==(M/'reopen_natural_exit.txt').read_text().strip()=='0'
assert sha(G/'FINAL_ACTUAL_RECEIPT.json')=='b2dc3ac82623c5397f745864fdcfef1224bdfdeebaeb4535513915790d0f760e' and sha(G/'INDEPENDENT_REOPEN.json')=='ac50059c3f760b1ad989bf0fa55723cdaaa0ad8bcbca83dfa05012d295cc820a'
assert (G/'actual_natural_exit.txt').read_text().strip()==(G/'reopen_natural_exit.txt').read_text().strip()=='0'
f=read(G/'FINAL_ACTUAL_RECEIPT.json');r=read(G/'INDEPENDENT_REOPEN.json');pf=read(G/'ACTUAL_PREFLIGHT.json');d=read(G/'DYNAMIC_PLAN.json')
assert f['model_sha256']==r['model_sha256']==sha(oldmodel)and f['actual_preflight_sha256']==sha(G/'ACTUAL_PREFLIGHT.json')and f['dynamic_plan_sha256']==sha(G/'DYNAMIC_PLAN.json')and r['actual_final_receipt_sha256']==sha(G/'FINAL_ACTUAL_RECEIPT.json')and len(r['actual_new_chunks'])==115 and r['actual_new_components']==1152 and r['actual_all_graphs_exact'] and len(r['actual_real_images'])==59 and not r['actual_exact_empty_viewer_present']
manifest=S/'SOURCE_MANIFEST.json';assert sha(manifest)=='de462385f9ae5a612b2898936206050111b939bf99045085ef26bedc375290ea';m=read(manifest)
files=[manifest,H/'material_lineage.py',H/'prepare.py',H/'driver.py',H/'materials.py',H/'verify_reopened.py',H/'README.md',H/'build_driver_source.py',H/'driver_tail.py.txt',H/'donor_normals.py',H/'DONOR_NORMALS.npz',H/'DONOR_NORMAL_PROOF.json']
for n,v in m['files'].items():
 p=S/n;assert sha(p)==v;files.append(p)
for n,v in m['supplier_receipts'].items():
 p=REC/n;assert sha(p)==v;files.append(p)
s=read(S/'SALVAGE_PLAN.json');assert len(s['parts'])==48 and sum(x['triangles']for x in s['parts'].values())==31930
for n,v in s['source_donor'].items():
 p=REC/n;assert sha(p)==v;files.append(p)
for n,v in d['pins'].items():
 p=REC/n;assert row(p)==v;files.append(p)
files +=[G/'DYNAMIC_PLAN.json',G/'FINAL_ACTUAL_RECEIPT.json',G/'ACTUAL_PREFLIGHT.json',G/'INDEPENDENT_REOPEN.json',G/'actual_natural_exit.txt',G/'reopen_natural_exit.txt']
md=read(M/'DYNAMIC_PLAN.json');mf=read(M/'FINAL_ACTUAL_RECEIPT.json');mr=read(M/'INDEPENDENT_REOPEN.json');mp=read(M/'ACTUAL_PREFLIGHT.json');assert mf['model_sha256']==mr['model_sha256']==sha(model) and sha(M/'CANDIDATE_CANONICAL.json')==mp['candidate_canonical_sha256'] and len(mp['actual_graph_clones'])==35 and mr['actual_original_59_real_images_exact']
for n,v in md['pins'].items():
 x=REC/n;assert row(x)==v;files.append(x)
files += [x for x in M.iterdir() if x.is_file()] + [W/'gateway_salvage_R1_actual_binder/SOURCE_SEAL.json',W/'gateway_salvage_R1_actual_binder/actual_1798355174292710844/DYNAMIC_PLAN.json']
assert sha(W/'far_gateway_R4_structured_source/SOURCE_MANIFEST.json')==m['parent_gateway_source_manifest_sha']
O=H/('actual_'+str(time.time_ns()));O.mkdir();P=O/'DYNAMIC_PLAN.json';j={'state':'SEALED_GATEWAY_SALVAGE_ON_EXACT_GATEWAY_MATERIAL_R4_CANONICAL_SAVE_NO_RENDER_NOT_LAUNCHED','model':str(model),'model_sha256':sha(model),'binary':str(B),'binary_sha256':sha(B),'out':str(O),'gateway_dir':str(G),'material_dir':str(M),'source_manifest_sha256':sha(manifest),'pins':{str(p.relative_to(REC)):row(p)for p in files},'scope':'Exact independently reopened latest de-striped material successor only; actual canonical save and sequential independent reopen required, separate render later. No fallback.'}
with P.open('x')as z:json.dump(j,z,indent=2)
print(P,sha(P),len(j['pins']))
