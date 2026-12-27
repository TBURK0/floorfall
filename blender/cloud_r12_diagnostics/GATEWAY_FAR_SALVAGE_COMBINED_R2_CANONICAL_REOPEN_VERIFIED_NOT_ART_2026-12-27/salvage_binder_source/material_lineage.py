"""Exact latest de-striped Gateway canonical capture and scoped additive salvage delta."""
import bpy,sys,json,hashlib,collections
from pathlib import Path
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;E=REC/'e10'
MR=W/'gateway_frontage_material_R4_actual_binder_V3_source';AG=REC/'corner/r9_structural_aging_actual_preflight_source';WG=E/'combined_weather_ground_integration_R2_CurveProfile_source'
sys.path[:0]=[str(MR),str(AG),str(WG),str(E)]
import state_verify as sv
def rd(x):return json.load(open(x))
def sh(x):return hashlib.file_digest(Path(x).open('rb'),'sha256').hexdigest()
def current_anchor(p):
 d=Path(p['material_dir']);m=d/'GATEWAY_FRONTAGE_R4_EDITABLE.blend';f=rd(d/'FINAL_ACTUAL_RECEIPT.json');r=rd(d/'INDEPENDENT_REOPEN.json');pf=rd(d/'ACTUAL_PREFLIGHT.json');mp=rd(d/'DYNAMIC_PLAN.json')
 assert sh(m)==p['model_sha256']==f['model_sha256']==r['model_sha256']=='109eadc5070c5504faf664e265c0954d2c3dab465e4f45380fab060a1823f3d6'
 assert sh(d/'FINAL_ACTUAL_RECEIPT.json')==r['actual_final_receipt_sha256']=='a013247c43044e122e95936a010290c6b5441434b2b125416b8b0c176c7a9b16' and sh(d/'INDEPENDENT_REOPEN.json')=='54575cb7274faf05fe4b9ffba70c4b2380d9fc6e69126884edb537dc814f5ccd'
 assert (d/'actual_natural_exit.txt').read_text().strip()==(d/'reopen_natural_exit.txt').read_text().strip()=='0'
 assert r['actual_old_4302_and_gateway_1152_components_exact']and r['actual_all_original_graphs_and_new_declared_graphs_exact']and r['actual_native_material_and_image_user_deltas_exact']and r['actual_full_protected_rays_exact']and r['actual_original_59_real_images_exact']and len(pf['actual_graph_clones'])==35
 assert sh(d/'CANDIDATE_CANONICAL.json')==pf['candidate_canonical_sha256'] and sh(d/'ACTUAL_PREFLIGHT.json')==f['actual_preflight_sha256']and sh(d/'DYNAMIC_PLAN.json')==f['dynamic_plan_sha256']
 assert Path(mp['gateway_dir'])==Path(p['gateway_dir'])
 sv.configure_gateway_helpers(mp)
 anchor=rd(d/'CANDIDATE_CANONICAL.json');assert len(anchor['objects'])==10211 and len(anchor['real_images'])==59 and len(anchor['material_props'])==716 and set(pf['actual_graph_clones']).issubset(anchor['canonical']['materials'])
 return anchor,pf
def exact_baseline(p):
 anchor,pf=current_anchor(p);cur=sv.full_capture();assert cur==anchor,'Latest actual full de-striped native canonical state mismatch'
 return anchor,pf
def additive_native_delta(p,anchor,newgeom):
 cur=sv.full_capture();names=set(newgeom);assert len(names)==48 and set(cur['objects'])==set(anchor['objects'])|names and all(cur['objects'][n]==v for n,v in anchor['objects'].items())
 assert all(cur['objects'][n]==v['digest']for n,v in newgeom.items())
 bag='GatewaySalvageR1_CC0_Trashbag';cu=collections.Counter(x['material']for x in newgeom.values());assert cu[bag]==7
 clones=set(rd(Path(p['material_dir'])/'ACTUAL_PREFLIGHT.json')['actual_graph_clones']);assert not clones.intersection(cu)
 a=anchor['material_props'];b=cur['material_props'];assert set(b)==set(a)|{bag} and len(b)==717
 for n,v in a.items():
  w=b[n];exp=cu.get(n,0);t=dict(v['typed']);u=dict(w['typed']);x=t.pop('users');y=u.pop('users');assert t==u and v['custom']==w['custom'] and v['fake_user']==w['fake_user'] and w['native_users']==v['native_users']+exp and x=={'type':'int','value':v['native_users']}and y=={'type':'int','value':w['native_users']},n
 assert b[bag]['native_users']==7 and not b[bag]['fake_user']
 old=anchor['canonical'];new=cur['canonical'];assert set(new['materials'])==set(old['materials'])|{bag} and all(new['materials'][n]==v for n,v in old['materials'].items())and old['groups']==new['groups']and old['world']==new['world']
 extra={'GatewaySalvageR1_CC0_Trashbag_normal','GatewaySalvageR1_CC0_Trashbag_arm'};assert set(cur['real_images'])==set(anchor['real_images'])|extra and all(cur['real_images'][n]==v for n,v in anchor['real_images'].items())and set(cur['real_image_native_users'])==set(anchor['real_image_native_users'])|extra
 assert all(cur['real_image_native_users'][n]==v+(n=='E6 official trashbag diff')for n,v in anchor['real_image_native_users'].items())and all(cur['real_image_native_users'][n]==1 for n in extra) and cur['exact_real_empty_viewer_presence']==anchor['exact_real_empty_viewer_presence']
 sa=anchor['scene'];sb=cur['scene'];col='GatewaySalvageR1_Measured_Service_Dressing';assert all(sa[k]==sb[k]for k in sa if k not in {'collection_tree','scene_root_collection_children','all_visibility'})
 assert set(sb['collection_tree'])==set(sa['collection_tree'])|{col} and all(sb['collection_tree'][n]==v for n,v in sa['collection_tree'].items()) and sb['collection_tree'][col]['object_names']==sorted(names)and sb['collection_tree'][col]['children']==[] and not sb['collection_tree'][col]['hide_render']and not sb['collection_tree'][col]['hide_viewport']
 assert set(sb['scene_root_collection_children'])==set(sa['scene_root_collection_children'])|{col} and set(sb['all_visibility'])==set(sa['all_visibility'])|names and all(sb['all_visibility'][n]==v for n,v in sa['all_visibility'].items())
 return cur,{'original_clone_35_graphs_and_users_exact':True,'old_material_user_delta':{n:x for n,x in cu.items()if n in a},'existing_image_user_delta':{'E6 official trashbag diff':1},'new_image_native_users':{n:cur['real_image_native_users'][n]for n in sorted(extra)},'exact_old_scene_graph_and_settings_preserved':True}
