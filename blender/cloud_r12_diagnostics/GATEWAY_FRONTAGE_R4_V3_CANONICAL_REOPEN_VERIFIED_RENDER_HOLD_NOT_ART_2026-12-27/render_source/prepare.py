"""Exact source-only separate four-view render plan. No Blender or save."""
import json,hashlib,argparse,stat
from pathlib import Path
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent
C=W/'gateway_frontage_material_R4_actual_binder_V3_source/exact_gateway_V3_20261227T075451Z'
G=W/'far_gateway_R4_actual_binder_V3/render_retry_source/actual_1798354127198966994'
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest();read=lambda p:json.loads(Path(p).read_text())
p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args();O=Path(a.out).resolve(strict=True);assert O.parent==H and not any(O.iterdir())
M=C/'GATEWAY_FRONTAGE_R4_EDITABLE.blend';F=C/'FINAL_ACTUAL_RECEIPT.json';R=C/'INDEPENDENT_REOPEN.json';P=C/'ACTUAL_PREFLIGHT.json';D=C/'DYNAMIC_PLAN.json';A=G/'ACTUAL_RENDER_ONLY_RECEIPT.json';I=G/'INDEPENDENT_FRAME_DECODE.json'
fixed={M:'109eadc5070c5504faf664e265c0954d2c3dab465e4f45380fab060a1823f3d6',F:'a013247c43044e122e95936a010290c6b5441434b2b125416b8b0c176c7a9b16',R:'54575cb7274faf05fe4b9ffba70c4b2380d9fc6e69126884edb537dc814f5ccd',P:'251a35d6d06d5dbe6e6dd17ee710d8b574c9737166d17ca4a27f5a25856620f3',D:'bdc358de24b7c0ee82440aecd6fadb8489dba17a4d25212592b4a63d2325867b',A:'02e07a29819a7fdab178f063de308d59f8adf27af815fc3bb77b5f8fbce30939',I:'a038959c276fb64bdc5577421a995360b88f6069d9576e0626b8864bfe3bae88'}
assert all(sha(f)==v for f,v in fixed.items());f=read(F);r=read(R);pf=read(P);d=read(D);g=read(A);i=read(I)
assert f['model_sha256']==r['model_sha256']==sha(M)and r['actual_final_receipt_sha256']==sha(F)and f['actual_preflight_sha256']==sha(P)and f['dynamic_plan_sha256']==sha(D)and (C/'actual_natural_exit.txt').read_text().strip()==(C/'reopen_natural_exit.txt').read_text().strip()==(G/'actual_natural_exit.txt').read_text().strip()=='0'
assert r['state']=='ACTUAL_GATEWAY_FRONTAGE_R4_SCOPED_MATERIAL_ONLY_REOPENED_EXACT_GEOMETRY_GRAPHS_OPTICS_59_IMAGES_NOT_RENDER_NOT_ART'and all(r[k] is True for k in ('actual_old_4302_and_gateway_1152_components_exact','actual_full_protected_rays_exact','actual_original_59_real_images_exact','actual_all_original_graphs_and_new_declared_graphs_exact','actual_native_material_and_image_user_deltas_exact'))and r['actual_scoped_exact_chunks']==33 and r['actual_scoped_faces']==384 and r['active_threads']=={'mode':'FIXED','threads':4}
assert g['model_sha256']==f['exact_input_sha256']==d['model_sha256'] and i['actual_render_receipt_sha256']==sha(A)and len(g['frames'])==len(i['frames'])==4
pins={}
def pin(x,h=None,n=None):
 x=Path(x);assert x.resolve(strict=True)==x and x.is_relative_to(REC)and not x.is_symlink()and stat.S_ISREG(x.stat().st_mode);v={'sha256':sha(x),'bytes':x.stat().st_size};assert h is None or v['sha256']==h;assert n is None or v['bytes']==n;pins[str(x.relative_to(REC))]=v
for k,v in d['pins'].items():pin(REC/k,v['sha256'],v['bytes'])
for x,h in fixed.items():pin(x,h)
for x,h in [(C/'BASELINE_CANONICAL.json',pf['baseline_canonical_sha256']),(C/'CANDIDATE_CANONICAL.json',pf['candidate_canonical_sha256']),(C/'ACTUAL_PROTECTED_RAYS.json',pf['actual_protected_rays_sha256']),(C/'ACTUAL_SOURCE_VISIBILITY_AND_MASK_WEIGHTS.json',pf['actual_source_visibility_sha256'])]:pin(x,h)
for x in (C/'actual_natural_exit.txt',C/'reopen_natural_exit.txt',C/'actual.log',C/'reopen.log',G/'actual_natural_exit.txt',H/'prepare.py',H/'render.py',H/'NOTES.md'):pin(x)
for n,v in g['frames'].items():
 b=i['frames'][n];assert v['sha256']==b['sha256']and b['Pillow_full_decode'] is True and v['dimensions']==b['dimensions']==[1920,1080]and v['mode']==b['mode']=='RGB8'and v['samples']==40 and v['OIDN']=='RGB_ALBEDO_NORMAL_ACCURATE_CPU';pin(G/n,v['sha256'],v['bytes']);pin(G/(n+'.frame.json'));assert read(G/(n+'.frame.json'))==v
q={'state':'SEALED_GATEWAY_FRONTAGE_R4_EXCLUSIVE_MATCHED_RENDER_ONLY_NOT_LAUNCHED','out':str(O),'candidate_dir':str(C),'prior_render_dir':str(G),'model':str(M),'model_sha256':sha(M),'final_sha256':sha(F),'independent_reopen_sha256':sha(R),'dynamic_sha256':sha(D),'actual_preflight_sha256':sha(P),'prior_render_receipt_sha256':sha(A),'prior_render_decode_sha256':sha(I),'binary_sha256':d['binary_sha256'],'required_exclusive_blender':True,'minimum_available_RAM_bytes':int(8.5*1024**3),'minimum_free_disk_bytes':8*1024**3,'active_threads':r['active_threads'],'pins':pins}
f=O/'RENDER_PLAN.json';f.write_text(json.dumps(q,indent=2,sort_keys=True)+'\n');print('SOURCE_ONLY',len(pins),sha(f))
