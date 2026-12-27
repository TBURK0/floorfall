"""Pure exact future Gateway V3+ lineage validation. Explicit root-selected actual receipt; no fallback."""
from pathlib import Path
import ast,json,hashlib,re,stat,sys
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;BASE=W/'far_gateway_R4_actual_binder/driver.py';sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest();read=lambda p:json.loads(Path(p).read_text());HELPERS={'realimages','ev_arrays','detail','same','oldroutes','far_routes','old_seam','semantic','oldsem','isvolume'}
FSTATE='ACTUAL_GATEWAY_R4_CANONICAL_EDITABLE_NO_RENDER_REOPEN_REQUIRED_NOT_ART';RSTATE='ACTUAL_GATEWAY_R4_CANONICAL_REOPENED_EXACT_GEOMETRY_ATTRIBUTES_GRAPHS_59_REAL_IMAGES_NOT_RENDER_NOT_ART';DSTATE='SEALED_GATEWAY_R4_ON_STABLE_FAR_CANONICAL_SAVE_NO_RENDER_NOT_LAUNCHED'
def need(x,m):
 if not x:raise RuntimeError(str(m))
def regular(p):
 p=Path(p);need(p.resolve(strict=True)==p and p.is_relative_to(REC) and not p.is_symlink()and stat.S_ISREG(p.stat().st_mode),'exact regular file '+str(p));return p
def path_identity(d):
 d=Path(d);match=re.fullmatch(r'far_gateway_R4_actual_binder_V([0-9]+)',d.parent.name);t=re.fullmatch(r'actual_([0-9]+)',d.name);need(d.resolve(strict=True)==d and d.parent.parent==W and match and int(match.group(1))>=3 and t and not d.is_symlink()and not d.parent.is_symlink(),'explicit actual stable Gateway V3-or-later family only');return (int(match.group(1)),int(t.group(1)))
def ast_runtime_identity():
 need(tuple(sys.version_info[:3])==(3,11,9) and tuple(ast.FunctionDef._fields)==('name','args','body','decorator_list','returns','type_comment'),'Exact Blender bundled Python 3.11.9 FunctionDef AST runtime required; no cross-schema hash waiver')
 return {'python_version':list(sys.version_info[:3]),'FunctionDef_fields':list(ast.FunctionDef._fields)}
def ast_hashes(p):
 ast_runtime_identity();p=regular(p);tree=ast.parse(p.read_text());f={x.name:hashlib.sha256(ast.dump(x,include_attributes=False).encode()).hexdigest()for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in HELPERS};need(set(f)==HELPERS,'exact required Gateway helper definitions');return f

def stable_receipt_chain(d,verify_all_pins=False):
 version=path_identity(d);M=regular(d/'GATEWAY_R4_EDITABLE.blend');F=regular(d/'FINAL_ACTUAL_RECEIPT.json');R=regular(d/'INDEPENDENT_REOPEN.json');P=regular(d/'ACTUAL_PREFLIGHT.json');GP=regular(d/'DYNAMIC_PLAN.json');A=regular(d/'actual_natural_exit.txt');B=regular(d/'reopen_natural_exit.txt');driver=regular(d.parent/'driver.py');reopen=regular(d.parent/'verify_reopened.py');materials=regular(d.parent/'materials.py');prepare=regular(d.parent/'prepare.py');seal=regular(d.parent/'SOURCE_SEAL.sha256')
 f=read(F);r=read(R);pf=read(P);dp=read(GP);need(f['state']==FSTATE and r['state']==RSTATE and dp['state']==DSTATE and Path(dp['out'])==d and A.read_text().strip()=='0' and B.read_text().strip()=='0','actual stable Gateway natural0 and independent reopen');mhash=sha(M);need(f['model_sha256']==r['model_sha256']==mhash and r['actual_final_receipt_sha256']==sha(F) and f['actual_preflight_sha256']==sha(P) and f['dynamic_plan_sha256']==sha(GP) and f['exact_input_sha256']==dp['model_sha256']=='cfd82e258d7a9a40a74e60d377a4ebb31bdd08c19e786588820905d63cc12c38' and dp['source_manifest_sha256']==sha(W/'far_gateway_R4_structured_source/SOURCE_MANIFEST.json'),'exact Gateway model/final/preflight/dynamic receipt and known source lineage');need(r['actual_old_4302_component_count']==4302 and r['actual_new_components']==1152 and len(r['actual_new_chunks'])==115 and r['actual_all_graphs_exact'] and len(r['actual_real_images'])==59 and pf['actual_scene_thread_settings']==r['active_threads'],'exact Gateway original/new geometry/real images and runtime threads')
 source_seal={}
 for line in seal.read_text().splitlines():
  h,n=line.split();need(re.fullmatch(r'[0-9a-f]{64}',h)and re.fullmatch(r'[A-Za-z0-9_.-]+',n)and n not in source_seal,'exact source seal entry');x=regular(d.parent/n);need(sha(x)==h,'actual selected Gateway source seal byte equality '+n);source_seal[n]=h
 for x in (driver,reopen,materials,prepare):
  need(source_seal.get(x.name)==sha(x),'actual selected sealed driver/reopen/material/prepare')
  q=dp['pins'].get(str(x.relative_to(REC)));need(q is not None and q['sha256']==sha(x)and q['bytes']==x.stat().st_size,'actual latest Gateway source file exact dynamic pin '+str(x))
 # Versioned driver may contain practical correction changes; only functions imported by Far binder must be AST-identical to previously reviewed helper implementation.
 source_ast=ast_hashes(driver);need(source_ast==ast_hashes(BASE),'actual latest Gateway helper AST changed; separate reviewed material binder needed')
 if verify_all_pins:
  for n,q in dp['pins'].items():
   p=regular(REC/n);need(sha(p)==q['sha256'] and p.stat().st_size==q['bytes'],'actual latest Gateway prior source pins exact '+n)
 return {'version':version[0],'actual_timestamp':version[1],'gateway_dir':str(d),'model':str(M),'model_sha256':mhash,'gateway_final_receipt_sha256':sha(F),'gateway_independent_reopen_sha256':sha(R),'gateway_dynamic_plan_sha256':sha(GP),'gateway_actual_source_driver':str(driver),'gateway_actual_source_driver_sha256':sha(driver),'gateway_actual_source_reopen':str(reopen),'gateway_actual_source_reopen_sha256':sha(reopen),'gateway_actual_source_materials_sha256':sha(materials),'gateway_actual_source_prepare_sha256':sha(prepare),'gateway_actual_source_seal_sha256':sha(seal),'gateway_helper_ast_sha256':source_ast,'gateway_helper_ast_runtime':ast_runtime_identity(),'effective_cpu_threads_exact_gateway':r['active_threads'],'binary_sha256':dp['binary_sha256']}

def assert_latest_stable(d,requested):
 """Never choose automatically. If a newer fully verified stable actual exists, reject explicit stale selection."""
 chosen=stable_receipt_chain(d,verify_all_pins=True);need(all(chosen[k]==v for k,v in requested.items()),'exact explicit root-selected model/source/receipts do not agree')
 ranking=(chosen['version'],chosen['actual_timestamp'])
 for parent in W.glob('far_gateway_R4_actual_binder_V*'):
  m=re.fullmatch(r'far_gateway_R4_actual_binder_V([0-9]+)',parent.name)
  if not m or int(m.group(1))<3 or parent.is_symlink()or not parent.is_dir():continue
  for cand in parent.glob('actual_*'):
   t=re.fullmatch(r'actual_([0-9]+)',cand.name)
   if not t or cand.is_symlink()or not cand.is_dir()or (int(m.group(1)),int(t.group(1)))<=ranking:continue
   # A newer unfinished/failed process does not establish a stable successor.
   if not all((cand/n).is_file()for n in ('actual_natural_exit.txt','reopen_natural_exit.txt','INDEPENDENT_REOPEN.json','FINAL_ACTUAL_RECEIPT.json','ACTUAL_PREFLIGHT.json','GATEWAY_R4_EDITABLE.blend')):continue
   if (cand/'actual_natural_exit.txt').read_text().strip()!='0'or(cand/'reopen_natural_exit.txt').read_text().strip()!='0':continue
   # Once newer natural0+reopen files exist, never silently fallback even if that chain is malformed.
   later=stable_receipt_chain(cand,verify_all_pins=True)
   raise RuntimeError(('explicit selected Gateway is no longer latest stable',str(d),later['gateway_dir']))
 return chosen

def verify_dynamic_lineage(p):
 """Repeat pure input proof immediately before actual or independent reopen. No alternate model or source provider."""
 d=Path(p['gateway_dir']);keys=('version','actual_timestamp','gateway_dir','model','model_sha256','gateway_final_receipt_sha256','gateway_independent_reopen_sha256','gateway_dynamic_plan_sha256','gateway_actual_source_driver','gateway_actual_source_driver_sha256','gateway_actual_source_reopen','gateway_actual_source_reopen_sha256','gateway_actual_source_materials_sha256','gateway_actual_source_prepare_sha256','gateway_actual_source_seal_sha256','gateway_helper_ast_sha256','gateway_helper_ast_runtime','effective_cpu_threads_exact_gateway','binary_sha256');need(all(k in p for k in keys),'complete sealed dynamic actual lineage');return assert_latest_stable(d,{k:p[k]for k in keys})
