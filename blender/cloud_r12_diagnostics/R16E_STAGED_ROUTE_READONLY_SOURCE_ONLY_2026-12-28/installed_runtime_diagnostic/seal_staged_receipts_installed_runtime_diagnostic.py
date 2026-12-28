"""Validate the four external-natural-exit receipts without launching Blender.
No model change, no new native validation, no official-runtime/AAA/historical claim.
"""
from pathlib import Path
import argparse, hashlib, json, math, os
PHASES=('inventory','routes','contacts','optics')
STATE='R16E_INSTALLED_RUNTIME_DIAGNOSTIC_STAGE_COMPLETE_NOT_OFFICIAL_NOT_HISTORICAL_NOT_ART'
PLAN_SHA='97026b011f666e38477bde80d2432bf2a698cecf9710118bb33836366126c0bd'
BASE_PLAN_SHA='92be6d293d930c663781cd0df8b20a24290be4d6f54cfa81d748d8f70aa4d1b2'
RUNTIME_SHA='0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'
RUNTIME_ID='INSTALLED_4_3_2_DISTRIBUTION_DIAGNOSTIC_NOT_EXACT_OFFICIAL'
MODEL_SHA='6a4d5558e4eb2fb825b512499c001f94cf9d633f82b6d23849b03bed0cac27d4'
def need(x,m):
 if not x:raise ValueError(str(m))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def exact_file(p,h=None):
 p=Path(p)
 need(p.is_file() and not p.is_symlink() and p.resolve(strict=True)==p,('exact regular absolute file',p))
 if h is not None:need(sha(p)==h,('hash',p))
 return p
def receipt_name(phase):return 'STAGE_%02d_%s.json'%(PHASES.index(phase)+1,phase.upper())
def verify_chain(stages,driver_sha):
 need(len(stages)==len(PHASES),'all four phase receipts required')
 chain=[];records={}
 for phase,(file,h,exitfile) in zip(PHASES,stages):
  f=exact_file(file,h);natural=exact_file(exitfile)
  need(f.name==receipt_name(phase) and natural.read_text().strip()=='0',('name or actual external natural exit',phase))
  r=read(f)
  need(r['state']==STATE and r['phase']==phase and r['source_plan_sha256']==PLAN_SHA and r['staged_driver_sha256']==driver_sha and r['exact_input_current_model_sha256']==MODEL_SHA and r['prior_chain']==chain and r['candidate_native_installed']is False and r['historical_route_recertification']is False and r['no_save_render_edit']is True and r['runtime_sha256']==RUNTIME_SHA and r['runtime_identity']==RUNTIME_ID and r['official_runtime_recertified']is False and r['base_official_plan_sha256']==BASE_PLAN_SHA,('phase or hash chain',phase))
  records[phase]=r['evidence'];chain.append({'phase':phase,'receipt_sha256':h,'natural_sha256':sha(natural)})
 return records,chain
def finite(v):
 return len(v)==3 and all(isinstance(x,(float,int)) and math.isfinite(x) for x in v)
def close(a,b,tol=2e-5):
 return finite(a) and finite(b) and math.dist(a,b)<tol
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def verify_evidence(records,geometry,joint,source_optics):
 inv=records['inventory']
 need(inv=={'actual_current_incumbent_6082_VFU_AABBs_exact':True,'all_source_new_positive_AABB_overlap_zero':True,'actual_incumbent_count':6082,'candidate_part_count':31,'candidate_triangle_count':380},'inventory evidence')
 plan=geometry['fresh_local_corridor_volumes']+joint['joints']
 actual=records['routes']['actual_fresh_routes_and_joints']
 need(len(plan)==len(actual)==13 and len({x['name']for x in plan})==13,'route count')
 for q,r in zip(plan,actual):
  n=q['name'];l,h=q['bounds'];grade=q['grade_m'];axis=q.get('long_axis',0 if n=='fresh_W_close_entry'else 1)
  names=q.get('sources',[q['source_floor']]if 'source_floor'in q else [])
  allowed=set(q['support_owners'])if 'support_owners'in q else {x for x in names if x in ('R6_ground_west_walk','R6_ground_west_receiver_foundation')or x==q.get('source_floor')}
  count=9*max(2,math.ceil((h[axis]-l[axis])/.15)+1)
  owners=r['actual_grade_owners'];witness=r['first_witness']
  need(r['name']==n and r['bounds']==q['bounds'] and r['actual_native_body_rays']==135 and r['actual_native_grade_and_headroom_samples']==count and set(owners)<=allowed and sum(owners.values())==count and all(type(v)is int and v>0 for v in owners.values()) and abs(r['actual_minimum_checked_headroom_m']-(h[2]-grade))<1e-10 and r['candidate_source_body_grade_headroom_rays_clear']is True and len(witness)==1,('route evidence',n))
  w=witness[0];p=w['actual_point'];g=w['grade_query'];normal=w['actual_normal']
  need(finite(p) and finite(g) and finite(normal) and w['actual_owner']in owners and type(w['actual_face'])is int and w['actual_face']>=0 and abs(p[2]-grade)<2e-5 and abs(g[2]-(grade+.055))<1e-10 and math.dist(p[:2],g[:2])<2e-5 and normal[2]>.9995,('route first witness',n))
 contacts=records['contacts']['actual_native_and_source_component_contact_witnesses']
 expected=[(n,x)for n,rr in geometry['actual_native_receiver_triangle_opposed_seats'].items() for x in rr]
 need(len(contacts)==len(expected)==33 and sum(len(x['patches'])for x in contacts)==119,'contact count')
 for c,(n,x) in zip(contacts,expected):
  m=x['root'];need(c['candidate']==n and c['root']==m and c['root_actual_native']==(m not in geometry['parts']) and len(c['patches'])==len(x['patches']),('contact pair',n,m))
  for w,p in zip(x['patches'],c['patches']):
   need(p['candidate_face']==w['new_face'] and p['root_face']==w['root_face'] and close(p['candidate_point'],w['center_world']) and close(p['root_point'],w['center_world']) and finite(p['root_normal']) and dot(p['root_normal'],w['opposed_normal'])<-.9995 and p['source_patch_area_m2']==w['patch_m2'],('contact patch',n,m))
 optics=records['optics']['actual_native_old_and_source_candidate_optical_subset']
 need({k:len(v)for k,v in optics.items()}=={'CANYON_STREET':782,'STREET_EYE':64},'optical subset count')
 need(set(optics)==set(source_optics['rows']),'exact source view set')
 for name,r in source_optics['rows'].items():
  rows=r['witness_rows'];need(len(rows)==len(optics[name]),('exact source rows',name))
  for q,w in zip(rows,optics[name]):
   need(q['pixel']==w['pixel'] and q['actual_old_owner']==w['old_native_owner'] and q['proposed_nearer_source_owner']==w['candidate_source_owner'] and close(q['actual_old_point'],w['actual_old_point']) and close(q['source_point'],w['candidate_source_point']),('optical witness',name,q['pixel']))
 return {'inventory_incumbents':6082,'fresh_routes_joints':13,'body_rays':13*135,'grade_headroom_sample_pairs':sum(r['actual_native_grade_and_headroom_samples'] for r in actual),'opposed_contact_pairs':33,'contact_patches':119,'bounded_optical_rows':846}
def main():
 p=argparse.ArgumentParser()
 for n in ('plan','driver','driver-sha','geometry','joint','optics','out'):p.add_argument('--'+n,required=True)
 p.add_argument('--stage',nargs=3,action='append',required=True,metavar=('RECEIPT','SHA256','NATURAL_EXIT'))
 a=p.parse_args()
 plan=read(exact_file(a.plan,PLAN_SHA));need(plan['model_sha256']==MODEL_SHA and plan['runtime_identity']==RUNTIME_ID and plan['blender_sha256']==RUNTIME_SHA and plan['base_plan_sha256']==BASE_PLAN_SHA,'old exact model, distinct installed runtime')
 driver=exact_file(a.driver,a.driver_sha)
 paths=[exact_file(getattr(a,k),plan['pins'][plan[key]]) for k,key in [('geometry','geometry_plan'),('joint','fresh_joint_source_plan'),('optics','source_optics')]]
 records,chain=verify_chain(a.stage,sha(driver));summary=verify_evidence(records,*[read(f)for f in paths])
 out=Path(a.out);need(out.parent.resolve(strict=True)==out.parent and not out.exists(),'fresh seal output')
 with out.open('x')as f:
  json.dump({'state':'R16E_INSTALLED_RUNTIME_DIAGNOSTIC_FOUR_RECEIPT_CHAIN_VERIFIED_NOT_ART_NOT_OFFICIAL_NOT_HISTORICAL','exact_input_current_model_sha256':MODEL_SHA,'source_plan_sha256':PLAN_SHA,'staged_driver_sha256':sha(driver),'prior_chain':chain,'witness_summary':summary,'runtime_sha256':RUNTIME_SHA,'runtime_identity':RUNTIME_ID,'official_runtime_recertified':False,'base_official_plan_sha256':BASE_PLAN_SHA,'candidate_native_installed':False,'historical_route_recertification':False,'no_save_render_edit':True},f,sort_keys=True,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
 fd=os.open(out.parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
 print('R16E_INSTALLED_DIAGNOSTIC_RECEIPTS_VERIFIED',sha(out))
if __name__=='__main__':main()
