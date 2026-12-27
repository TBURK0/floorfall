"""Source triangle old protected optics/roof/West rays, no actual new owner claims."""
from pathlib import Path
import json,numpy as np,hashlib
H=Path(__file__).resolve().parent;W=H.parent;REC=W.parent;I=W/'far_district_R2_actual_binder_V2/actual_1798348029157647727'
def read(p):return json.load(open(p))
P=read(H/'GATEWAY_PLAN.json');parts=P['parts'];A=np.load(H/'GATEWAY_ARRAYS.npz');names=list(parts);lo=np.array([q['bounds'][0]for q in parts.values()]);hi=np.array([q['bounds'][1]for q in parts.values()]);Ts=[A[n+'_V'][A[n+'_F']].astype(float)for n in names]
# Reuse exact local hit helper from source route script, not executing source script top-level.
import ast
tree=ast.parse((H/'route_audit.py').read_text());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='hit');exec(compile(ast.Module(body=[fn],type_ignores=[]),'ray_helper','exec'),globals())
# Old actual Far roof 2079 exact sampled source directions and current prior actual Far first owner points.
Q=read(W/'far_context_occupancy_probe_source/actual_1798343550209390559/ACTUAL_FAR_OCCUPANCY_RECEIPT.json');pf=read(I/'ACTUAL_PREFLIGHT.json');f=read(I/'FAR_R2_WEST_R4_TERMINAL_R2_WEST_COMBINED_NORTH_T_ROOF_FULLFIT.png.frame.json');eye=np.array(f['camera_matrix'])[:3,3];roof=[]
for q,r in zip(Q['actual_roof_white_ray_rows'],pf['actual_white_roof_2079_old_no_hit_replayed_and_new_rows']):
 d=q['direction_world'];old=r['actual'];n=hit(eye,d)
 if old and n:assert n[0]>=old['distance']-.002,(q,n,old)
 roof.append({'yx':q['yx'],'old_far_actual_owner':old['name']if old else None,'old_far_actual_distance':old['distance']if old else None,'new_source':n})
assert len(roof)==2079
# Old R4 1649 prior actual occupied owner proof. New extension must not obscure previous closer solid.
o=read(W/'occupancy/ACTUAL_WEST_SIDE_CITY_PROBE.json');f=read(W/'baseline/WEST_STREET_OIDN.png.frame.json');eye=np.array(f['matrix_world'])[:3,3];oldrow=read(W/'street_edge_R4_actual_binder/retention_recovery_V5_1798347318379633963/ACTUAL_PREFLIGHT.json')['actual_1649_terminal_white_same_first_owner_and_point'];street=[]
for q,r in zip(o['actual_white_ray_rows'],oldrow):
 n=hit(eye,q['direction_world']);old=float(np.linalg.norm(np.array(r[0][1])-eye))if r else None
 if old is not None and n:assert n[0]>=old-.002,(q,n,r)
 street.append({'yx':q['yx'],'old R4 actual_distance':old,'new_source':n})
assert len(street)==1649
# Historical East old exact reconstructed normal-origin 320 wet paths and existing visible West mirror unchanged.
e=read(REC/'e10/checkpoint/ACTUAL_MERGE_PREFLIGHT.json');eye=np.array(read(REC/'e10/review/actual/STREET_FIXED_MERGED.png.frame.json')['matrix'])[:3,3]
for q in e['actual_320_wet_preserved']['actual_all_320_ray_trace_records']:
 t=np.array(q['actual_target_m']);d=t-eye
 assert hit(eye,d,np.linalg.norm(d)+.004)is None and hit(t+np.array(q['actual_geo_normal'])*.0005,q['actual_reflected_direction'])is None
w=read(W/'street_edge_R4_source/WET_MASK_SOURCE_PROOF.json');e=np.array(w['eye_actual_camera_origin_m']);t=np.array(w['reflected_mirror_target_road_m']);l=np.array(w['existing_actual_visible_pale_practical_source_center_m'])
assert hit(e,t-e,np.linalg.norm(t-e)+.001)is None and hit(t+[0,0,.0005],l-t,np.linalg.norm(l-t)+.03)is None
out={'state':'SOURCE_GATEWAY_OLD_ACTUAL_RAYS_PREDICTIVE_PRESERVATION_NOT_ACTUAL_NEW','roof_2079_source_new_hits':sum(r['new_source'] is not None for r in roof),'roof_existing_far_actual_hits_untouched':sum(r['old_far_actual_owner']is not None for r in roof),'roof_previous_no_hit_source_fills':sum(r['new_source'] is not None and r['old_far_actual_owner']is None for r in roof),'old_R4_1649_source_new_hits':sum(r['new_source']is not None for r in street),'old_R4_1649_previous_first_owner_preserved_source':True,'old_East_320_normal_origin_source_no_new_hits':True,'old_West_mirror_source_no_new_hits':True,'roof_rows':roof,'street_rows':street,'scope':'Exact actual prior sampled rays from their original origins and source new triangle intersections only. Actual full scene previous Far roof/West ray ownership and old East 320/owned lens/shutter32/other original routes must rebind and compare, not source claim.'}
(H/'OLD_OPTICS_SOURCE_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items()if not isinstance(v,list)})
