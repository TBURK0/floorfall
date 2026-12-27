"""Stable Gateway -> scoped new-only Gateway frontage material candidate. No render or original model edit."""
import bpy,sys,os,json,hashlib,collections
from pathlib import Path
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;E=REC/'e10';AG=REC/'corner/r9_structural_aging_actual_preflight_source';WG=E/'combined_weather_ground_integration_R2_CurveProfile_source';sys.path[:0]=[str(H),str(AG),str(WG),str(E)]
from graph_install import build_clone,clone_name,parameters
from scope import component_remap,indices,immutable_target,tangent_receipt,actual_camera_support
from state_verify import verify_gateway_chain,full_capture,verify_delta,actual_old_regions
import ray_gates as rays
from r4_material_install import verify_declared_graph
from rna_signatures import graph_snapshot
from terminal_replacement_proof import endpoints as prove_terminal_replacement
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest();read=lambda p:json.loads(Path(p).read_text())
def need(x,m):
 if not x:raise RuntimeError(str(m))
def write(p,d):
 with Path(p).open('x')as f:json.dump(d,f,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
def main():
 P=Path(os.environ['FLOORFALL_GATEWAY_FRONTAGE_R4_PLAN']);need(sha(P)==os.environ['FLOORFALL_GATEWAY_FRONTAGE_R4_PLAN_SHA256'],'exact plan');p=read(P);need(p['model_sha256']=='f81a3ffaeddc0430e78b9da79e7ba8c3f872b43c5b34bff7520b4932edbe6cd2','exact source-bound canonical predecessor');need(p['state']=='SEALED_GATEWAY_FRONTAGE_R4_MATERIAL_ONLY_ON_EXACT_STABLE_GATEWAY_NOT_LAUNCHED','future exact plan');need(bpy.app.version==(4,3,2)and sha(bpy.app.binary_path)==p['binary_sha256'],'official exact binary');O=Path(p['out']);need(O==P.parent and not list(O.glob('*.blend'))and not list(O.glob('*.png')),'fresh isolated output')
 for rel,r in p['pins'].items():
  f=REC/rel;need(f.is_file()and not f.is_symlink()and f.stat().st_size==r['bytes']and sha(f)==r['sha256'],'exact pin '+rel)
 D,before=verify_gateway_chain(p);model=Path(p['model']);src,scope,remap,farlabels,gwaylabels=component_remap();s=bpy.context.scene;names=sorted(scope);old={};tangent={};original_slots={};orig_indices={};targets={n:set(v)for n,v in scope.items()};
 for n in names:
  o=s.objects[n];old[n]=immutable_target(o);orig_indices[n]=indices(o);original_slots[n]=[x.material.name for x in o.material_slots];need(len(original_slots[n])==1 and set(orig_indices[n])=={0},'all exact original one-slot Gateway source');tangent[n]=tangent_receipt(o,scope[n]);need(immutable_target(o)==old[n],'read-only tangent check preserved raw signatures')
 rays.configure(D,farlabels,gwaylabels,p);protected_before=rays.complete_protected(targets);source_before=actual_camera_support(src,scope,remap,rays.detail);print('GATEWAY_FRONTAGE_R4_EXACT_GATEWAY_AND_ACTUAL_SOURCE_CONTACT_VISIBILITY_PASS',len(names),sum(len(v)for v in scope.values()),flush=True)
 # No mutation before all actual physical/optical/source support and predecessor checks pass.
 clones={};clone_rec={};expected_clones={};changed_indices={};expected_slots={}
 for n in names:
  o=s.objects[n];m=o.data;oldmat=m.materials[0];rows=scope[n];kinds={clone_name(r):r for r in rows.values()};expected_clones[n]=sorted(kinds)
  need(o.active_material_index==0,'original active slot zero');
  for key in sorted(kinds):
   r=kinds[key];need(oldmat.name=='GatewayR4Mat_'+r['family']+'__'+r['old_role'],'exact actual source role');
   if key not in clones:
    mm,rr=build_clone(oldmat,r);need(mm.name==key,'exact clone identity');clones[key]=mm;clone_rec[key]=rr
   else:need(clone_rec[key]['old_material']==oldmat.name and clone_rec[key]['source_parameters']==parameters(r),'same exact clone recipe only')
   m.materials.append(clones[key]);need(m.materials[-1].name==key,'actual appended dedicated clone slot')
  o.active_material_index=0;slots=[x.material.name for x in o.material_slots];need(slots==original_slots[n]+expected_clones[n],'exact appended slot names');expected_slots[n]=slots;expected=list(orig_indices[n])
  for pi,r in rows.items():
   k=slots.index(clone_name(r));need(k>0,'new slot index');expected[pi]=k;m.polygons[pi].material_index=k
  m.update();need(indices(o)==expected and immutable_target(o)==old[n],'only exact selected polygon material IDs changed');changed_indices[n]={'original':orig_indices[n],'changed':expected,'selected':sorted(rows)}
  need(tangent_receipt(o,rows)==tangent[n],'actual same exact source tangent/sign after material assignment')
 bpy.context.view_layer.update();actual_old_regions(D);after=full_capture();need(before['exact_real_empty_viewer_presence']==after['exact_real_empty_viewer_presence'],'no in-memory viewer change in material-only save');delta=verify_delta(before,after,names,clone_rec,expected_clones);print('GATEWAY_FRONTAGE_R4_SCOPED_NATIVE_GRAPH_AND_MESH_PASS',len(clone_rec),flush=True)
 protected_after=rays.complete_protected(targets);need(protected_after==protected_before,'all protected actual old/Far/Gateway geometry rays unchanged');source_after=actual_camera_support(src,scope,remap,rays.detail);need(source_after==source_before,'all actual selected camera/source mask witnesses unchanged');need(sha(model)==p['model_sha256'],'immutable prior Gateway model')
 for n,q in clone_rec.items():need(graph_snapshot(clones[n])==q['new_graph']and verify_declared_graph(clones[n],q['new_graph_contract'])==q['actual_declared_graph'] and prove_terminal_replacement(q['old_graph'],graph_snapshot(clones[n]),q['new_graph_contract'],q['source_parameters'])==q['old_graph_interposition'],'actual new declared exact clone graph and explicit terminal replacement')
 write(O/'BASELINE_CANONICAL.json',before);write(O/'CANDIDATE_CANONICAL.json',after);write(O/'ACTUAL_PROTECTED_RAYS.json',protected_after);write(O/'ACTUAL_SOURCE_VISIBILITY_AND_MASK_WEIGHTS.json',source_after)
 receipt={'state':'ACTUAL_GATEWAY_FRONTAGE_R4_SCOPED_MATERIAL_ONLY_CANONICAL_SAVE_NO_RENDER_NOT_ART','exact_gateway_model_sha256':sha(model),'dynamic_plan_sha256':sha(P),'actual_scope_remap':remap,'actual_target_non_material_state':old,'actual_target_tangent_parity':tangent,'actual_old_and_new_polygon_indices':changed_indices,'actual_original_slots':original_slots,'actual_expected_new_slots':expected_slots,'actual_graph_clones':clone_rec,'actual_scope_delta':delta,'actual_source_visibility_sha256':sha(O/'ACTUAL_SOURCE_VISIBILITY_AND_MASK_WEIGHTS.json'),'actual_protected_rays_sha256':sha(O/'ACTUAL_PROTECTED_RAYS.json'),'baseline_canonical_sha256':sha(O/'BASELINE_CANONICAL.json'),'candidate_canonical_sha256':sha(O/'CANDIDATE_CANONICAL.json'),'actual_scene_thread_settings':{'mode':s.render.threads_mode,'threads':s.render.threads},'scope':'33 exact existing Gateway chunks, 384 exact outward polygons, no other mesh/world/camera/light/image/old material changes. Exact prior optics geometry and protected endpoints; no rendered/native/AAA claim.'};write(O/'ACTUAL_PREFLIGHT.json',receipt)
 print('GATEWAY_FRONTAGE_R4_FULL_ACTUAL_SCOPE_PROTECTED_OPTICS_PASS',len(clone_rec),flush=True);dst=O/'GATEWAY_FRONTAGE_R4_EDITABLE.blend';bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=True,copy=True);need(sha(model)==p['model_sha256'],'immutable original after alternate save');write(O/'FINAL_ACTUAL_RECEIPT.json',{'state':'ACTUAL_GATEWAY_FRONTAGE_R4_SCOPED_MATERIAL_ONLY_CANONICAL_EDITABLE_REOPEN_REQUIRED_NOT_RENDER_NOT_ART','model_sha256':sha(dst),'bytes':dst.stat().st_size,'exact_input_sha256':sha(model),'actual_preflight_sha256':sha(O/'ACTUAL_PREFLIGHT.json'),'dynamic_plan_sha256':sha(P),'old_input_unchanged':True});print('GATEWAY_FRONTAGE_R4_CANONICAL_SAVE_COMPLETE',flush=True)
if __name__=='__main__':main()
