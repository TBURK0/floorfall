"""Independent actual camera transform + exact source chunk AABB clip bound diagnostic. No Blender."""
import json,hashlib,itertools
from pathlib import Path
ROOT=Path('/workspace/shared'); HERE=Path(__file__).resolve().parent
E=ROOT/'floorfall_cloud_r12_facade_E3_macro_R1B'; GROUP=ROOT/'floorfall_cloud_r12_macro_megablock_source/GROUPED_PREFLIGHT_R4.json'
def H(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
pre=E/'ACTUAL_MACRO_PREFLIGHT.json';j=json.loads(pre.read_text());q=json.loads(GROUP.read_text())
assert H(pre)=='3f31b0cd85810c1bcc6ad4e6b972c7a62a3504f3bee29d4038b7dbab1f7016c3'
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
rows={}
for n in ('fixed_roof_camera','fixed_street_camera','actual_new_full_fit_camera'):
 c=j[n];matrix=c['matrix'];eye=[r[3] for r in matrix[:3]];forward=[-r[2]for r in matrix[:3]];far=c['clip_end'];r=[]
 for p in q['chunks']:
  L,H1=p['source_bounds_m'];depth=[dot(sub(v,eye),forward)for v in itertools.product(*zip(L,H1))]
  a,b=min(depth),max(depth)
  r.append({'owner':p['owner'],'actual_object_identity_from_grouped_proof':p['actual_blender_object_name'],'source_AABB_depth_min':a,'source_AABB_depth_max':b,'class':'wholly_beyond_far'if a>far else 'AABB_depth_crosses_far'if b>far else 'AABB_within_far'})
 ar=[v for v in r if v['owner']!='Cross street and walk surfaces'];rows[n]={'actual_camera_matrix':matrix,'actual_clip_end':far,'source_grouped_architecture_count':len(ar),'architecture_max_AABB_depth_m':max(v['source_AABB_depth_max']for v in ar),'site_and_architecture_max_AABB_depth_m':max(v['source_AABB_depth_max']for v in r),'architecture_wholly_beyond_far':sum(v['class']=='wholly_beyond_far'for v in ar),'architecture_AABB_crosses_far':sum(v['class']=='AABB_depth_crosses_far'for v in ar),'all_wholly_beyond_far':sum(v['class']=='wholly_beyond_far'for v in r),'all_AABB_crosses_far':sum(v['class']=='AABB_depth_crosses_far'for v in r),'architecture_excluded_or_partial_rows':[v for v in ar if v['class']!='AABB_within_far']}
assert rows['actual_new_full_fit_camera']['architecture_wholly_beyond_far']==88 and rows['actual_new_full_fit_camera']['architecture_AABB_crosses_far']==51
assert rows['fixed_roof_camera']['site_and_architecture_max_AABB_depth_m']<150 and rows['fixed_street_camera']['site_and_architecture_max_AABB_depth_m']<150
r={'state':'INDEPENDENT_ACTUAL_CAMERA_PLUS_SEALED_SOURCE_BOUNDS_FORENSIC_PROOF_CLIP_DEFECT','actual_preflight_sha256':H(pre),'grouped_source_proof_sha256':H(GROUP),'actual_defective_whole_fit_PNG_sha256':H(E/'WHOLE_FIT.png'),'depth_scope':'Exact actual camera matrix and sealed source grouped chunk world AABBs, hence bounds conservative. Whole-chunk min > far is definitive exclusion of all its vertices if source identity preflight verified; partial AABB cross is conservative potential. Not actual vertex-depth readback; actual correction must verify evaluated depths. No Blender.','camera_bounds':rows,'recommendation':'Fresh exact copy-only supplemental full-fit camera clip_end200 (at least actual all vertices/volume far clearance), same location, orientation, lens; preserve fixed roof and street and original defective actual screenshot. Actual full-fit bounds must include camera z within clip range, not just normalized XY. Render actual supplemental only, no geometry or lighting changes.'}
(HERE/'WHOLE_FIT_CLIP_DIAGNOSTIC.json').write_text(json.dumps(r,indent=2)+'\n')
print(H(HERE/'WHOLE_FIT_CLIP_DIAGNOSTIC.json'))
