"""Pure literal fixture source endpoint/underside exact binary32 check."""
import numpy as np,json,hashlib
from pathlib import Path
H=Path(__file__).parent;S=H.parent/'far_gateway_R4_structured_source';P=json.load(open(S/'GATEWAY_PLAN.json'));A=np.load(S/'GATEWAY_ARRAYS.npz',allow_pickle=False)
out=[]
for q in P['physical_practicals']:
 n=q['lens'];a,b=np.array(P['parts'][n]['bounds']);V=A[n+'_V'];assert np.array_equal(V.min(0),a)and np.array_equal(V.max(0),b);target=np.array(q['source_center_world_m']);half=np.asarray(q['area_m'],float)/2
 qa=(target[:2]-half).astype('<f4');qb=(target[:2]+half).astype('<f4');z=np.float32(target[2]+.002)
 assert np.array_equal(a[:2].astype('<f4'),qa)and np.array_equal(b[:2].astype('<f4'),qb)and np.float32(a[2])==z and q['orientation']=='negative_Z'
 out.append({'lens':n,'exact_raw_source_V_sha256':hashlib.sha256(V.tobytes()).hexdigest(),'authored_area_m':q['area_m'],'quantized_endpoints_xy':[qa.tolist(),qb.tolist()],'actual_extent_xy_m':(b-a)[:2].tolist(),'quantized_underside_z':float(z),'exact_source_light_center':target.tolist(),'exact_all_endpoint_and_underside_bits':True})
(H/'PURE_LENS_QUANTIZATION_PROOF.json').write_text(json.dumps({'state':'SOURCE_ONLY_BOTH_FIXTURE_AUTHORED_ENDPOINT_BINARY32_EXACT','lenses':out},indent=2)+'\n');print(out)
